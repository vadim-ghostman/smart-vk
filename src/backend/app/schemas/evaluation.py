from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime


class VKEvaluationCriterionBase(BaseModel):
    name: str
    max_points: float
    order_index: int


class VKEvaluationCriterionCreate(VKEvaluationCriterionBase):
    vk_id: UUID


class VKEvaluationCriterionUpdate(BaseModel):
    name: str | None = None
    max_points: float | None = None
    order_index: int | None = None


class VKEvaluationCriterionResponse(VKEvaluationCriterionBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    vk_id: UUID
    created_at: datetime
    updated_at: datetime


class CommissionScoreBase(BaseModel):
    vk_id: UUID
    candidate_id: UUID
    criterion_id: UUID
    score: float
    notes: str | None = None


class CommissionScoreCreate(CommissionScoreBase):
    pass


class CommissionScoreUpdate(BaseModel):
    score: float | None = None
    notes: str | None = None


class CommissionScoreResponse(CommissionScoreBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    evaluator_user_id: UUID
    created_at: datetime
    updated_at: datetime


class CandidateEvaluationSummary(BaseModel):
    """Summary of candidate evaluation"""
    candidate_id: UUID
    candidate_name: str
    written_score: float | None = None
    oral_scores: dict[str, float] = {}  # criterion_name -> average_score
    total_score: float | None = None
    rank: int | None = None
    success_percentage: float | None = None
