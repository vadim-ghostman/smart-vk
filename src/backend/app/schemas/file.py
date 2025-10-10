from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class FileAssetBase(BaseModel):
    file_name: str
    mime_type: str
    size_bytes: int
    origin: str
    classification: str | None = None


class FileAssetCreate(FileAssetBase):
    organization_id: UUID
    vk_id: UUID | None = None
    owner_user_id: UUID | None = None
    storage_path: str
    checksum: str | None = None


class FileAssetResponse(FileAssetBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    vk_id: UUID | None
    owner_user_id: UUID | None
    storage_path: str
    checksum: str | None
    created_at: datetime
    updated_at: datetime


class SharepointImportBase(BaseModel):
    method: str
    source_url: str | None = None


class SharepointImportCreate(SharepointImportBase):
    organization_id: UUID
    vk_id: UUID | None = None


class SharepointImportResponse(SharepointImportBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    vk_id: UUID | None
    created_at: datetime
    updated_at: datetime
