from sqlalchemy.orm import DeclarativeBase, declared_attr, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
import uuid


class Base(DeclarativeBase):
	id: Mapped[uuid.UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

	@declared_attr.directive
	def __tablename__(cls) -> str:
		return cls.__name__.lower()
