from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class DocumentTemplateBase(BaseModel):
    name: str
    doc_type: str
    format: str
    version: int = 1
    is_active: bool = True


class DocumentTemplateCreate(DocumentTemplateBase):
    organization_id: UUID
    storage_asset_id: UUID


class DocumentTemplateUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None


class DocumentTemplateResponse(DocumentTemplateBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    storage_asset_id: UUID
    created_at: datetime
    updated_at: datetime


class GeneratedDocumentBase(BaseModel):
    vk_id: UUID
    candidate_id: UUID | None = None
    version: int = 1


class GeneratedDocumentCreate(GeneratedDocumentBase):
    template_id: UUID
    storage_asset_id: UUID
    generated_by_user_id: UUID
    checksum: str | None = None


class GeneratedDocumentResponse(GeneratedDocumentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    template_id: UUID
    storage_asset_id: UUID
    generated_by_user_id: UUID
    checksum: str | None
    created_at: datetime
    updated_at: datetime
