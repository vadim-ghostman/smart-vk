from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.db.session import get_db
from app.schemas.auth import (
    LoginRequest, Token, PasswordResetRequest, PasswordChange, SessionResponse,
    TOTPSetupResponse, TOTPVerifyRequest, TOTPEnableRequest, TOTPDisableRequest, TOTPStatusResponse
)
from app.schemas.user import UserAccountResponse
from app.models.people import Person
from app.crud.user import user_account_crud, session_crud
from app.crud.totp import totp_method_crud
from app.utils.security import verify_password
from app.utils.auth import create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
from app.utils.totp import (
    generate_totp_secret, generate_totp_qr_code, verify_totp_code, 
    generate_backup_codes, get_current_totp_code
)
from sqlalchemy import select
from app.models.iam import UserAccount, Session as SessionModel
from uuid import UUID
from datetime import datetime, timezone

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate user and return JWT token
    """
    # Get user by email
    user = await user_account_crud.get_by_email(db, login_data.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Verify password
    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    # Check if user is active
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is not active",
        )

    # Handle TOTP verification if enabled
    totp_method = await totp_method_crud.get_by_user(db, user.id)
    if totp_method:
        if not login_data.mfa_code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="MFA code required for this account",
            )
        
        if not verify_totp_code(totp_method.secret, login_data.mfa_code):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid MFA code",
            )

    # Get user roles
    role_names = [ur.role.name for ur in user.roles]

    # Create access token
    access_token = create_access_token(
        data={"sub": str(user.id), "roles": role_names},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    )

    # Create session record
    session = SessionModel(
        user_id=user.id,
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        is_active=True,
    )
    db.add(session)
    await db.commit()

    return Token(
        access_token=access_token,
        user_id=user.id,
        roles=role_names,
    )


@router.get("/me", response_model=UserAccountResponse)
async def get_current_user_info(
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get current user information with person data if available
    """
    person_result = await db.execute(
        select(Person).where(Person.email == current_user.email)
    )
    person = person_result.scalar_one_or_none()

    user_dict = {
        "id": current_user.id,
        "email": current_user.email,
        "status": current_user.status,
        "organization_id": current_user.organization_id,
        "roles": current_user.roles,
        "created_at": current_user.created_at,
        "updated_at": current_user.updated_at,
    }

    if person:
        user_dict["person"] = {
            "first_name": person.first_name,
            "last_name": person.last_name,
            "phone": person.phone,
        }

    return user_dict


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Change user password
    """
    # Verify old password
    if not verify_password(password_data.old_password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password",
        )

    # Update password
    from app.utils.security import hash_password
    new_hash = hash_password(password_data.new_password)
    await user_account_crud.update(db, current_user.id, {"password_hash": new_hash})

    return {"message": "Password changed successfully"}


@router.get("/sessions", response_model=list[SessionResponse])
async def list_user_sessions(
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all active sessions for current user
    """
    sessions = await session_crud.get_by_user(db, current_user.id, active_only=True)
    return sessions


@router.delete("/sessions/{session_id}")
async def terminate_session(
    session_id: UUID,
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Terminate a specific session
    """
    session = await session_crud.get(db, session_id)
    if not session or session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Session not found",
        )

    await session_crud.deactivate(db, session_id)
    return {"message": "Session terminated"}


@router.post("/logout")
async def logout(
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Logout current user (deactivate all sessions)
    """
    sessions = await session_crud.get_by_user(db, current_user.id, active_only=True)
    for session in sessions:
        await session_crud.deactivate(db, session.id)

    return {"message": "Logged out successfully"}


# TOTP endpoints
@router.get("/totp/status", response_model=TOTPStatusResponse)
async def get_totp_status(
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get TOTP status for current user
    """
    totp_method = await totp_method_crud.get_by_user(db, current_user.id)
    return TOTPStatusResponse(enabled=totp_method is not None)


@router.post("/totp/setup", response_model=TOTPSetupResponse)
async def setup_totp(
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Setup TOTP for current user (generate secret and QR code)
    """
    # Check if TOTP is already enabled
    existing_totp = await totp_method_crud.get_by_user(db, current_user.id)
    if existing_totp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="TOTP is already enabled for this account",
        )
    
    # Generate new secret
    secret = generate_totp_secret()
    
    # Generate QR code
    qr_code_url = generate_totp_qr_code(secret, current_user.email)
    
    # Generate backup codes
    backup_codes = generate_backup_codes()
    
    # Store secret temporarily (not enabled yet)
    await totp_method_crud.create_for_user(db, current_user.id, secret, backup_codes)
    
    return TOTPSetupResponse(
        secret=secret,
        qr_code_url=qr_code_url,
        backup_codes=backup_codes
    )


@router.post("/totp/verify")
async def verify_totp_setup(
    verify_data: TOTPVerifyRequest,
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Verify TOTP setup with a test code
    """
    totp_method = await totp_method_crud.get_by_user_including_disabled(db, current_user.id)
    if not totp_method:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No TOTP method found. Please setup TOTP first.",
        )
    
    if not verify_totp_code(totp_method.secret, verify_data.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid TOTP code",
        )
    
    return {"message": "TOTP code verified successfully"}


@router.post("/totp/enable")
async def enable_totp(
    enable_data: TOTPEnableRequest,
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Enable TOTP for current user after verification
    """
    totp_method = await totp_method_crud.get_by_user_including_disabled(db, current_user.id)
    if not totp_method:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No TOTP method found. Please setup TOTP first.",
        )
    
    # Verify the code one more time before enabling
    if not verify_totp_code(totp_method.secret, enable_data.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid TOTP code",
        )
    
    # Enable TOTP
    await totp_method_crud.enable_for_user(db, current_user.id)
    
    return {"message": "TOTP enabled successfully"}


@router.post("/totp/disable")
async def disable_totp(
    disable_data: TOTPDisableRequest,
    current_user: UserAccount = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Disable TOTP for current user
    """
    totp_method = await totp_method_crud.get_by_user(db, current_user.id)
    if not totp_method:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="TOTP is not enabled for this account",
        )
    
    # Verify password
    if not verify_password(disable_data.password, current_user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password",
        )
    
    # Verify TOTP code
    if not verify_totp_code(totp_method.secret, disable_data.code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid TOTP code",
        )
    
    # Disable TOTP
    await totp_method_crud.disable_for_user(db, current_user.id)
    
    return {"message": "TOTP disabled successfully"}
