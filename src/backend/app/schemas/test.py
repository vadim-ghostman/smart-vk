from pydantic import BaseModel, ConfigDict, Field
from uuid import UUID
from datetime import datetime


class TestChoiceBase(BaseModel):
    choice_label: str
    choice_text: str
    is_correct: bool = False


class TestChoiceCreate(TestChoiceBase):
    pass


class TestChoiceResponse(TestChoiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_id: UUID


class TestChoicePublicResponse(BaseModel):
    """Public choice without is_correct field"""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    choice_label: str
    choice_text: str


class TestQuestionBase(BaseModel):
    question_order: int
    type: str = "single_choice"
    prompt: str
    points: float
    question_metadata: dict | None = Field(default=None, alias="metadata")


class TestQuestionCreate(TestQuestionBase):
    choices: list[TestChoiceCreate] = Field(default_factory=list)


class TestQuestionUpdate(BaseModel):
    question_order: int | None = None
    type: str | None = None
    prompt: str | None = None
    points: float | None = None
    question_metadata: dict | None = Field(default=None, alias="metadata")
    choices: list[TestChoiceCreate] | None = None


class TestQuestionResponse(TestQuestionBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    test_bank_id: UUID
    choices: list[TestChoiceResponse] = Field(default_factory=list)


class TestQuestionPublicResponse(BaseModel):
    """Public question without correct answers"""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    question_order: int
    type: str
    prompt: str
    points: float
    question_metadata: dict | None = Field(default=None, alias="metadata")
    choices: list[TestChoicePublicResponse] = Field(default_factory=list)


class TestBankBase(BaseModel):
    subject: str
    title: str
    version: int = 1
    status: str = "draft"


class TestBankCreate(TestBankBase):
    organization_id: UUID
    owner_user_id: UUID
    questions: list[TestQuestionCreate] = Field(default_factory=list)


class TestBankUpdate(BaseModel):
    subject: str | None = None
    title: str | None = None
    status: str | None = None


class TestBankResponse(TestBankBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    owner_user_id: UUID
    created_at: datetime
    updated_at: datetime


class TestBankWithQuestions(TestBankResponse):
    questions: list[TestQuestionResponse] = Field(default_factory=list)


class VKTestAssignmentBase(BaseModel):
    vk_id: UUID
    test_bank_id: UUID
    level: str | None = None
    timer_seconds: int
    passing_score: float | None = None
    active_from: datetime | None = None
    active_until: datetime | None = None


class VKTestAssignmentCreate(VKTestAssignmentBase):
    pass


class VKTestAssignmentUpdate(BaseModel):
    level: str | None = None
    timer_seconds: int | None = None
    passing_score: float | None = None
    active_from: datetime | None = None
    active_until: datetime | None = None


class VKTestAssignmentResponse(VKTestAssignmentBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
