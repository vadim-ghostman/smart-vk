from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from datetime import datetime, timezone

from app.db.session import get_db
from app.schemas.attempt import (
    CandidateTestAttemptStart,
    CandidateTestAttemptSubmit,
    CandidateTestAttemptResponse,
    CandidateTestAttemptWithResponses,
    TestSessionInfo,
)
from app.schemas.test import TestQuestionPublicResponse, TestChoicePublicResponse
from app.crud.attempt import candidate_test_attempt_crud, candidate_test_response_crud
from app.crud.test import vk_test_assignment_crud, test_bank_crud, test_choice_crud
from app.crud.person import candidate_crud
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount
from app.models.attempts import CandidateTestAttempt

router = APIRouter(prefix="/attempts", tags=["Test Attempts"])


@router.post("/start", response_model=TestSessionInfo)
async def start_test_attempt(
    start_data: CandidateTestAttemptStart,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Start a new test attempt for current user (candidate)
    """
    # Find candidate by user email
    # Note: This assumes candidate's person email matches user email
    candidate = None
    result = await db.execute(
        select(CandidateTestAttempt).where(CandidateTestAttempt.vk_test_assignment_id == start_data.vk_test_assignment_id)
    )

    # For now, we'll need to get candidate_id from request or session
    # This is simplified - in production you'd link user to candidate properly
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Candidate identification not yet implemented. Pass candidate_id in the request.",
    )


@router.post("/{candidate_id}/start", response_model=CandidateTestAttemptResponse)
async def start_test_for_candidate(
    candidate_id: UUID,
    start_data: CandidateTestAttemptStart,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Start a test attempt for a specific candidate
    """
    # Check if candidate exists
    candidate = await candidate_crud.get(db, candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found",
        )

    # Check if assignment exists
    assignment = await vk_test_assignment_crud.get(db, start_data.vk_test_assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test assignment not found",
        )

    # Check if attempt already exists
    existing = await candidate_test_attempt_crud.get_by_candidate_and_assignment(
        db, candidate_id, start_data.vk_test_assignment_id
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test attempt already exists for this candidate",
        )

    # Create new attempt
    attempt = await candidate_test_attempt_crud.create(
        db,
        {
            "candidate_id": candidate_id,
            "vk_test_assignment_id": start_data.vk_test_assignment_id,
            "started_at": datetime.now(timezone.utc),
        },
    )

    return attempt


@router.post("/{attempt_id}/submit", response_model=CandidateTestAttemptWithResponses)
async def submit_test_attempt(
    attempt_id: UUID,
    submit_data: CandidateTestAttemptSubmit,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Submit a test attempt with answers
    """
    # Get attempt
    attempt = await candidate_test_attempt_crud.get(db, attempt_id)
    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attempt not found",
        )

    if attempt.submitted_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Attempt already submitted",
        )

    # Get assignment to check timer
    assignment = await vk_test_assignment_crud.get(db, attempt.vk_test_assignment_id)
    if not assignment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assignment not found",
        )

    # Calculate duration
    now = datetime.now(timezone.utc)
    duration = int((now - attempt.started_at).total_seconds())

    # Check if auto-submitted (time exceeded)
    auto_submitted = duration > assignment.timer_seconds

    # Score the test
    total_score = 0.0
    response_data = []

    for resp in submit_data.responses:
        # Get correct choice
        correct_choice = await test_choice_crud.get_correct_choice(db, resp.question_id)

        is_correct = False
        points = 0.0

        if correct_choice and resp.choice_id == correct_choice.id:
            is_correct = True
            # Get question to get points
            from app.crud.test import test_question_crud
            question = await test_question_crud.get(db, resp.question_id)
            if question:
                points = float(question.points)
                total_score += points

        response_data.append(
            {
                "attempt_id": attempt_id,
                "question_id": resp.question_id,
                "choice_id": resp.choice_id,
                "is_correct": is_correct,
                "points_awarded": points,
            }
        )

    # Create all responses
    await candidate_test_response_crud.bulk_create(db, response_data)

    # Determine if passed
    passed = None
    if assignment.passing_score:
        passed = total_score >= float(assignment.passing_score)

    # Update attempt
    updated_attempt = await candidate_test_attempt_crud.update(
        db,
        attempt_id,
        {
            "submitted_at": now,
            "duration_seconds": duration,
            "auto_submitted": auto_submitted,
            "score": total_score,
            "passed": passed,
        },
    )

    # Return with responses
    attempt_with_responses = await candidate_test_attempt_crud.get_with_responses(db, attempt_id)
    return attempt_with_responses


@router.get("/{attempt_id}", response_model=CandidateTestAttemptWithResponses)
async def get_attempt(
    attempt_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get test attempt details
    """
    attempt = await candidate_test_attempt_crud.get_with_responses(db, attempt_id)
    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attempt not found",
        )
    return attempt


@router.get("/candidate/{candidate_id}", response_model=list[CandidateTestAttemptResponse])
async def list_candidate_attempts(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List all attempts for a candidate
    """
    attempts = await candidate_test_attempt_crud.get_by_candidate(db, candidate_id)
    return attempts
