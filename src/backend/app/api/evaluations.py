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
    CandidateEvaluationWithAI,
    AIEvaluationSuggestionSummary,
)
from app.schemas.audio import AIEvaluationSuggestionResponse
from app.crud.evaluation import vk_evaluation_criterion_crud, commission_score_crud
from app.crud.attempt import candidate_test_attempt_crud
from app.crud.person import candidate_crud
from app.crud.audio import ai_evaluation_suggestion_crud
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


# AI Suggestions
@router.get("/ai-suggestions/{candidate_id}", response_model=list[AIEvaluationSuggestionResponse])
async def get_candidate_ai_suggestions(
    candidate_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get AI evaluation suggestions for a candidate
    """
    suggestions = await ai_evaluation_suggestion_crud.get_by_candidate(db, candidate_id)
    return suggestions


@router.get("/vk/{vk_id}/ai-suggestions", response_model=list[AIEvaluationSuggestionResponse])
async def get_vk_ai_suggestions(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get all AI evaluation suggestions for a VK
    """
    suggestions = await ai_evaluation_suggestion_crud.get_by_vk(db, vk_id)
    return suggestions


@router.get("/candidate/{candidate_id}/evaluation-with-ai", response_model=CandidateEvaluationWithAI)
async def get_candidate_evaluation_with_ai(
    candidate_id: UUID,
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get comprehensive candidate evaluation including AI suggestions
    """
    # Get candidate
    candidate = await candidate_crud.get(db, candidate_id)
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    # Get commission scores
    commission_scores = await commission_score_crud.get_by_candidate(db, candidate_id)
    
    # Get AI suggestions
    ai_suggestions = await ai_evaluation_suggestion_crud.get_by_candidate(db, candidate_id)
    
    # Get written test scores
    attempts = await candidate_test_attempt_crud.get_by_candidate(db, candidate_id)
    written_score = sum(float(a.score) for a in attempts if a.score) if attempts else None
    
    # Process oral scores (commission scores)
    oral_scores = {}
    for score in commission_scores:
        criterion_name = score.criterion.name
        if criterion_name not in oral_scores:
            oral_scores[criterion_name] = []
        oral_scores[criterion_name].append(score.score)
    
    # Average oral scores
    oral_scores_avg = {name: sum(scores) / len(scores) for name, scores in oral_scores.items()}
    
    # Process AI suggested scores
    ai_suggested_scores = {}
    ai_suggestions_summary = []
    
    for suggestion in ai_suggestions:
        criterion_name = suggestion.criterion.name
        ai_suggested_scores[criterion_name] = suggestion.suggested_score
        
        ai_suggestions_summary.append(
            AIEvaluationSuggestionSummary(
                criterion_id=suggestion.criterion_id,
                criterion_name=criterion_name,
                suggested_score=suggestion.suggested_score,
                max_points=float(suggestion.criterion.max_points),
                reasoning=suggestion.reasoning,
                key_points=suggestion.key_points,
                sentiment_analysis=suggestion.sentiment_analysis,
                transcript_id=suggestion.transcript_id
            )
        )
    
    # Calculate totals
    total_score = 0.0
    if written_score:
        total_score += written_score
    if oral_scores_avg:
        total_score += sum(oral_scores_avg.values())
    
    ai_total_suggested = sum(ai_suggested_scores.values()) if ai_suggested_scores else None
    
    return CandidateEvaluationWithAI(
        candidate_id=candidate_id,
        candidate_name=f"{candidate.person.first_name} {candidate.person.last_name}",
        commission_scores=commission_scores,
        ai_suggestions=ai_suggestions_summary,
        written_score=written_score,
        oral_scores=oral_scores_avg,
        ai_suggested_scores=ai_suggested_scores,
        total_score=total_score,
        ai_total_suggested=ai_total_suggested
    )


@router.get("/vk/{vk_id}/summary-with-ai", response_model=list[CandidateEvaluationSummary])
async def get_vk_evaluation_summary_with_ai(
    vk_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: UserAccount = Depends(get_current_user),
):
    """
    Get evaluation summary for all candidates in a VK with AI suggestions info
    Enhanced version of the original summary endpoint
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

        # Get AI suggestions count
        ai_suggestions = await ai_evaluation_suggestion_crud.get_by_candidate(db, candidate.id)
        has_ai_suggestions = len(ai_suggestions) > 0
        ai_suggestions_count = len(ai_suggestions)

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
                has_ai_suggestions=has_ai_suggestions,
                ai_suggestions_count=ai_suggestions_count,
            )
        )

    # Sort by total score and assign ranks
    summaries.sort(key=lambda x: x.total_score or 0, reverse=True)
    for idx, summary in enumerate(summaries, start=1):
        summary.rank = idx
        # Calculate success percentage (assuming max possible score)
        if summary.total_score:
            summary.success_percentage = min(100.0, (summary.total_score / 100.0) * 100.0)

    return summaries
