import asyncio

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.activity import Activity
from app.models.building import Building
from app.models.organization import (
    Organization,
    OrganizationActivity,
    OrganizationPhone,
)


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        if await db.scalar(select(Organization.id).limit(1)):
            return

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
        db.add_all(buildings)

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
        db.add_all(activities)

        organizations = [
            Organization(id=1, name='ООО "Рога и Копыта"', building_id=1),
            Organization(id=2, name='ООО "Молочный мир"', building_id=1),
            Organization(id=3, name='ООО "ГрузАвтоСервис"', building_id=2),
            Organization(id=4, name='ООО "Легковой стиль"', building_id=3),
            Organization(id=5, name='ООО "АвтоАксессуары Плюс"', building_id=3),
        ]
        db.add_all(organizations)

        phones = [
            OrganizationPhone(organization_id=1, phone="2-222-222"),
            OrganizationPhone(organization_id=1, phone="3-333-333"),
            OrganizationPhone(organization_id=1, phone="8-923-666-13-13"),
            OrganizationPhone(organization_id=2, phone="8-900-111-11-11"),
            OrganizationPhone(organization_id=3, phone="8-900-222-22-22"),
            OrganizationPhone(organization_id=4, phone="8-900-333-33-33"),
            OrganizationPhone(organization_id=5, phone="8-900-444-44-44"),
        ]
        db.add_all(phones)

        links = [
            OrganizationActivity(organization_id=1, activity_id=2),
            OrganizationActivity(organization_id=1, activity_id=3),
            OrganizationActivity(organization_id=2, activity_id=3),
            OrganizationActivity(organization_id=3, activity_id=5),
            OrganizationActivity(organization_id=4, activity_id=6),
            OrganizationActivity(organization_id=4, activity_id=7),
            OrganizationActivity(organization_id=5, activity_id=8),
        ]
        db.add_all(links)

        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed())
