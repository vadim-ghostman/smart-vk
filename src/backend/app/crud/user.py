from typing import Sequence
from uuid import UUID
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.crud.base import BaseCRUD
from app.models.iam import UserAccount, Role, UserRole, MfaMethod, Session


class UserAccountCRUD(BaseCRUD[UserAccount]):
    async def get_by_email(self, db: AsyncSession, email: str) -> UserAccount | None:
        result = await db.execute(
            select(UserAccount)
            .where(UserAccount.email == email)
            .options(selectinload(UserAccount.roles).selectinload(UserRole.role))
        )
        return result.scalar_one_or_none()

    async def get_with_roles(self, db: AsyncSession, user_id: UUID) -> UserAccount | None:
        result = await db.execute(
            select(UserAccount)
            .where(UserAccount.id == user_id)
            .options(selectinload(UserAccount.roles).selectinload(UserRole.role))
        )
        return result.scalar_one_or_none()

    async def get_by_organization(
        self, db: AsyncSession, organization_id: UUID, skip: int = 0, limit: int = 100
    ) -> Sequence[UserAccount]:
        result = await db.execute(
            select(UserAccount)
            .where(UserAccount.organization_id == organization_id)
            .options(selectinload(UserAccount.roles).selectinload(UserRole.role))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_all_with_roles(
        self, db: AsyncSession, skip: int = 0, limit: int = 100
    ) -> Sequence[UserAccount]:
        """Get all users with their roles eagerly loaded"""
        result = await db.execute(
            select(UserAccount)
            .options(selectinload(UserAccount.roles).selectinload(UserRole.role))
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def assign_role(self, db: AsyncSession, user_id: UUID, role_id: UUID) -> UserRole:
        user_role = UserRole(user_id=user_id, role_id=role_id)
        db.add(user_role)
        await db.commit()
        await db.refresh(user_role)
        return user_role

    async def remove_role(self, db: AsyncSession, user_id: UUID, role_id: UUID) -> bool:
        result = await db.execute(
            select(UserRole).where(
                and_(UserRole.user_id == user_id, UserRole.role_id == role_id)
            )
        )
        user_role = result.scalar_one_or_none()
        if user_role:
            await db.delete(user_role)
            await db.commit()
            return True
        return False


class RoleCRUD(BaseCRUD[Role]):
    async def get_by_name(self, db: AsyncSession, name: str) -> Role | None:
        result = await db.execute(select(Role).where(Role.name == name))
        return result.scalar_one_or_none()

    async def get_by_names(self, db: AsyncSession, names: list[str]) -> Sequence[Role]:
        result = await db.execute(select(Role).where(Role.name.in_(names)))
        return result.scalars().all()


class MfaMethodCRUD(BaseCRUD[MfaMethod]):
    async def get_by_user(self, db: AsyncSession, user_id: UUID) -> Sequence[MfaMethod]:
        result = await db.execute(
            select(MfaMethod).where(MfaMethod.user_id == user_id)
        )
        return result.scalars().all()


class SessionCRUD(BaseCRUD[Session]):
    async def get_by_user(
        self, db: AsyncSession, user_id: UUID, active_only: bool = True
    ) -> Sequence[Session]:
        query = select(Session).where(Session.user_id == user_id)
        if active_only:
            query = query.where(Session.is_active == True)
        result = await db.execute(query)
        return result.scalars().all()

    async def deactivate(self, db: AsyncSession, session_id: UUID) -> Session | None:
        return await self.update(db, session_id, {"is_active": False})


user_account_crud = UserAccountCRUD(UserAccount)
role_crud = RoleCRUD(Role)
mfa_method_crud = MfaMethodCRUD(MfaMethod)
session_crud = SessionCRUD(Session)
