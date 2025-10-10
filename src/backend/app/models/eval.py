from __future__ import annotations

import uuid
from sqlalchemy import Text, Integer, Numeric, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class VKEvaluationCriterion(BaseModel, Base):
	"""vk_evaluation_criterion table"""

	__tablename__ = "vk_evaluation_criterion"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	name: Mapped[str] = mapped_column(Text, nullable=False)
	max_points: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
	order_index: Mapped[int] = mapped_column(Integer, nullable=False)

	__table_args__ = (
		UniqueConstraint("vk_id", "order_index", name="uq_eval_order"),
		UniqueConstraint("vk_id", "name", name="uq_eval_name"),
	)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="eval_criteria")
	scores: Mapped[list["CommissionScore"]] = relationship("CommissionScore", back_populates="criterion")


class CommissionScore(BaseModel, Base):
	"""commission_score table"""

	__tablename__ = "commission_score"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	candidate_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("candidate.id", ondelete="CASCADE"), nullable=False)
	evaluator_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	criterion_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk_evaluation_criterion.id", ondelete="CASCADE"), nullable=False)
	score: Mapped[float] = mapped_column(Numeric(6, 2), nullable=False)
	notes: Mapped[str | None] = mapped_column(Text)
	ai_suggestion_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("ai_evaluation_suggestion.id", ondelete="SET NULL"))

	__table_args__ = (
		UniqueConstraint("candidate_id", "evaluator_user_id", "criterion_id", name="uq_commission_score_unique"),
	)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="commission_scores")
	candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="commission_scores")
	evaluator_user: Mapped["UserAccount"] = relationship("UserAccount")
	criterion: Mapped["VKEvaluationCriterion"] = relationship("VKEvaluationCriterion", back_populates="scores")
	ai_suggestion: Mapped["AIEvaluationSuggestion"] = relationship("AIEvaluationSuggestion")


