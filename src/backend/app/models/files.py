from __future__ import annotations

from sqlalchemy import Text, ForeignKey, BigInteger, CheckConstraint
import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class SharepointImport(BaseModel, Base):
	"""sharepoint_import table"""

	__tablename__ = "sharepoint_import"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	vk_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"))
	method: Mapped[str] = mapped_column(Text, nullable=False)
	source_url: Mapped[str | None] = mapped_column(Text)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="imports")
	vk: Mapped[object | None] = relationship("VK", back_populates="imports")


class FileAsset(BaseModel, Base):
	"""file_asset table"""

	__tablename__ = "file_asset"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	vk_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"))
	owner_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("user_account.id", ondelete="SET NULL"))
	file_name: Mapped[str] = mapped_column(Text, nullable=False)
	mime_type: Mapped[str] = mapped_column(Text, nullable=False)
	size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
	storage_path: Mapped[str] = mapped_column(Text, nullable=False)
	checksum: Mapped[str | None] = mapped_column(Text)
	origin: Mapped[str] = mapped_column(Text, nullable=False)
	classification: Mapped[str | None] = mapped_column(Text)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="file_assets")
	vk: Mapped[object | None] = relationship("VK", back_populates="file_assets")
	owner_user: Mapped[object | None] = relationship("UserAccount", back_populates="owned_files")
	document_templates: Mapped[list["DocumentTemplate"]] = relationship("DocumentTemplate", back_populates="storage_asset")
	generated_documents: Mapped[list["GeneratedDocument"]] = relationship("GeneratedDocument", back_populates="storage_asset")


