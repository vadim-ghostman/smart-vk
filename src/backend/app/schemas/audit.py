from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime


class AuditLogBase(BaseModel):
    action: str
    entity_type: str
    entity_id: str | None = None
    actor_role: str | None = None
    data: dict | None = Field(default=None)
    ip: str | None = None
    user_agent: str | None = None


class AuditLogCreate(AuditLogBase):
    organization_id: UUID
    user_id: UUID | None = None


class AuditLogResponse(AuditLogBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    user_id: UUID | None
    created_at: datetime
    updated_at: datetime


class AuditLogFilter(BaseModel):
    organization_id: UUID | None = None
    user_id: UUID | None = None
    entity_type: str | None = None
    entity_id: str | None = None
    action: str | None = None
    from_date: datetime | None = None
    to_date: datetime | None = None
    limit: int = 100
    offset: int = 0
