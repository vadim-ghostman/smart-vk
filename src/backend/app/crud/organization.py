from typing import Sequence
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.organization import Organization, VK


class OrganizationCRUD(BaseCRUD[Organization]):
    async def get_by_code(self, db: AsyncSession, code: str) -> Organization | None:
        result = await db.execute(
            select(Organization).where(Organization.code == code)
        )
        return result.scalar_one_or_none()


class VKCRUD(BaseCRUD[VK]):
    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID, skip: int = 0, limit: int = 100
    ) -> Sequence[VK]:
        result = await db.execute(
            select(VK)
            .where(VK.organization_id == organization_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_with_relations(self, db: AsyncSession, vk_id: UUID) -> VK | None:
        result = await db.execute(
            select(VK)
            .where(VK.id == vk_id)
            .options(
                selectinload(VK.candidates),
                selectinload(VK.assignments),
                selectinload(VK.eval_criteria),
            )
        )
        return result.scalar_one_or_none()


organization_crud = OrganizationCRUD(Organization)
vk_crud = VKCRUD(VK)
