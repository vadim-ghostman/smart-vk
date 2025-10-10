from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.db.session import get_db
from app.schemas.test import (
    TestBankCreate,
    TestBankUpdate,
    TestBankResponse,
    TestBankWithQuestions,
    TestQuestionCreate,
    TestQuestionResponse,
    VKTestAssignmentCreate,
    VKTestAssignmentUpdate,
    VKTestAssignmentResponse,
)
from app.crud.test import test_bank_crud, test_question_crud, test_choice_crud, vk_test_assignment_crud
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount
from app.models.tests import TestQuestion, TestChoice

router = APIRouter(prefix="/tests", tags=["Tests"])


@router.post("/banks", response_model=TestBankResponse, status_code=status.HTTP_201_CREATED)
async def create_test_bank(
    test_data: TestBankCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "vecny_gestor"])),
):
    """
    Create a new test bank with questions
    """
    # Create test bank
    test_dict = test_data.model_dump(exclude={"questions"})
    test_bank = await test_bank_crud.create(db, test_dict)

    # Create questions and choices
    for q_data in test_data.questions:
        q_dict = q_data.model_dump(exclude={"choices"})
        q_dict["test_bank_id"] = test_bank.id
        question = TestQuestion(**q_dict)
        db.add(question)
        await db.flush()

        # Create choices
        for c_data in q_data.choices:
            choice = TestChoice(
                question_id=question.id,
                **c_data.model_dump(),
            )
            db.add(choice)

    await db.commit()
    await db.refresh(test_bank)

    return test_bank


@router.get("/banks", response_model=list[TestBankResponse])
async def list_test_banks(
    organization_id: UUID | None = None,
    owner_user_id: UUID | None = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List test banks
    """
    if organization_id:
        tests = await test_bank_crud.get_by_organization(db, organization_id, skip=skip, limit=limit)
    elif owner_user_id:
        tests = await test_bank_crud.get_by_owner(db, owner_user_id, skip=skip, limit=limit)
    else:
        tests = await test_bank_crud.get_all(db, skip=skip, limit=limit)

    return tests


@router.get("/banks/{test_bank_id}", response_model=TestBankWithQuestions)
async def get_test_bank(
    test_bank_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get test bank with all questions
    """
    test = await test_bank_crud.get_with_questions(db, test_bank_id)
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test bank not found",
        )
    return test


@router.patch("/banks/{test_bank_id}", response_model=TestBankResponse)
async def update_test_bank(
    test_bank_id: UUID,
    test_update: TestBankUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "vecny_gestor"])),
):
    """
    Update test bank
    """
    test = await test_bank_crud.get(db, test_bank_id)
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test bank not found",
        )

    update_data = test_update.model_dump(exclude_unset=True)
    updated_test = await test_bank_crud.update(db, test_bank_id, update_data)
    return updated_test


@router.delete("/banks/{test_bank_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test_bank(
    test_bank_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete test bank
    """
    test = await test_bank_crud.get(db, test_bank_id)
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test bank not found",
        )

    await test_bank_crud.remove(db, test_bank_id)


# VK Test Assignments
@router.post("/assignments", response_model=VKTestAssignmentResponse, status_code=status.HTTP_201_CREATED)
async def create_test_assignment(
    assignment_data: VKTestAssignmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Assign a test to a VK
    """
    assignment = await vk_test_assignment_crud.create(db, assignment_data.model_dump())
    return assignment


@router.get("/assignments", response_model=list[VKTestAssignmentResponse])
async def list_test_assignments(
    vk_id: UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List test assignments
    """
    if vk_id:
        assignments = await vk_test_assignment_crud.get_by_vk(db, vk_id)
    else:
        assignments = await vk_test_assignment_crud.get_all(db)

    return assignments


@router.get("/assignments/{assignment_id}", response_model=VKTestAssignmentResponse)
async def get_test_assignment(
    assignment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get test assignment by ID
    """
    assignment = await vk_test_assignment_crud.get(db, assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test assignment not found",
        )
    return assignment


@router.patch("/assignments/{assignment_id}", response_model=VKTestAssignmentResponse)
async def update_test_assignment(
    assignment_id: UUID,
    assignment_update: VKTestAssignmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Update test assignment
    """
    assignment = await vk_test_assignment_crud.get(db, assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test assignment not found",
        )

    update_data = assignment_update.model_dump(exclude_unset=True)
    updated_assignment = await vk_test_assignment_crud.update(db, assignment_id, update_data)
    return updated_assignment


@router.delete("/assignments/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_test_assignment(
    assignment_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Delete test assignment
    """
    assignment = await vk_test_assignment_crud.get(db, assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test assignment not found",
        )

    await vk_test_assignment_crud.remove(db, assignment_id)
