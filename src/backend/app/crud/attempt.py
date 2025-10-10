from typing import Sequence
from uuid import UUID
from datetime import datetime
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.attempts import CandidateTestAttempt, CandidateTestResponse


class CandidateTestAttemptCRUD(BaseCRUD[CandidateTestAttempt]):
    async def get_by_candidate(
        self, db: AsyncSession, candidate_id: UUID
    ) -> Sequence[CandidateTestAttempt]:
        result = await db.execute(
            select(CandidateTestAttempt).where(
                CandidateTestAttempt.candidate_id == candidate_id
            )
        )
        return result.scalars().all()

    async def get_by_assignment(
        self, db: AsyncSession, assignment_id: UUID
    ) -> Sequence[CandidateTestAttempt]:
        result = await db.execute(
            select(CandidateTestAttempt).where(
                CandidateTestAttempt.vk_test_assignment_id == assignment_id
            )
        )
        return result.scalars().all()

    async def get_with_responses(
        self, db: AsyncSession, attempt_id: UUID
    ) -> CandidateTestAttempt | None:
        result = await db.execute(
            select(CandidateTestAttempt)
            .where(CandidateTestAttempt.id == attempt_id)
            .options(selectinload(CandidateTestAttempt.responses))
        )
        return result.scalar_one_or_none()

    async def get_by_candidate_and_assignment(
        self, db: AsyncSession, candidate_id: UUID, assignment_id: UUID
    ) -> CandidateTestAttempt | None:
        result = await db.execute(
            select(CandidateTestAttempt).where(
                and_(
                    CandidateTestAttempt.candidate_id == candidate_id,
                    CandidateTestAttempt.vk_test_assignment_id == assignment_id,
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_active_attempt(
        self, db: AsyncSession, candidate_id: UUID
    ) -> CandidateTestAttempt | None:
        """Get active (unsubmitted) attempt for candidate"""
        result = await db.execute(
            select(CandidateTestAttempt).where(
                and_(
                    CandidateTestAttempt.candidate_id == candidate_id,
                    CandidateTestAttempt.submitted_at.is_(None),
                )
            )
        )
        return result.scalar_one_or_none()


class CandidateTestResponseCRUD(BaseCRUD[CandidateTestResponse]):
    async def get_by_attempt(
        self, db: AsyncSession, attempt_id: UUID
    ) -> Sequence[CandidateTestResponse]:
        result = await db.execute(
            select(CandidateTestResponse).where(
                CandidateTestResponse.attempt_id == attempt_id
            )
        )
        return result.scalars().all()

    async def bulk_create(
        self, db: AsyncSession, responses: list[dict]
    ) -> Sequence[CandidateTestResponse]:
        """Create multiple responses at once"""
        objs = [CandidateTestResponse(**data) for data in responses]
        db.add_all(objs)
        await db.commit()
        for obj in objs:
            await db.refresh(obj)
        return objs


candidate_test_attempt_crud = CandidateTestAttemptCRUD(CandidateTestAttempt)
candidate_test_response_crud = CandidateTestResponseCRUD(CandidateTestResponse)
