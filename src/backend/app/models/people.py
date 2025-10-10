from sqlalchemy import Text, ForeignKey, UniqueConstraint, Index, text
import uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.base import BaseModel


class Person(BaseModel, Base):
	"""person table"""

	__tablename__ = "person"

	first_name: Mapped[str] = mapped_column(Text, nullable=False)
	last_name: Mapped[str] = mapped_column(Text, nullable=False)
	email: Mapped[str | None] = mapped_column(Text, index=True)
	phone: Mapped[str | None] = mapped_column(Text)

	# Relationships
	candidates: Mapped[list["Candidate"]] = relationship("Candidate", back_populates="person")
	documents: Mapped[list["PersonDocument"]] = relationship("PersonDocument", back_populates="person")

	__table_args__ = (
		# CREATE UNIQUE INDEX person_email_unique ON person (email) WHERE email IS NOT NULL;
		Index("person_email_unique", "email", unique=True, postgresql_where=text("email IS NOT NULL")),
	)


class Candidate(BaseModel, Base):
	"""candidate table"""

	__tablename__ = "candidate"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("person.id", ondelete="RESTRICT"), nullable=False)
	registration_code: Mapped[str | None] = mapped_column(Text, unique=True)

	__table_args__ = (
		UniqueConstraint("vk_id", "person_id", name="uq_candidate_vk_person"),
	)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="candidates")
	person: Mapped["Person"] = relationship("Person", back_populates="candidates")
	attempts: Mapped[list["CandidateTestAttempt"]] = relationship("CandidateTestAttempt", back_populates="candidate")
	generated_documents: Mapped[list["GeneratedDocument"]] = relationship("GeneratedDocument", back_populates="candidate")
	commission_scores: Mapped[list["CommissionScore"]] = relationship("CommissionScore", back_populates="candidate")
	session_transcripts: Mapped[list["CandidateSessionTranscript"]] = relationship("CandidateSessionTranscript", back_populates="candidate")


class CommissionMember(BaseModel, Base):
	"""commission_member table"""

	__tablename__ = "commission_member"

	vk_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("vk.id", ondelete="CASCADE"), nullable=False)
	user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)
	role_in_commission: Mapped[str | None] = mapped_column(Text)

	__table_args__ = (
		UniqueConstraint("vk_id", "user_id", name="uq_commission_member_vk_user"),
	)

	# Relationships
	vk: Mapped["VK"] = relationship("VK", back_populates="commission_members")
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="commission_memberships")


class VecnyGestor(BaseModel, Base):
	"""vecny_gestor table"""

	__tablename__ = "vecny_gestor"

	organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organization.id", ondelete="RESTRICT"), nullable=False)
	user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("user_account.id", ondelete="RESTRICT"), nullable=False)

	__table_args__ = (
		UniqueConstraint("organization_id", "user_id", name="uq_vecny_gestor_org_user"),
	)

	# Relationships
	organization: Mapped["Organization"] = relationship("Organization", back_populates="vecni_gestori")
	user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="vecny_gestor_links")
