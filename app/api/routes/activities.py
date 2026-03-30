from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import ApiKeyDep
from app.db.session import get_db
from app.schemas.activity import (
    SActivityCreate,
    SActivityRead,
    SActivityTreeNode,
    SActivityUpdate,
)
from app.schemas.organization import SOrganizationRead
from app.services.activity_service import ActivityService
from app.services.organization_service import OrganizationService

router = APIRouter(prefix="/activities", tags=["activities"])


@router.get(
    "", response_model=list[SActivityTreeNode], dependencies=[Depends(ApiKeyDep)]
)
async def list_activities(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SActivityTreeNode]:
    return await ActivityService(db).list_tree()


@router.get(
    "/{activity_id}/organizations",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_activity(
    activity_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SOrganizationRead]:
    organizations = await OrganizationService(db).by_activity(activity_id)
    return [SOrganizationRead.model_validate(org) for org in organizations]


@router.get(
    "/{activity_id}/organizations/recursive",
    response_model=list[SOrganizationRead],
    dependencies=[Depends(ApiKeyDep)],
)
async def organizations_by_activity_tree(
    activity_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[SOrganizationRead]:
    organizations = await OrganizationService(db).by_activity_tree(activity_id)
    return [SOrganizationRead.model_validate(org) for org in organizations]


@router.post(
    "",
    response_model=SActivityRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(ApiKeyDep)],
)
async def create_activity(
    payload: SActivityCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SActivityRead:
    try:
        activity = await ActivityService(db).create(payload)
        return SActivityRead.model_validate(activity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put(
    "/{activity_id}",
    response_model=SActivityRead,
    dependencies=[Depends(ApiKeyDep)],
)
async def update_activity(
    activity_id: int,
    payload: SActivityUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> SActivityRead:
    try:
        activity = await ActivityService(db).update(activity_id, payload)
        return SActivityRead.model_validate(activity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
