from __future__ import annotations

from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import Activity
from app.schemas.activity import SActivityCreate, SActivityTreeNode, SActivityUpdate


class ActivityService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_tree(self) -> list[SActivityTreeNode]:
        """Список видов деятельности в древовидном виде (ограничение 3 уровня)."""
        result = await self.db.execute(select(Activity))
        activities = list(result.scalars().all())

        children_by_parent: dict[int | None, list[Activity]] = defaultdict(list)
        for act in activities:
            children_by_parent[act.parent_id].append(act)

        # Стабилизируем порядок в ответе.
        for child_list in children_by_parent.values():
            child_list.sort(key=lambda a: a.id)

        def build_node(node: Activity) -> SActivityTreeNode:
            # По условию ТЗ максимальная вложенность - 3 уровня.
            if node.level >= 3:
                return SActivityTreeNode(id=node.id, name=node.name, children=[])
            children = [build_node(ch) for ch in children_by_parent.get(node.id, [])]
            return SActivityTreeNode(id=node.id, name=node.name, children=children)

        roots = children_by_parent.get(None, [])
        return [build_node(root) for root in roots]

    async def get(self, activity_id: int) -> Activity | None:
        result = await self.db.execute(
            select(Activity).where(Activity.id == activity_id)
        )
        return result.scalar_one_or_none()

    async def collect_descendant_ids(self, activity_id: int) -> set[int]:
        result_ids = {activity_id}
        queue = [activity_id]

        while queue:
            parent_id = queue.pop(0)
            result = await self.db.execute(
                select(Activity.id).where(Activity.parent_id == parent_id)
            )
            children = [row[0] for row in result.all()]
            for child_id in children:
                if child_id not in result_ids:
                    result_ids.add(child_id)
                    queue.append(child_id)

        return result_ids

    async def _compute_expected_level(self, parent_id: int | None) -> int:
        if parent_id is None:
            return 1

        parent = await self.get(parent_id)
        if not parent:
            raise ValueError("Parent activity not found")

        expected_level = parent.level + 1
        if expected_level > 3:
            raise ValueError("Activity nesting limit is 3 levels")
        return expected_level

    async def create(self, payload: SActivityCreate) -> Activity:
        expected_level = await self._compute_expected_level(payload.parent_id)

        if payload.level is not None and payload.level != expected_level:
            raise ValueError("Provided level does not match parent level")

        activity = Activity(
            name=payload.name.strip(),
            parent_id=payload.parent_id,
            level=expected_level if payload.level is None else payload.level,
        )

        if not activity.name:
            raise ValueError("Activity name must not be empty")

        self.db.add(activity)
        await self.db.commit()
        await self.db.refresh(activity)
        return activity

    async def update(self, activity_id: int, payload: SActivityUpdate) -> Activity:
        activity = await self.get(activity_id)
        if not activity:
            raise ValueError("Activity not found")

        if payload.parent_id == activity.id:
            raise ValueError("Activity cannot be its own parent")

        # Защита от циклов: нельзя переносить узел под его потомка.
        if payload.parent_id is not None:
            descendant_ids = await self.collect_descendant_ids(activity.id)
            if payload.parent_id in descendant_ids:
                raise ValueError("Invalid parent: cycle detected")

        expected_level = await self._compute_expected_level(payload.parent_id)
        if payload.level is not None and payload.level != expected_level:
            raise ValueError("Provided level does not match parent level")

        activity.name = payload.name.strip()
        if not activity.name:
            raise ValueError("Activity name must not be empty")

        activity.parent_id = payload.parent_id
        activity.level = expected_level if payload.level is None else payload.level

        await self.db.commit()
        await self.db.refresh(activity)
        return activity
