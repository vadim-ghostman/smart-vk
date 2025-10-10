from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.person import (
    CandidateCreate,
    CandidateCreateWithPerson,
    CandidateBulkCreate,
    CandidateResponse,
    PersonCreate,
)
from app.crud.person import candidate_crud, person_crud
from app.utils.auth import get_current_user, require_any_role
from app.utils.security import generate_registration_code
from app.models.iam import UserAccount

router = APIRouter(prefix="/candidates", tags=["Candidates"])


@router.post("", response_model=CandidateResponse, status_code=status.HTTP_201_CREATED)
async def create_candidate(
    candidate_data: CandidateCreateWithPerson,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create a new candidate with person data
    """
    # Check if person exists by email
    person = None
    if candidate_data.person.email:
        person = await person_crud.get_by_email(db, candidate_data.person.email)

    # Create person if doesn't exist
    if not person:
        person = await person_crud.create(db, candidate_data.person.model_dump())

    # Generate registration code if not provided
    reg_code = candidate_data.registration_code or generate_registration_code()

    # Create candidate
    candidate = await candidate_crud.create(
        db,
        {
            "vk_id": candidate_data.vk_id,
            "person_id": person.id,
            "registration_code": reg_code,
        },
    )

    # Return with person
    candidate = await candidate_crud.get_with_person(db, candidate.id)
    return candidate


@router.post("/bulk", response_model=list[CandidateResponse])
async def create_candidates_bulk(
    bulk_data: CandidateBulkCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create multiple candidates at once
    """
    created_candidates = []

    for person_data in bulk_data.candidates:
        # Check if person exists
        person = None
        if person_data.email:
            person = await person_crud.get_by_email(db, person_data.email)

        # Create person if doesn't exist
        if not person:
            person = await person_crud.create(db, person_data.model_dump())

        # Generate registration code
        reg_code = generate_registration_code()

        # Create candidate
        try:
            candidate = await candidate_crud.create(
                db,
                {
                    "vk_id": bulk_data.vk_id,
                    "person_id": person.id,
                    "registration_code": reg_code,
                },
            )
            candidate = await candidate_crud.get_with_person(db, candidate.id)
            created_candidates.append(candidate)
        except Exception:
            continue  # Skip if candidate already exists

    return created_candidates


@router.get("", response_model=list[CandidateResponse])
async def list_candidates(
    vk_id: UUID | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List candidates
    """
    if vk_id:
        candidates = await candidate_crud.get_by_vk(db, vk_id, skip=skip, limit=limit)
    else:
        candidates = await candidate_crud.get_all(db, skip=skip, limit=limit)

    return candidates


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get candidate by ID
    """
    candidate = await candidate_crud.get_with_person(db, candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )
    return candidate


@router.delete("/{candidate_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_candidate(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete candidate
    """
    candidate = await candidate_crud.get(db, candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )

    await candidate_crud.remove(db, candidate_id)
