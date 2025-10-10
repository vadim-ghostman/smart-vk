from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID

from app.db.session import get_db
from app.schemas.vk import VKCreate, VKUpdate, VKResponse, VKWithStats
from app.crud.organization import vk_crud
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount
from app.models.organization import VK
from app.models.people import Candidate
from app.models.tests import VKTestAssignment

router = APIRouter(prefix="/vks", tags=["Selection Procedures (VK)"])


@router.post("", response_model=VKResponse, status_code=status.HTTP_201_CREATED)
async def create_vk(
    vk_data: VKCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create a new VK (selection procedure)
    """
    vk = await vk_crud.create(db, vk_data.model_dump())
    return vk


@router.get("", response_model=list[VKWithStats])
async def list_vks(
    organization_id: UUID | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List VKs with statistics
    """
    if organization_id:
        vks = await vk_crud.get_by_organization(db, organization_id, skip=skip, limit=limit)
    else:
        vks = await vk_crud.get_all(db, skip=skip, limit=limit)

    # Add statistics
    result = []
    for vk in vks:
        # Count candidates
        candidate_count = await db.scalar(
            select(func.count(Candidate.id)).where(Candidate.vk_id == vk.id)
        )

        # Count test assignments
        test_count = await db.scalar(
            select(func.count(VKTestAssignment.id)).where(VKTestAssignment.vk_id == vk.id)
        )

        vk_with_stats = VKWithStats(
            **vk.__dict__,
            candidate_count=candidate_count or 0,
            test_count=test_count or 0,
            active_test_count=0,  # TODO: implement based on active_from/active_until
        )
        result.append(vk_with_stats)

    return result


@router.get("/{vk_id}", response_model=VKResponse)
async def get_vk(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get VK by ID
    """
    vk = await vk_crud.get(db, vk_id)
    if not vk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="VK not found",
        )
    return vk


@router.patch("/{vk_id}", response_model=VKResponse)
async def update_vk(
    vk_id: UUID,
    vk_update: VKUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Update VK
    """
    vk = await vk_crud.get(db, vk_id)
    if not vk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="VK not found",
        )

    update_data = vk_update.model_dump(exclude_unset=True)
    updated_vk = await vk_crud.update(db, vk_id, update_data)
    return updated_vk


@router.delete("/{vk_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_vk(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete VK
    """
    vk = await vk_crud.get(db, vk_id)
    if not vk:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="VK not found",
        )

    await vk_crud.remove(db, vk_id)
