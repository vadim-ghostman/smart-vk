from __future__ import annotations

from datetime import datetime
from typing import Any
import uuid
from sqlalchemy import Text, Enum as SQLEnum, ForeignKey, Boolean, DateTime, UniqueConstraint, CheckConstraint
from sqlalchemy.dialects.postgresql import INET
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class UserAccount(BaseModel, Base):
	"""user_account table"""

	__tablename__ = "user_account"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	email: Mapped[str] = mapped_column(Text, unique=True, index=True, nullable=False)
	password_hash: Mapped[str] = mapped_column(Text, nullable=False)
	status: Mapped[str] = mapped_column(Text, nullable=False, default="active")

	# Relationships
	organization: Mapped[Any] = relationship("Organization", back_populates="users")
	roles: Mapped[list[Any]] = relationship("UserRole", back_populates="user", cascade="all, delete-orphan")
	mfa_methods: Mapped[list[Any]] = relationship("MfaMethod", back_populates="user", cascade="all, delete-orphan")
	sessions: Mapped[list[Any]] = relationship("Session", back_populates="user", cascade="all, delete-orphan")
	password_reset_tokens: Mapped[list[Any]] = relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")
	owned_files: Mapped[list[Any]] = relationship("FileAsset", back_populates="owner_user")
	requested_break_glass: Mapped[list[Any]] = relationship("BreakGlassEvent", foreign_keys="BreakGlassEvent.requested_by_admin_id", back_populates="requested_by_admin")
	approved_break_glass: Mapped[list[Any]] = relationship("BreakGlassEvent", foreign_keys="BreakGlassEvent.approved_by_admin_id", back_populates="approved_by_admin")
	targeted_break_glass: Mapped[list[Any]] = relationship("BreakGlassEvent", foreign_keys="BreakGlassEvent.target_user_id", back_populates="target_user")
	commission_memberships: Mapped[list[Any]] = relationship("CommissionMember", back_populates="user")
	vecny_gestor_links: Mapped[list[Any]] = relationship("VecnyGestor", back_populates="user")
	generated_documents: Mapped[list[Any]] = relationship("GeneratedDocument", back_populates="generated_by_user")
	imported_person_documents: Mapped[list[Any]] = relationship("PersonDocument", back_populates="imported_by_user")
	audit_logs: Mapped[list[Any]] = relationship("AuditLog", back_populates="user")


class Role(BaseModel, Base):
	"""role table"""

	__tablename__ = "role"

	name: Mapped[str] = mapped_column(Text, unique=True, nullable=False)

	# Relationships
	user_roles: Mapped[list["UserRole"]] = relationship("UserRole", back_populates="role")


class UserRole(BaseModel, Base):
	"""user_role table linking users to roles"""

	__tablename__ = "user_role"

	user_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
	role_id: Mapped["Role"] = mapped_column(ForeignKey("role.id", ondelete="RESTRICT"), nullable=False)

	__table_args__ = (
		UniqueConstraint("user_id", "role_id", name="uq_user_role_user_role"),
	)

	# Relationships
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="roles")
	role: Mapped["Role"] = relationship("Role", back_populates="user_roles")


class MfaMethod(BaseModel, Base):
	"""mfa_method table"""

	__tablename__ = "mfa_method"

	user_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
	type: Mapped[str] = mapped_column(Text, nullable=False)
	enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

	# Relationships
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="mfa_methods")


class Session(BaseModel, Base):
	"""session table"""

	__tablename__ = "session"

	user_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
	expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	ip: Mapped[str | None] = mapped_column(INET)
	user_agent: Mapped[str | None] = mapped_column(Text)
	is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

	# Relationships
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="sessions")


class BreakGlassEvent(BaseModel, Base):
	"""break_glass_event table"""

	__tablename__ = "break_glass_event"

	target_user_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	requested_by_admin_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	approved_by_admin_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	reason: Mapped[str | None] = mapped_column(Text)
	granted_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	granted_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	rotated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

	# Relationships
	target_user: Mapped["UserAccount"] = relationship("UserAccount", foreign_keys=[target_user_id], back_populates="targeted_break_glass")
	requested_by_admin: Mapped["UserAccount"] = relationship("UserAccount", foreign_keys=[requested_by_admin_id], back_populates="requested_break_glass")
	approved_by_admin: Mapped["UserAccount"] = relationship("UserAccount", foreign_keys=[approved_by_admin_id], back_populates="approved_break_glass")


class PasswordResetToken(BaseModel, Base):
	"""password_reset_token table"""

	__tablename__ = "password_reset_token"

	user_id: Mapped["UserAccount"] = mapped_column(ForeignKey("user_account.id", ondelete="CASCADE"), nullable=False)
	token_hash: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
	expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

	# Relationships
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="password_reset_tokens")


