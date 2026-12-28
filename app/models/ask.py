from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

# A reusable type: any field declared as PartNumber gets these rules.
PartNumber = Annotated[
    str,
    Field(pattern=r"^[A-Z0-9-]{3,20}$", examples=["CFM56-7B"]),
]


class Confidence(StrEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AnswerStatus(StrEnum):
    ANSWERED = "answered"
    NEEDS_MANUAL = "needs_manual"
    OUT_OF_SCOPE = "out_of_scope"


class AskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    question: str = Field(
        min_length=5,
        max_length=1000,
        description="The technician's question in plain English",
    )
    aircraft_type: str | None = Field(default=None, max_length=50, examples=["A320"])
    part_number: PartNumber | None = None
    max_sources: int = Field(default=3, ge=1, le=10)

    @field_validator("question")
    @classmethod
    def question_has_words(cls, v: str) -> str:
        if not any(ch.isalpha() for ch in v):
            raise ValueError("question must contain words")
        return v


class Citation(BaseModel):
    document: str
    page: int = Field(ge=1)
    snippet: str = Field(max_length=500)


class Usage(BaseModel):
    model: str
    prompt_version: str
    input_tokens: int
    output_tokens: int


class AskResponse(BaseModel):
    request_id: UUID = Field(default_factory=uuid4)
    answer: str
    confidence: Confidence
    status: AnswerStatus = AnswerStatus.ANSWERED
    manual_reference: str | None = None
    citations: list[Citation] = Field(default_factory=list)
    answered_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    usage: Usage | None = None

    @model_validator(mode="after")
    def high_confidence_needs_citation(self) -> "AskResponse":
        if self.confidence is Confidence.HIGH and not self.citations:
            raise ValueError("a high-confidence answer must cite at least one source")
        return self
