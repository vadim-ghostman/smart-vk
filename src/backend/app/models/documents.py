from __future__ import annotations

from sqlalchemy import Text, Integer, Boolean, ForeignKey, UniqueConstraint, Index
import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class DocumentTemplate(BaseModel, Base):
	"""document_template table"""

	__tablename__ = "document_template"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	name: Mapped[str] = mapped_column(Text, nullable=False)
	doc_type: Mapped[str] = mapped_column(Text, nullable=False)
	format: Mapped[str] = mapped_column(Text, nullable=False)
	storage_asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("file_asset.id", ondelete="RESTRICT"), nullable=False)
	version: Mapped[int] = mapped_column(Integer, nullable=False)
	is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

	__table_args__ = (
		UniqueConstraint("organization_id", "doc_type", "version", name="uq_template_org_type_version"),
	)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="document_templates")
	storage_asset: Mapped["FileAsset"] = relationship("FileAsset", back_populates="document_templates")
	generated_documents: Mapped[list["GeneratedDocument"]] = relationship("GeneratedDocument", back_populates="template")


class GeneratedDocument(BaseModel, Base):
	"""generated_document table"""

	__tablename__ = "generated_document"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	candidate_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"))
	template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("document_template.id", ondelete="RESTRICT"), nullable=False)
	version: Mapped[int] = mapped_column(Integer, nullable=False)
	storage_asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("file_asset.id", ondelete="RESTRICT"), nullable=False)
	generated_by_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	checksum: Mapped[str | None] = mapped_column(Text)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="generated_documents")
	candidate: Mapped[object | None] = relationship("Candidate", back_populates="generated_documents")
	template: Mapped["DocumentTemplate"] = relationship("DocumentTemplate", back_populates="generated_documents")
	storage_asset: Mapped["FileAsset"] = relationship("FileAsset", back_populates="generated_documents")
	generated_by_user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="generated_documents")

	# Indexes from DDL
	__table_args__ = (
		Index("idx_generated_vk", "vk_id"),
		Index("idx_generated_candidate", "candidate_id"),
	)


class PersonDocument(BaseModel, Base):
	"""person_document table for SharePoint imported documents"""

	__tablename__ = "person_document"

	person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("person.id", ondelete="CASCADE"), nullable=False)
	file_name: Mapped[str] = mapped_column(Text, nullable=False)
	storage_path: Mapped[str] = mapped_column(Text, nullable=False)  # Relative path to storage directory
	mime_type: Mapped[str | None] = mapped_column(Text)
	size_bytes: Mapped[int | None] = mapped_column(Integer)
	sharepoint_url: Mapped[str | None] = mapped_column(Text)  # Original SharePoint URL
	imported_by_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)

	# Relationships
	person: Mapped["Person"] = relationship("Person", back_populates="documents")
	imported_by_user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="imported_person_documents")

	# Indexes
	__table_args__ = (
		Index("idx_person_document_person", "person_id"),
	)
