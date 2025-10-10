from typing import Sequence
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.tests import TestBank, TestQuestion, TestChoice, VKTestAssignment


class TestBankCRUD(BaseCRUD[TestBank]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID, skip: int = 0, limit: int = 100
    ) -> Sequence[TestBank]:
        result = await db.execute(
            select(TestBank)
            .where(TestBank.organization_id == organization_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_questions(self, db: AsyncSession, test_bank_id: UUID) -> TestBank | None:
        result = await db.execute(
            select(TestBank)
            .where(TestBank.id == test_bank_id)
            .options(
                selectinload(TestBank.questions).selectinload(TestQuestion.choices)
            )
        )
        return result.scalar_one_or_none()

    async def get_by_owner(
        self, db: AsyncSession, owner_user_id: UUID, skip: int = 0, limit: int = 100
    ) -> Sequence[TestBank]:
        result = await db.execute(
            select(TestBank)
            .where(TestBank.owner_user_id == owner_user_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


class TestQuestionCRUD(BaseCRUD[TestQuestion]):
    async def get_by_test_bank(
        self, db: AsyncSession, test_bank_id: UUID
    ) -> Sequence[TestQuestion]:
        result = await db.execute(
            select(TestQuestion)
            .where(TestQuestion.test_bank_id == test_bank_id)
            .options(selectinload(TestQuestion.choices))
            .order_by(TestQuestion.question_order)
        )
        return result.scalars().all()

    async def get_with_choices(
        self, db: AsyncSession, question_id: UUID
    ) -> TestQuestion | None:
        result = await db.execute(
            select(TestQuestion)
            .where(TestQuestion.id == question_id)
            .options(selectinload(TestQuestion.choices))
        )
        return result.scalar_one_or_none()


class TestChoiceCRUD(BaseCRUD[TestChoice]):
    async def get_by_question(
        self, db: AsyncSession, question_id: UUID
    ) -> Sequence[TestChoice]:
        result = await db.execute(
            select(TestChoice).where(TestChoice.question_id == question_id)
        )
        return result.scalars().all()

    async def get_correct_choice(
        self, db: AsyncSession, question_id: UUID
    ) -> TestChoice | None:
        result = await db.execute(
            select(TestChoice).where(
                and_(TestChoice.question_id == question_id, TestChoice.is_correct == True)
            )
        )
        return result.scalar_one_or_none()


class VKTestAssignmentCRUD(BaseCRUD[VKTestAssignment]):
    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID
    ) -> Sequence[VKTestAssignment]:
        result = await db.execute(
            select(VKTestAssignment).where(VKTestAssignment.vk_id == vk_id)
        )
        return result.scalars().all()

    async def get_by_vk_and_test(
        self, db: AsyncSession, vk_id: UUID, test_bank_id: UUID
    ) -> VKTestAssignment | None:
        result = await db.execute(
            select(VKTestAssignment).where(
                and_(
                    VKTestAssignment.vk_id == vk_id,
                    VKTestAssignment.test_bank_id == test_bank_id,
                )
            )
        )
        return result.scalar_one_or_none()


test_bank_crud = TestBankCRUD(TestBank)
test_question_crud = TestQuestionCRUD(TestQuestion)
test_choice_crud = TestChoiceCRUD(TestChoice)
vk_test_assignment_crud = VKTestAssignmentCRUD(VKTestAssignment)
