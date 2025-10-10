from pydantic import BaseModel, ConfigDict
from uuid import UUID
from datetime import datetime
from typing import Dict, List


class CandidateSessionTranscriptBase(BaseModel):
    vk_id: UUID
    candidate_id: UUID
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: int | None = None


class CandidateSessionTranscriptCreate(CandidateSessionTranscriptBase):
    commission_member_id: UUID
    audio_file_path: str | None = None
    transcript_text: str | None = None


class CandidateSessionTranscriptUpdate(BaseModel):
    audio_file_path: str | None = None
    transcript_text: str | None = None
    ended_at: datetime | None = None
    duration_seconds: int | None = None


class CandidateSessionTranscriptResponse(CandidateSessionTranscriptBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    commission_member_id: UUID
    audio_file_path: str | None = None
    transcript_text: str | None = None
    created_at: datetime
    updated_at: datetime


class AIEvaluationSuggestionBase(BaseModel):
    transcript_id: UUID
    criterion_id: UUID
    suggested_score: float
    reasoning: str
    key_points: List[str] = []
    sentiment_analysis: Dict = {}


class AIEvaluationSuggestionCreate(AIEvaluationSuggestionBase):
    pass


class AIEvaluationSuggestionResponse(AIEvaluationSuggestionBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime


class AudioStreamMessage(BaseModel):
    """WebSocket message for audio streaming"""
    type: str  # "audio_chunk", "start_session", "end_session"
    data: bytes | None = None
    session_id: UUID | None = None


class TranscriptionRequest(BaseModel):
    """Request to transcribe audio session"""
    session_id: UUID
    language: str | None = None


class TranscriptionResponse(BaseModel):
    """Response after transcription completion"""
    session_id: UUID
    transcript_text: str
    confidence: float | None = None
    processing_time_seconds: float | None = None


class AIAnalysisRequest(BaseModel):
    """Request for AI analysis of transcript"""
    transcript_id: UUID
    criteria_ids: List[UUID] | None = None  # If None, analyze all criteria for the VK


class AIAnalysisResponse(BaseModel):
    """Response after AI analysis completion"""
    transcript_id: UUID
    suggestions: List[AIEvaluationSuggestionResponse]
    processing_time_seconds: float | None = None


class SessionSummary(BaseModel):
    """Summary of candidate session with AI suggestions"""
    transcript: CandidateSessionTranscriptResponse
    candidate_name: str
    vk_name: str
    commission_member_name: str
    ai_suggestions: List[AIEvaluationSuggestionResponse]
    total_suggested_score: float | None = None
