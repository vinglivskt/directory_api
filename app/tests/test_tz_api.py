from __future__ import annotations

from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


def _max_children_depth(nodes: list[dict[str, Any]], current: int = 1) -> int:
    if not nodes:
        return current - 1
    depths = []
    for node in nodes:
        children = node.get("children") or []
        if not children:
            depths.append(current)
        else:
            depths.append(_max_children_depth(children, current + 1))
    return max(depths)


@pytest.mark.asyncio
async def test_health_requires_api_key(client: AsyncClient):
    # Без ключа
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        resp = await ac.get("/health")
    assert resp.status_code == 401

    # С ключом
    resp2 = await client.get("/health")
    assert resp2.status_code == 200
    assert resp2.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_buildings_list(client: AsyncClient):
    resp = await client.get("/buildings")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert {b["id"] for b in data} >= {1, 2, 3}
    assert all(
        {"id", "address", "latitude", "longitude"}.issubset(b.keys()) for b in data
    )


@pytest.mark.asyncio
async def test_organizations_by_building(client: AsyncClient):
    resp = await client.get("/buildings/1/organizations")
    assert resp.status_code == 200
    data = resp.json()
    ids = {o["id"] for o in data}
    assert ids >= {1, 2}


@pytest.mark.asyncio
async def test_activities_tree_depth_is_3(client: AsyncClient):
    resp = await client.get("/activities")
    assert resp.status_code == 200
    tree = resp.json()
    assert isinstance(tree, list)
    assert _max_children_depth(tree) <= 3

    # Проверяем наличие ветки Еда -> (Мясная продукция, Молочная продукция)
    food = next(n for n in tree if n["id"] == 1)
    child_ids = {c["id"] for c in (food.get("children") or [])}
    assert child_ids == {2, 3}

    # Проверяем уровень 3 узлы для "Автомобили" -> "Легковые"
    cars = next(n for n in tree if n["id"] == 4)
    leg = next(c for c in cars["children"] if c["id"] == 6)
    assert {c["id"] for c in (leg.get("children") or [])} == {7, 8}


@pytest.mark.asyncio
async def test_organizations_by_activity_recursive(client: AsyncClient):
    # "Еда" (id=1) должна включать организации с активностями уровня 2 (и выше)
    resp = await client.get("/activities/1/organizations/recursive")
    assert resp.status_code == 200
    data = resp.json()
    ids = {o["id"] for o in data}
    assert ids >= {1, 2}


@pytest.mark.asyncio
async def test_search_by_name(client: AsyncClient):
    resp = await client.get("/organizations/search", params={"name": "Рога"})
    assert resp.status_code == 200
    data = resp.json()
    assert any(o["id"] == 1 for o in data)


@pytest.mark.asyncio
async def test_radius_and_bbox_endpoints(client: AsyncClient):
    resp = await client.get(
        "/organizations/radius",
        params={"lat": 55.7558, "lon": 37.6173, "radius": 1000},
    )
    assert resp.status_code == 200
    ids = {o["id"] for o in resp.json()}
    assert ids >= {1, 2}

    resp2 = await client.get(
        "/organizations/bbox",
        params={
            "min_lat": 55.75,
            "max_lat": 55.76,
            "min_lon": 37.61,
            "max_lon": 37.62,
        },
    )
    assert resp2.status_code == 200
    ids2 = {o["id"] for o in resp2.json()}
    assert ids2 >= {1, 2}


@pytest.mark.asyncio
async def test_activity_create_rejects_deeper_than_3_levels(client: AsyncClient):
    # parent_id=7 -> level3, ребенок должен иметь level4 => ошибка
    resp = await client.post(
        "/activities",
        json={"name": "Слишком глубоко", "parent_id": 7},
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_activity_update_rejects_deeper_than_3_levels(client: AsyncClient):
    # activity_id=8 (уровень 3) переносим под parent_id=7 (уровень 3) => ожидаемый level=4
    resp = await client.put(
        "/activities/8",
        json={"name": "Аксессуары (апдейт)", "parent_id": 7},
    )
    assert resp.status_code == 400
