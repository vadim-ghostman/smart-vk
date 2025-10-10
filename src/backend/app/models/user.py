from sqlalchemy import String, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
import enum

from app.db.base import Base
from app.models.base import BaseModel


class UserRole(enum.Enum):
	"""User role enumeration"""
	ADMIN = "admin"
	SUPER_ADMIN = "super_admin"
	CANDIDATE = "candidate"
	COMMISSION = "commission"


class Users(BaseModel, Base):
	"""Users table model"""

	name: Mapped[str] = mapped_column(String(255), nullable=False)
	email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
	password: Mapped[str] = mapped_column(String(255), nullable=False)
	roles: Mapped[UserRole] = mapped_column(
		SQLEnum(UserRole, native_enum=False),
		nullable=False,
		default=UserRole.CANDIDATE
	)
