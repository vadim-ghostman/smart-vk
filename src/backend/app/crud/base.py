from typing import Any, Sequence, Type, TypeVar, Generic

from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

ModelType = TypeVar("ModelType", bound=DeclarativeBase)


class BaseCRUD(Generic[ModelType]):
	def __init__(self, model: Type[ModelType]):
		self.model = model

	async def get(self, db: AsyncSession, obj_id: Any) -> ModelType | None:
		result = await db.execute(select(self.model).where(self.model.id == obj_id))
		return result.scalar_one_or_none()

	async def get_all(self, db: AsyncSession, skip: int = 0, limit: int = 100) -> Sequence[ModelType]:
		result = await db.execute(select(self.model).offset(skip).limit(limit))
		return result.scalars().all()

	async def get_by_field(self, db: AsyncSession, field_name: str, value: Any) -> Sequence[ModelType]:
		field = getattr(self.model, field_name)
		result = await db.execute(select(self.model).where(field == value))
		return result.scalars().all()

	async def create(self, db: AsyncSession, data: dict[str, Any]) -> ModelType:
		obj = self.model(**data)
		db.add(obj)
		await db.commit()
		await db.refresh(obj)
		return obj

	async def update(self, db: AsyncSession, obj_id: Any, data: dict[str, Any]) -> ModelType | None:
		stmt = (
			update(self.model)
			.where(self.model.id == obj_id)
			.values(**data)
			.returning(self.model)
		)
		result = await db.execute(stmt)
		await db.commit()
		return result.scalar_one_or_none()

	async def remove(self, db: AsyncSession, obj_id: Any) -> ModelType | None:
		stmt = delete(self.model).where(self.model.id == obj_id).returning(self.model)
		result = await db.execute(stmt)
		await db.commit()
		return result.scalar_one_or_none()
