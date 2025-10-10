from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from app.crud.organization import organization_crud
from app.utils.auth import get_current_user, require_role
from app.models.iam import UserAccount

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    organization: OrganizationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_role("admin")),
):
    """
    Create a new organization (admin only)
    """
    # Check if code already exists
    if organization.code:
        existing = await organization_crud.get_by_code(db, organization.code)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization with this code already exists",
            )

    org = await organization_crud.create(db, organization.model_dump())
    return org


@router.get("", response_model=list[OrganizationResponse])
async def list_organizations(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List all organizations
    """
    orgs = await organization_crud.get_all(db, skip=skip, limit=limit)
    return orgs


@router.get("/{organization_id}", response_model=OrganizationResponse)
async def get_organization(
    organization_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get organization by ID
    """
    org = await organization_crud.get(db, organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )
    return org


@router.patch("/{organization_id}", response_model=OrganizationResponse)
async def update_organization(
    organization_id: UUID,
    organization_update: OrganizationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_role("admin")),
):
    """
    Update organization (admin only)
    """
    org = await organization_crud.get(db, organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    update_data = organization_update.model_dump(exclude_unset=True)
    updated_org = await organization_crud.update(db, organization_id, update_data)
    return updated_org


@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_organization(
    organization_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_role("admin")),
):
    """
    Delete organization (admin only)
    """
    org = await organization_crud.get(db, organization_id)
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    await organization_crud.remove(db, organization_id)
