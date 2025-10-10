from __future__ import annotations

from datetime import datetime
import uuid
from sqlalchemy import Text, Integer, Numeric, ForeignKey, UniqueConstraint, DateTime, JSON, Boolean, Index, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class TestBank(BaseModel, Base):
	"""test_bank table"""

	__tablename__ = "test_bank"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	owner_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	subject: Mapped[str] = mapped_column(Text, nullable=False)
	title: Mapped[str] = mapped_column(Text, nullable=False)
	version: Mapped[int] = mapped_column(Integer, nullable=False)
	status: Mapped[str] = mapped_column(Text, nullable=False, default="draft")

	# Relationships
	owner_user: Mapped["UserAccount"] = relationship("UserAccount")
	organization: Mapped["Organization"] = relationship("Organization")
	questions: Mapped[list["TestQuestion"]] = relationship("TestQuestion", back_populates="test_bank", cascade="all, delete-orphan")
	assignments: Mapped[list["VKTestAssignment"]] = relationship("VKTestAssignment", back_populates="test_bank")


class TestQuestion(BaseModel, Base):
	"""test_question table"""

	__tablename__ = "test_question"

	test_bank_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("test_bank.id", ondelete="CASCADE"), nullable=False)
	question_order: Mapped[int] = mapped_column(Integer, nullable=False)
	type: Mapped[str] = mapped_column(Text, nullable=False, default="single_choice")
	prompt: Mapped[str] = mapped_column(Text, nullable=False)
	points: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
	question_metadata: Mapped[dict | None] = mapped_column("metadata", JSON, nullable=True)

	__table_args__ = (
		UniqueConstraint("test_bank_id", "question_order", name="uq_question_order"),
	)

	# Relationships
	test_bank: Mapped["TestBank"] = relationship("TestBank", back_populates="questions")
	choices: Mapped[list["TestChoice"]] = relationship("TestChoice", back_populates="question", cascade="all, delete-orphan")


class TestChoice(BaseModel, Base):
	"""test_choice table"""

	__tablename__ = "test_choice"

	question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("test_question.id", ondelete="CASCADE"), nullable=False)
	choice_label: Mapped[str] = mapped_column(Text, nullable=False)
	choice_text: Mapped[str] = mapped_column(Text, nullable=False)
	is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

	__table_args__ = (
		UniqueConstraint("question_id", "choice_label", name="uq_choice_label"),
		# CREATE UNIQUE INDEX one_correct_choice_per_question ON test_choice (question_id) WHERE is_correct;
		Index("one_correct_choice_per_question", "question_id", unique=True, postgresql_where=text("is_correct")),
	)

	# Relationships
	question: Mapped["TestQuestion"] = relationship("TestQuestion", back_populates="choices")


class VKTestAssignment(BaseModel, Base):
	"""vk_test_assignment table"""

	__tablename__ = "vk_test_assignment"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	test_bank_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("test_bank.id", ondelete="RESTRICT"), nullable=False)
	level: Mapped[str | None] = mapped_column(Text)
	timer_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
	passing_score: Mapped[float | None] = mapped_column(Numeric(6, 2))
	active_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
	active_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

	__table_args__ = (
		UniqueConstraint("vk_id", "test_bank_id", "level", name="uq_vk_test_assignment"),
	)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="assignments")
	test_bank: Mapped["TestBank"] = relationship("TestBank", back_populates="assignments")
	attempts: Mapped[list["CandidateTestAttempt"]] = relationship("CandidateTestAttempt", back_populates="vk_test_assignment")


