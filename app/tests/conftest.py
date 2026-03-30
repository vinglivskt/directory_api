from typing import Any

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.db.session import get_db as get_db_dep
from app.main import app
from app.models.activity import Activity  # noqa: F401
from app.models.base import Base  # noqa: F401
from app.models.building import Building  # noqa: F401
from app.models.organization import (
    Organization,
    OrganizationActivity,
    OrganizationPhone,
)


@pytest_asyncio.fixture
async def db_session_override(tmp_path):
    db_path = tmp_path / "test.sqlite"
    engine = create_async_engine(
        f"sqlite+aiosqlite:///{db_path}", future=True, echo=False
    )
    SessionLocal = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with SessionLocal() as session:
            yield session

    app.dependency_overrides[get_db_dep] = override_get_db

    # Создаем тестовые данные
    async with SessionLocal() as session:
        buildings = [
            Building(
                id=1,
                address="г. Москва, ул. Ленина, 1, офис 3",
                latitude=55.7558,
                longitude=37.6173,
            ),
            Building(
                id=2,
                address="г. Москва, ул. Блюхера, 32/1",
                latitude=55.7512,
                longitude=37.6045,
            ),
            Building(
                id=3,
                address="г. Москва, пр-т Мира, 10",
                latitude=55.7799,
                longitude=37.6318,
            ),
        ]
        activities = [
            Activity(id=1, name="Еда", level=1, parent_id=None),
            Activity(id=2, name="Мясная продукция", level=2, parent_id=1),
            Activity(id=3, name="Молочная продукция", level=2, parent_id=1),
            Activity(id=4, name="Автомобили", level=1, parent_id=None),
            Activity(id=5, name="Грузовые", level=2, parent_id=4),
            Activity(id=6, name="Легковые", level=2, parent_id=4),
            Activity(id=7, name="Запчасти", level=3, parent_id=6),
            Activity(id=8, name="Аксессуары", level=3, parent_id=6),
        ]
        organizations = [
            Organization(id=1, name='ООО "Рога и Копыта"', building_id=1),
            Organization(id=2, name='ООО "Молочный мир"', building_id=1),
            Organization(id=3, name='ООО "ГрузАвтоСервис"', building_id=2),
            Organization(id=4, name='ООО "Легковой стиль"', building_id=3),
            Organization(id=5, name='ООО "АвтоАксессуары Плюс"', building_id=3),
        ]
        phones = [
            OrganizationPhone(organization_id=1, phone="2-222-222"),
            OrganizationPhone(organization_id=1, phone="3-333-333"),
            OrganizationPhone(organization_id=1, phone="8-923-666-13-13"),
            OrganizationPhone(organization_id=2, phone="8-900-111-11-11"),
            OrganizationPhone(organization_id=3, phone="8-900-222-22-22"),
            OrganizationPhone(organization_id=4, phone="8-900-333-33-33"),
            OrganizationPhone(organization_id=5, phone="8-900-444-44-44"),
        ]
        links = [
            OrganizationActivity(organization_id=1, activity_id=2),
            OrganizationActivity(organization_id=1, activity_id=3),
            OrganizationActivity(organization_id=2, activity_id=3),
            OrganizationActivity(organization_id=3, activity_id=5),
            OrganizationActivity(organization_id=4, activity_id=6),
            OrganizationActivity(organization_id=4, activity_id=7),
            OrganizationActivity(organization_id=5, activity_id=8),
        ]
        session.add_all(buildings + activities + organizations + phones + links)
        await session.commit()

    yield None

    app.dependency_overrides.pop(get_db_dep, None)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session_override) -> Any:
    headers = {"X-API-Key": "test-api-key-123"}
    transport = ASGITransport(app=app)
    async with AsyncClient(
        transport=transport, base_url="http://test", headers=headers
    ) as ac:
        yield ac
