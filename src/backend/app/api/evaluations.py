from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from uuid import UUID

from app.db.session import get_db
from app.schemas.evaluation import (
    VKEvaluationCriterionCreate,
    VKEvaluationCriterionUpdate,
    VKEvaluationCriterionResponse,
    CommissionScoreCreate,
    CommissionScoreUpdate,
    CommissionScoreResponse,
    CandidateEvaluationSummary,
)
from app.crud.evaluation import vk_evaluation_criterion_crud, commission_score_crud
from app.crud.attempt import candidate_test_attempt_crud
from app.crud.person import candidate_crud
from app.utils.auth import get_current_user, require_any_role
from app.models.iam import UserAccount
from app.models.eval import CommissionScore

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


# Evaluation Criteria
@router.post("/criteria", response_model=VKEvaluationCriterionResponse, status_code=status.HTTP_201_CREATED)
async def create_evaluation_criterion(
    criterion_data: VKEvaluationCriterionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Create evaluation criterion for a VK
    """
    criterion = await vk_evaluation_criterion_crud.create(db, criterion_data.model_dump())
    return criterion


@router.get("/criteria", response_model=list[VKEvaluationCriterionResponse])
async def list_evaluation_criteria(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List evaluation criteria for a VK
    """
    criteria = await vk_evaluation_criterion_crud.get_by_vk(db, vk_id)
    return criteria


@router.patch("/criteria/{criterion_id}", response_model=VKEvaluationCriterionResponse)
async def update_evaluation_criterion(
    criterion_id: UUID,
    criterion_update: VKEvaluationCriterionUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["admin", "super_admin"])),
):
    """
    Update evaluation criterion
    """
    criterion = await vk_evaluation_criterion_crud.get(db, criterion_id)
    if not criterion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Criterion not found",
        )

    update_data = criterion_update.model_dump(exclude_unset=True)
    updated_criterion = await vk_evaluation_criterion_crud.update(db, criterion_id, update_data)
    return updated_criterion


# Commission Scores
@router.post("/scores", response_model=CommissionScoreResponse, status_code=status.HTTP_201_CREATED)
async def create_commission_score(
    score_data: CommissionScoreCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["commission", "admin"])),
):
    """
    Create/update commission score for a candidate
    """
    # Add evaluator user id
    score_dict = score_data.model_dump()
    score_dict["evaluator_user_id"] = current_user.id

    score = await commission_score_crud.create(db, score_dict)
    return score


@router.get("/scores", response_model=list[CommissionScoreResponse])
async def list_commission_scores(
    vk_id: UUID | None = None,
    candidate_id: UUID | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    List commission scores
    """
    if vk_id:
        scores = await commission_score_crud.get_by_vk(db, vk_id)
    elif candidate_id:
        scores = await commission_score_crud.get_by_candidate(db, candidate_id)
    else:
        scores = await commission_score_crud.get_all(db)

    return scores


@router.patch("/scores/{score_id}", response_model=CommissionScoreResponse)
async def update_commission_score(
    score_id: UUID,
    score_update: CommissionScoreUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(require_any_role(["commission", "admin"])),
):
    """
    Update commission score
    """
    score = await commission_score_crud.get(db, score_id)
    if not score:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Score not found",
        )

    # Check if current user is the evaluator
    if score.evaluator_user_id != current_user.id:
        user_roles = [ur.role.name for ur in current_user.roles]
        if "admin" not in user_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only update your own scores",
            )

    update_data = score_update.model_dump(exclude_unset=True)
    updated_score = await commission_score_crud.update(db, score_id, update_data)
    return updated_score


# Summary and Rankings
@router.get("/vk/{vk_id}/summary", response_model=list[CandidateEvaluationSummary])
async def get_vk_evaluation_summary(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get evaluation summary for all candidates in a VK with rankings
    """
    # Get all candidates for this VK
    candidates = await candidate_crud.get_by_vk(db, vk_id)

    summaries = []
    for candidate in candidates:
        # Get written test scores
        attempts = await candidate_test_attempt_crud.get_by_candidate(db, candidate.id)
        written_score = sum(float(a.score) for a in attempts if a.score) if attempts else None

        # Get oral evaluation scores (average per criterion)
        avg_scores = await commission_score_crud.get_average_scores_for_candidate(db, candidate.id, vk_id)

        # Get criteria names
        criteria = await vk_evaluation_criterion_crud.get_by_vk(db, vk_id)
        criteria_map = {c.id: c.name for c in criteria}

        oral_scores = {criteria_map[crit_id]: score for crit_id, score in avg_scores.items() if crit_id in criteria_map}

        # Calculate total
        total = 0.0
        if written_score:
            total += written_score
        if oral_scores:
            total += sum(oral_scores.values())

        summaries.append(
            CandidateEvaluationSummary(
                candidate_id=candidate.id,
                candidate_name=f"{candidate.person.first_name} {candidate.person.last_name}",
                written_score=written_score,
                oral_scores=oral_scores,
                total_score=total,
            )
        )

    # Sort by total score and assign ranks
    summaries.sort(key=lambda x: x.total_score or 0, reverse=True)
    for idx, summary in enumerate(summaries, start=1):
        summary.rank = idx
        # Calculate success percentage (assuming max possible score)
        # This is simplified - in production you'd calculate based on actual max scores
        if summary.total_score:
            summary.success_percentage = min(100.0, (summary.total_score / 100.0) * 100.0)

    return summaries
