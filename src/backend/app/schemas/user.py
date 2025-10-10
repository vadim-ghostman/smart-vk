from pydantic import BaseModel, EmailStr, ConfigDict, Field, field_validator
from uuid import UUID
from datetime import datetime
from typing import Any, Optional


class RoleBase(BaseModel):
    name: str


class RoleResponse(RoleBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class UserAccountBase(BaseModel):
    email: EmailStr
    status: str = "active"


class UserAccountCreate(UserAccountBase):
    password: str
    organization_id: UUID
    first_name: str = ""
    last_name: str = ""
    role_names: list[str] = Field(default_factory=list)


class UserAccountBulkCreate(BaseModel):
    users: list[UserAccountCreate]


class UserAccountUpdate(BaseModel):
    email: EmailStr | None = None
    first_name: str | None = None
    last_name: str | None = None
    status: str | None = None
    role_names: list[str] | None = None


class UserAccountResponse(UserAccountBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    roles: list[RoleResponse] = Field(default_factory=list)
    person: Optional[dict] = None
    created_at: datetime
    updated_at: datetime

    @field_validator("roles", mode="before")
    @classmethod
    def extract_roles(cls, v: Any) -> list[Any]:
        """Extract Role objects from UserRole associations"""
        if not v:
            return []
        # If it's a list of UserRole objects, extract the role attribute
        if hasattr(v[0], "role"):
            return [user_role.role for user_role in v]
        # Otherwise return as-is (already Role objects)
        return v


class MfaMethodBase(BaseModel):
    type: str
    enabled: bool = True


class MfaMethodCreate(MfaMethodBase):
    user_id: UUID


class MfaMethodResponse(MfaMethodBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    user_id: UUID
    created_at: datetime
