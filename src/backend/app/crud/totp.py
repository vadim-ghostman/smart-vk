"""
TOTP CRUD operations
"""
from typing import Sequence
from uuid import UUID
from sqlalchemy import select, and_, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
import json

from app.crud.base import BaseCRUD
from app.models.totp import TotpMethod
from app.models.iam import MfaMethod


class TotpMethodCRUD(BaseCRUD[TotpMethod]):
    async def get_by_user(self, db: AsyncSession, user_id: UUID) -> TotpMethod | None:
        """Get enabled TOTP method for a user"""
        result = await db.execute(
            select(TotpMethod)
            .join(MfaMethod)
            .where(
                and_(
                    MfaMethod.user_id == user_id,
                    MfaMethod.type == "totp",
                    MfaMethod.enabled == True
                )
            )
            .options(selectinload(TotpMethod.mfa_method))
        )
        return result.scalar_one_or_none()

    async def get_by_user_including_disabled(self, db: AsyncSession, user_id: UUID) -> TotpMethod | None:
        """Get TOTP method for a user (including disabled ones)"""
        result = await db.execute(
            select(TotpMethod)
            .join(MfaMethod)
            .where(
                and_(
                    MfaMethod.user_id == user_id,
                    MfaMethod.type == "totp"
                )
            )
            .options(selectinload(TotpMethod.mfa_method))
        )
        return result.scalar_one_or_none()

    async def create_for_user(
        self, 
        db: AsyncSession, 
        user_id: UUID, 
        secret: str, 
        backup_codes: list[str] | None = None
    ) -> TotpMethod:
        """Create TOTP method for a user"""
        # First create the MFA method
        mfa_method = MfaMethod(
            user_id=user_id,
            type="totp",
            enabled=False  # Will be enabled after verification
        )
        db.add(mfa_method)
        await db.flush()  # Get the ID
        
        # Create the TOTP method
        totp_method = TotpMethod(
            mfa_method_id=mfa_method.id,
            secret=secret,
            backup_codes=json.dumps(backup_codes) if backup_codes else None
        )
        db.add(totp_method)
        await db.commit()
        await db.refresh(totp_method)
        return totp_method

    async def enable_for_user(self, db: AsyncSession, user_id: UUID) -> bool:
        """Enable TOTP for a user"""
        totp_method = await self.get_by_user_including_disabled(db, user_id)
        if not totp_method:
            return False
        
        await db.execute(
            update(MfaMethod)
            .where(MfaMethod.id == totp_method.mfa_method_id)
            .values(enabled=True)
        )
        await db.commit()
        return True

    async def disable_for_user(self, db: AsyncSession, user_id: UUID) -> bool:
        """Disable TOTP for a user"""
        totp_method = await self.get_by_user(db, user_id)
        if not totp_method:
            return False
        
        # Delete the TOTP method and MFA method
        await db.delete(totp_method)
        await db.execute(
            delete(MfaMethod)
            .where(MfaMethod.id == totp_method.mfa_method_id)
        )
        await db.commit()
        return True

    async def update_secret(self, db: AsyncSession, user_id: UUID, secret: str) -> bool:
        """Update TOTP secret for a user"""
        totp_method = await self.get_by_user(db, user_id)
        if not totp_method:
            return False
        
        totp_method.secret = secret
        await db.commit()
        return True

    async def get_backup_codes(self, db: AsyncSession, user_id: UUID) -> list[str] | None:
        """Get backup codes for a user"""
        totp_method = await self.get_by_user(db, user_id)
        if not totp_method or not totp_method.backup_codes:
            return None
        
        return json.loads(totp_method.backup_codes)

    async def update_backup_codes(self, db: AsyncSession, user_id: UUID, backup_codes: list[str]) -> bool:
        """Update backup codes for a user"""
        totp_method = await self.get_by_user(db, user_id)
        if not totp_method:
            return False
        
        totp_method.backup_codes = json.dumps(backup_codes)
        await db.commit()
        return True


totp_method_crud = TotpMethodCRUD(TotpMethod)