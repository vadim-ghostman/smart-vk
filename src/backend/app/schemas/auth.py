from pydantic import BaseModel, EmailStr, ConfigDict
from uuid import UUID
from datetime import datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID
    roles: list[str]


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    mfa_code: str | None = None


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str


class PasswordChange(BaseModel):
    old_password: str
    new_password: str


class SessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    expires_at: datetime
    ip: str | None
    user_agent: str | None
    is_active: bool
    created_at: datetime


# TOTP schemas
class TOTPSetupResponse(BaseModel):
    secret: str
    qr_code_url: str
    backup_codes: list[str]


class TOTPVerifyRequest(BaseModel):
    code: str


class TOTPEnableRequest(BaseModel):
    code: str


class TOTPDisableRequest(BaseModel):
    password: str
    code: str


class TOTPStatusResponse(BaseModel):
    enabled: bool
