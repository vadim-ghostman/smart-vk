from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from app.schemas.test import TestQuestionPublicResponse


class CandidateTestResponseCreate(BaseModel):
    question_id: UUID
    choice_id: UUID | None = None


class CandidateTestResponseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    attempt_id: UUID
    question_id: UUID
    choice_id: UUID | None
    is_correct: bool | None
    points_awarded: float | None


class CandidateTestAttemptBase(BaseModel):
    candidate_id: UUID
    vk_test_assignment_id: UUID


class CandidateTestAttemptCreate(CandidateTestAttemptBase):
    pass


class CandidateTestAttemptStart(BaseModel):
    vk_test_assignment_id: UUID


class CandidateTestAttemptSubmit(BaseModel):
    responses: list[CandidateTestResponseCreate]


class CandidateTestAttemptResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    candidate_id: UUID
    vk_test_assignment_id: UUID
    started_at: datetime
    submitted_at: datetime | None
    duration_seconds: int | None
    auto_submitted: bool
    score: float | None
    passed: bool | None
    created_at: datetime
    updated_at: datetime


class CandidateTestAttemptWithResponses(CandidateTestAttemptResponse):
    responses: list[CandidateTestResponseResponse] = Field(default_factory=list)


class TestSessionInfo(BaseModel):
    """Info for active test session"""
    model_config = ConfigDict(from_attributes=True)

    assignment_id: UUID
    started_at: datetime
    timer_seconds: int
    elapsed_seconds: int
    time_remaining_seconds: int
    questions: list[Any]  # Will contain TestQuestionPublicResponse objects
