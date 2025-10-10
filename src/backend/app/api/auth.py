from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta

from app.db.session import get_db
from app.schemas.auth import LoginRequest, Token, PasswordResetRequest, PasswordChange, SessionResponse
from app.schemas.user import UserAccountResponse
from app.crud.user import user_account_crud, session_crud
from app.utils.security import verify_password
from app.utils.auth import create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES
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

    # TODO: Handle MFA if required (check login_data.mfa_code)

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
):
    """
    Get current user information
    """
    return current_user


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
