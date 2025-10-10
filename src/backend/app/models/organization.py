from __future__ import annotations

from datetime import date
import uuid
from sqlalchemy import String, Text, Date, JSON, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class Organization(BaseModel, Base):
	"""organization table"""

	__tablename__ = "organization"

	name: Mapped[str] = mapped_column(Text, nullable=False)
	code: Mapped[str | None] = mapped_column(Text, unique=True)

	# Relationships
	users: Mapped[list["UserAccount"]] = relationship("UserAccount", back_populates="organization")
	vks: Mapped[list["VK"]] = relationship("VK", back_populates="organization")
	imports: Mapped[list["SharepointImport"]] = relationship("SharepointImport", back_populates="organization")
	file_assets: Mapped[list["FileAsset"]] = relationship("FileAsset", back_populates="organization")
	document_templates: Mapped[list["DocumentTemplate"]] = relationship("DocumentTemplate", back_populates="organization")
	audit_logs: Mapped[list["AuditLog"]] = relationship("AuditLog", back_populates="organization")
	vecni_gestori: Mapped[list["VecnyGestor"]] = relationship("VecnyGestor", back_populates="organization")


class VK(BaseModel, Base):
	"""vk table (selection procedure)"""

	__tablename__ = "vk"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	code: Mapped[str | None] = mapped_column(Text)
	title: Mapped[str] = mapped_column(Text, nullable=False)
	header_json: Mapped[dict] = mapped_column(JSON, nullable=False)
	start_date: Mapped[date | None] = mapped_column(Date)
	end_date: Mapped[date | None] = mapped_column(Date)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="vks")
	candidates: Mapped[list["Candidate"]] = relationship("Candidate", back_populates="vk")
	commission_members: Mapped[list["CommissionMember"]] = relationship("CommissionMember", back_populates="vk")
	assignments: Mapped[list["VKTestAssignment"]] = relationship("VKTestAssignment", back_populates="vk")
	eval_criteria: Mapped[list["VKEvaluationCriterion"]] = relationship("VKEvaluationCriterion", back_populates="vk")
	generated_documents: Mapped[list["GeneratedDocument"]] = relationship("GeneratedDocument", back_populates="vk")
	imports: Mapped[list["SharepointImport"]] = relationship("SharepointImport", back_populates="vk")
	file_assets: Mapped[list["FileAsset"]] = relationship("FileAsset", back_populates="vk")
	commission_scores: Mapped[list["CommissionScore"]] = relationship("CommissionScore", back_populates="vk")
	session_transcripts: Mapped[list["CandidateSessionTranscript"]] = relationship("CandidateSessionTranscript", back_populates="vk")


