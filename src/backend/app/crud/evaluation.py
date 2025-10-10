from typing import Sequence
from uuid import UUID
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud.base import BaseCRUD
from app.models.eval import VKEvaluationCriterion, CommissionScore


class VKEvaluationCriterionCRUD(BaseCRUD[VKEvaluationCriterion]):
    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID
    ) -> Sequence[VKEvaluationCriterion]:
        result = await db.execute(
            select(VKEvaluationCriterion)
            .where(VKEvaluationCriterion.vk_id == vk_id)
            .order_by(VKEvaluationCriterion.order_index)
        )
        return result.scalars().all()


class CommissionScoreCRUD(BaseCRUD[CommissionScore]):
    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID
    ) -> Sequence[CommissionScore]:
        result = await db.execute(
            select(CommissionScore).where(CommissionScore.vk_id == vk_id)
        )
        return result.scalars().all()

    async def get_by_candidate(
        self, db: AsyncSession, candidate_id: UUID
    ) -> Sequence[CommissionScore]:
        result = await db.execute(
            select(CommissionScore).where(CommissionScore.candidate_id == candidate_id)
        )
        return result.scalars().all()

    async def get_by_evaluator(
        self, db: AsyncSession, evaluator_user_id: UUID
    ) -> Sequence[CommissionScore]:
        result = await db.execute(
            select(CommissionScore).where(
                CommissionScore.evaluator_user_id == evaluator_user_id
            )
        )
        return result.scalars().all()

    async def get_average_scores_for_candidate(
        self, db: AsyncSession, candidate_id: UUID, vk_id: UUID
    ) -> dict[UUID, float]:
        """Get average scores per criterion for a candidate"""
        result = await db.execute(
            select(
                CommissionScore.criterion_id,
                func.avg(CommissionScore.score).label("avg_score"),
            )
            .where(
                and_(
                    CommissionScore.candidate_id == candidate_id,
                    CommissionScore.vk_id == vk_id,
                )
            )
            .group_by(CommissionScore.criterion_id)
        )
        return {row.criterion_id: float(row.avg_score) for row in result}


vk_evaluation_criterion_crud = VKEvaluationCriterionCRUD(VKEvaluationCriterion)
commission_score_crud = CommissionScoreCRUD(CommissionScore)
