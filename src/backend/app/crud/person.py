from typing import Sequence
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.people import Person, Candidate, CommissionMember, VecnyGestor


class PersonCRUD(BaseCRUD[Person]):
    async def get_by_email(self, db: AsyncSession, email: str) -> Person | None:
        result = await db.execute(select(Person).where(Person.email == email))
        return result.scalar_one_or_none()


class CandidateCRUD(BaseCRUD[Candidate]):
    async def get_by_vk(
        self, db: AsyncSession, vk_id: UUID, skip: int = 0, limit: int = 100
    ) -> Sequence[Candidate]:
        result = await db.execute(
            select(Candidate)
            .where(Candidate.vk_id == vk_id)
            .options(selectinload(Candidate.person))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_person(self, db: AsyncSession, candidate_id: UUID) -> Candidate | None:
        result = await db.execute(
            select(Candidate)
            .where(Candidate.id == candidate_id)
            .options(selectinload(Candidate.person))
        )
        return result.scalar_one_or_none()

    async def get_by_registration_code(
        self, db: AsyncSession, code: str
    ) -> Candidate | None:
        result = await db.execute(
            select(Candidate)
            .where(Candidate.registration_code == code)
            .options(selectinload(Candidate.person))
        )
        return result.scalar_one_or_none()


class CommissionMemberCRUD(BaseCRUD[CommissionMember]):
    async def get_by_vk(self, db: AsyncSession, vk_id: UUID) -> Sequence[CommissionMember]:
        result = await db.execute(
            select(CommissionMember).where(CommissionMember.vk_id == vk_id)
        )
        return result.scalars().all()


class VecnyGestorCRUD(BaseCRUD[VecnyGestor]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID
    ) -> Sequence[VecnyGestor]:
        result = await db.execute(
            select(VecnyGestor).where(VecnyGestor.organization_id == organization_id)
        )
        return result.scalars().all()


person_crud = PersonCRUD(Person)
candidate_crud = CandidateCRUD(Candidate)
commission_member_crud = CommissionMemberCRUD(CommissionMember)
vecny_gestor_crud = VecnyGestorCRUD(VecnyGestor)
