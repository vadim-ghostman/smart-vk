from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import date, datetime


class VKBase(BaseModel):
    title: str
    code: str | None = None
    header_json: dict = Field(default_factory=dict)
    start_date: date | None = None
    end_date: date | None = None


class VKCreate(VKBase):
    organization_id: UUID


class VKUpdate(BaseModel):
    title: str | None = None
    code: str | None = None
    header_json: dict | None = None
    start_date: date | None = None
    end_date: date | None = None


class VKResponse(VKBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    created_at: datetime
    updated_at: datetime


class VKWithStats(VKResponse):
    candidate_count: int = 0
    test_count: int = 0
    active_test_count: int = 0
