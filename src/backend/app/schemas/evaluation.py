from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import List, Dict, Optional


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
    ai_suggestion_id: UUID | None = None  # Optional reference to AI suggestion


class CommissionScoreUpdate(BaseModel):
    score: float | None = None
    notes: str | None = None


class CommissionScoreResponse(CommissionScoreBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    evaluator_user_id: UUID
    ai_suggestion_id: UUID | None = None
    created_at: datetime
    updated_at: datetime


class AIEvaluationSuggestionSummary(BaseModel):
    """Summary of AI suggestion for a criterion"""
    criterion_id: UUID
    criterion_name: str
    suggested_score: float
    max_points: float
    reasoning: str
    key_points: List[str]
    sentiment_analysis: Dict
    transcript_id: UUID


class CandidateEvaluationWithAI(BaseModel):
    """Candidate evaluation with AI suggestions"""
    candidate_id: UUID
    candidate_name: str
    commission_scores: List[CommissionScoreResponse] = []
    ai_suggestions: List[AIEvaluationSuggestionSummary] = []
    written_score: float | None = None
    oral_scores: Dict[str, float] = {}
    ai_suggested_scores: Dict[str, float] = {}
    total_score: float | None = None
    ai_total_suggested: float | None = None


class CandidateEvaluationSummary(BaseModel):
    """Summary of candidate evaluation"""
    candidate_id: UUID
    candidate_name: str
    written_score: float | None = None
    oral_scores: dict[str, float] = {}  # criterion_name -> average_score
    total_score: float | None = None
    rank: int | None = None
    success_percentage: float | None = None
    has_ai_suggestions: bool = False
    ai_suggestions_count: int = 0
