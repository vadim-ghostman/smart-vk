from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.audit import AuditLogResponse, AuditLogFilter
from app.crud.audit import audit_log_crud
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("", response_model=list[AuditLogResponse])
async def list_audit_logs(
    organization_id: UUID | None = None,
    user_id: UUID | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    action: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    List audit logs with filters
    """
    logs = await audit_log_crud.filter_logs(
        db,
        organization_id=organization_id,
        user_id=user_id,
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        skip=skip,
        limit=limit,
    )
    return logs


@router.get("/organization/{organization_id}", response_model=list[AuditLogResponse])
async def get_organization_audit_logs(
    organization_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Get audit logs for an organization
    """
    logs = await audit_log_crud.get_by_organization(db, organization_id, skip=skip, limit=limit)
    return logs


@router.get("/user/{user_id}", response_model=list[AuditLogResponse])
async def get_user_audit_logs(
    user_id: UUID,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Get audit logs for a user
    """
    logs = await audit_log_crud.get_by_user(db, user_id, skip=skip, limit=limit)
    return logs


@router.get("/entity/{entity_type}/{entity_id}", response_model=list[AuditLogResponse])
async def get_entity_audit_logs(
    entity_type: str,
    entity_id: str,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Get audit logs for a specific entity
    """
    logs = await audit_log_crud.get_by_entity(db, entity_type, entity_id, skip=skip, limit=limit)
    return logs
