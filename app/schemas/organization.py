from pydantic import BaseModel, ConfigDict

from app.schemas.activity import SActivityRead
from app.schemas.building import SBuildingRead


class SOrganizationPhoneRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    phone: str


class SOrganizationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phones: list[SOrganizationPhoneRead]
    building: SBuildingRead
    activities: list[SActivityRead]
