from __future__ import annotations

from datetime import datetime
import uuid
from sqlalchemy import Text, Integer, Numeric, ForeignKey, UniqueConstraint, DateTime, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class CandidateTestAttempt(BaseModel, Base):
	"""candidate_test_attempt table"""

	__tablename__ = "candidate_test_attempt"

	candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"), nullable=False)
	vk_test_assignment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk_test_assignment.id", ondelete="CASCADE"), nullable=False)
	started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
	submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
	duration_seconds: Mapped[int | None] = mapped_column(Integer)
	auto_submitted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
	score: Mapped[float | None] = mapped_column(Numeric(8, 2))
	passed: Mapped[bool | None] = mapped_column(Boolean)

	__table_args__ = (
		UniqueConstraint("candidate_id", "vk_test_assignment_id", name="uq_attempt_candidate_assignment"),
	)

	# Relationships
	candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="attempts")
	vk_test_assignment: Mapped["VKTestAssignment"] = relationship("VKTestAssignment", back_populates="attempts")
	responses: Mapped[list["CandidateTestResponse"]] = relationship("CandidateTestResponse", back_populates="attempt", cascade="all, delete-orphan")

	# Indexes from DDL
	__table_args__ = (
		UniqueConstraint("candidate_id", "vk_test_assignment_id", name="uq_attempt_candidate_assignment"),
		Index("idx_attempt_candidate", "candidate_id"),
		Index("idx_attempt_assignment", "vk_test_assignment_id"),
	)


class CandidateTestResponse(BaseModel, Base):
	"""candidate_test_response table"""

	__tablename__ = "candidate_test_response"

	attempt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidate_test_attempt.id", ondelete="CASCADE"), nullable=False)
	question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("test_question.id", ondelete="RESTRICT"), nullable=False)
	choice_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("test_choice.id", ondelete="RESTRICT"))
	is_correct: Mapped[bool | None] = mapped_column(Boolean)
	points_awarded: Mapped[float | None] = mapped_column(Numeric(6, 2))

	__table_args__ = (
		UniqueConstraint("attempt_id", "question_id", name="uq_response_attempt_question"),
		Index("idx_response_attempt", "attempt_id"),
	)

	# Relationships
	attempt: Mapped["CandidateTestAttempt"] = relationship("CandidateTestAttempt", back_populates="responses")
	question: Mapped["TestQuestion"] = relationship("TestQuestion")
	choice: Mapped[object | None] = relationship("TestChoice")


