from __future__ import annotations

import uuid
from datetime import datetime
from sqlalchemy import Text, Integer, Numeric, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class CandidateSessionTranscript(BaseModel, Base):
	"""candidate_session_transcript table"""

	__tablename__ = "candidate_session_transcript"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"), nullable=False)
	commission_member_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	audio_file_path: Mapped[str | None] = mapped_column(Text)
	transcript_text: Mapped[str | None] = mapped_column(Text)
	started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
	duration_seconds: Mapped[int | None] = mapped_column(Integer)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="session_transcripts")
	candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="session_transcripts")
	commission_member: Mapped["UserAccount"] = relationship("UserAccount")
	ai_suggestions: Mapped[list["AIEvaluationSuggestion"]] = relationship("AIEvaluationSuggestion", back_populates="transcript", cascade="all, delete-orphan")


class AIEvaluationSuggestion(BaseModel, Base):
	"""ai_evaluation_suggestion table"""

	__tablename__ = "ai_evaluation_suggestion"

	transcript_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidate_session_transcript.id", ondelete="CASCADE"), nullable=False)
	criterion_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk_evaluation_criterion.id", ondelete="CASCADE"), nullable=False)
	suggested_score: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
	reasoning: Mapped[str] = mapped_column(Text, nullable=False)
	key_points: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
	sentiment_analysis: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

	# Relationships
	transcript: Mapped["CandidateSessionTranscript"] = relationship("CandidateSessionTranscript", back_populates="ai_suggestions")
	criterion: Mapped["VKEvaluationCriterion"] = relationship("VKEvaluationCriterion")
