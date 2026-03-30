from __future__ import annotations

from math import cos, radians

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.activity import Activity
from app.models.building import Building
from app.models.organization import Organization, OrganizationActivity


class OrganizationService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    @staticmethod
    def base_stmt() -> Select[tuple[Organization]]:

        return (
            select(Organization)
            .options(
                selectinload(Organization.building),
                selectinload(Organization.phones),
                selectinload(Organization.activities),
            )
            .order_by(Organization.id)
        )

    async def list_buildings(self) -> list[Building]:
        result = await self.db.execute(select(Building).order_by(Building.id))
        return list(result.scalars().all())

    async def get_organization(self, organization_id: int) -> Organization | None:
        result = await self.db.execute(
            self.base_stmt().where(Organization.id == organization_id)
        )
        return result.scalar_one_or_none()

    async def by_building(self, building_id: int) -> list[Organization]:
        result = await self.db.execute(
            self.base_stmt().where(Organization.building_id == building_id)
        )
        return list(result.scalars().unique().all())

    async def by_name(self, name: str) -> list[Organization]:
        pattern = f"%{name.strip()}%"
        result = await self.db.execute(
            self.base_stmt().where(Organization.name.ilike(pattern))
        )
        return list(result.scalars().unique().all())

    async def by_activity(self, activity_id: int) -> list[Organization]:
        result = await self.db.execute(
            self.base_stmt().where(
                Organization.activity_links.any(
                    OrganizationActivity.activity_id == activity_id
                )
            )
        )
        return list(result.scalars().unique().all())

    async def get_activity(self, activity_id: int) -> Activity | None:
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

    async def by_activity_tree(self, activity_id: int) -> list[Organization]:
        activity_ids = await self.collect_descendant_ids(activity_id)
        result = await self.db.execute(
            self.base_stmt().where(
                Organization.activity_links.any(
                    OrganizationActivity.activity_id.in_(activity_ids)
                )
            )
        )
        return list(result.scalars().unique().all())

    async def by_radius(
        self, latitude: float, longitude: float, radius_meters: float
    ) -> list[Organization]:
        lat_delta = radius_meters / 111_320
        lon_delta = radius_meters / (111_320 * max(cos(radians(latitude)), 0.01))
        stmt = (
            self.base_stmt()
            .join(Organization.building)
            .where(
                Building.latitude.between(latitude - lat_delta, latitude + lat_delta),
                Building.longitude.between(
                    longitude - lon_delta, longitude + lon_delta
                ),
            )
        )
        result = await self.db.execute(stmt)
        organizations = list(result.scalars().unique().all())
        return [
            org
            for org in organizations
            if haversine_m(
                float(org.building.latitude),
                float(org.building.longitude),
                latitude,
                longitude,
            )
            <= radius_meters
        ]

    async def by_box(
        self,
        min_latitude: float,
        max_latitude: float,
        min_longitude: float,
        max_longitude: float,
    ) -> list[Organization]:
        stmt = (
            self.base_stmt()
            .join(Organization.building)
            .where(
                Building.latitude.between(min_latitude, max_latitude),
                Building.longitude.between(min_longitude, max_longitude),
            )
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    from math import asin, cos, radians, sin, sqrt

    r = 6_371_000
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    )
    return 2 * r * asin(sqrt(a))
