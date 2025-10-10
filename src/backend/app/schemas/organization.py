from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class OrganizationBase(BaseModel):
    name: str
    code: str | None = None


class OrganizationCreate(OrganizationBase):
    pass


class OrganizationUpdate(BaseModel):
    name: str | None = None
    code: str | None = None


class OrganizationResponse(OrganizationBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
