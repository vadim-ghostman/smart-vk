from pydantic import BaseModel, EmailStr, ConfigDict
from uuid import UUID
from datetime import datetime


class PersonBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr | None = None
    phone: str | None = None


class PersonCreate(PersonBase):
    pass


class PersonUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None


class PersonResponse(PersonBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class CandidateBase(BaseModel):
    vk_id: UUID
    person_id: UUID
    registration_code: str | None = None


class CandidateCreate(CandidateBase):
    pass


class CandidateCreateWithPerson(BaseModel):
    vk_id: UUID
    person: PersonCreate
    registration_code: str | None = None


class CandidateBulkCreate(BaseModel):
    vk_id: UUID
    candidates: list[PersonCreate]


class CandidateUpdate(BaseModel):
    registration_code: str | None = None


class CandidateResponse(CandidateBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    person: PersonResponse
    created_at: datetime
    updated_at: datetime


class CommissionMemberBase(BaseModel):
    vk_id: UUID
    user_id: UUID
    role_in_commission: str | None = None


class CommissionMemberCreate(CommissionMemberBase):
    pass


class CommissionMemberUpdate(BaseModel):
    role_in_commission: str | None = None


class CommissionMemberResponse(CommissionMemberBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class VecnyGestorBase(BaseModel):
    organization_id: UUID
    user_id: UUID


class VecnyGestorCreate(VecnyGestorBase):
    pass


class VecnyGestorResponse(VecnyGestorBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
