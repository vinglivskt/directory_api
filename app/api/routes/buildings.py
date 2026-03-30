from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import ApiKeyDep
from app.db.session import get_db
from app.schemas.building import SBuildingRead
from app.schemas.organization import SOrganizationRead
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get("", response_model=list[SBuildingRead], dependencies=[Depends(ApiKeyDep)])
async def list_buildings(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SBuildingRead]:
    """Получить список всех зданий."""
    buildings = await OrganizationService(db).list_buildings()
    return [SBuildingRead.model_validate(building) for building in buildings]


@router.get(
    "/{building_id}/organizations",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_building(
    building_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SOrganizationRead]:
    """Получить организации, расположенные в конкретном здании."""
    organizations = await OrganizationService(db).by_building(building_id)
    return [SOrganizationRead.model_validate(org) for org in organizations]
