from __future__ import annotations

from sqlalchemy import Text, ForeignKey, Index, JSON
from sqlalchemy import desc
import uuid
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class AuditLog(BaseModel, Base):
	"""audit_log table"""

	__tablename__ = "audit_log"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("user_account.id", ondelete="SET NULL"))
	actor_role: Mapped[str | None] = mapped_column(Text)
	action: Mapped[str] = mapped_column(Text, nullable=False)
	entity_type: Mapped[str] = mapped_column(Text, nullable=False)
	entity_id: Mapped[str | None] = mapped_column(Text)
	data: Mapped[dict | None] = mapped_column(JSON)
	ip: Mapped[str | None] = mapped_column(INET)
	user_agent: Mapped[str | None] = mapped_column(Text)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="audit_logs")
	user: Mapped[object | None] = relationship("UserAccount", back_populates="audit_logs")

	# Indexes from DDL
	__table_args__ = (
		Index("idx_audit_org_time", "organization_id", desc("created_at")),
		Index("idx_audit_entity", "entity_type", "entity_id"),
	)


