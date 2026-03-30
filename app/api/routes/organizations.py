from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import ApiKeyDep
from app.db.session import get_db
from app.schemas.organization import SOrganizationRead
from app.services.organization_service import OrganizationService

router = APIRouter(
    prefix="/organizations",
    tags=["organizations"],
)


@router.get(
    "/search",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_name(
    db: Annotated[AsyncSession, Depends(get_db)],
    name: str = Query(..., min_length=1, description="Название или часть названия"),
) -> list[SOrganizationRead]:
    """Поиск организаций по названию (частичное совпадение)."""
    try:
        organizations = await OrganizationService(db).by_name(name)
        return [SOrganizationRead.model_validate(org) for org in organizations]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@router.get(
    "/radius",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_radius(
    db: Annotated[AsyncSession, Depends(get_db)],
    lat: float = Query(..., description="Широта"),
    lon: float = Query(..., description="Долгота"),
    radius: float = Query(..., gt=0, description="Радиус в метрах"),
) -> list[SOrganizationRead]:
    """Поиск организаций в радиусе от заданной точки (географический поиск)."""
    try:
        organizations = await OrganizationService(db).by_radius(lat, lon, radius)
        return [SOrganizationRead.model_validate(org) for org in organizations]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@router.get(
    "/bbox",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_box(
    db: Annotated[AsyncSession, Depends(get_db)],
    min_lat: float = Query(..., description="Минимальная широта"),
    max_lat: float = Query(..., description="Максимальная широта"),
    min_lon: float = Query(..., description="Минимальная долгота"),
    max_lon: float = Query(..., description="Максимальная долгота"),
) -> list[SOrganizationRead]:
    """Поиск организаций в прямоугольной области, заданной координатами углов."""
    try:
        organizations = await OrganizationService(db).by_box(
            min_latitude=min_lat,
            max_latitude=max_lat,
            min_longitude=min_lon,
            max_longitude=max_lon,
        )
        return [SOrganizationRead.model_validate(org) for org in organizations]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")


@router.get(
    "/{organization_id}",
    response_model=SOrganizationRead,
    dependencies=[Depends(ApiKeyDep)],
)
async def get_organization(
    organization_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SOrganizationRead:
    """Получить подробную информацию об организации по ее ID."""
    try:
        organization = await OrganizationService(db).get_organization(organization_id)
        if not organization:
            raise HTTPException(status_code=404, detail="Organization not found")
        return SOrganizationRead.model_validate(organization)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {str(e)}")
