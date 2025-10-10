"""
TOTP (Time-based One-Time Password) model extending MfaMethod
"""
from sqlalchemy import Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from uuid import UUID

from app.db.base import Base
from app.models.base import BaseModel
from app.models.iam import MfaMethod


class TotpMethod(BaseModel, Base):
    """totp_method table - extends MfaMethod for TOTP-specific data"""
    
    __tablename__ = "totp_method"
    
    mfa_method_id: Mapped[UUID] = mapped_column(ForeignKey("mfa_method.id", ondelete="CASCADE"), nullable=False)
    secret: Mapped[str] = mapped_column(Text, nullable=False)
    backup_codes: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON string of backup codes
    
    # Relationships
    mfa_method: Mapped["MfaMethod"] = relationship("MfaMethod")