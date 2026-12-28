from pydantic import BaseModel, Field

from app.models.ask import AnswerStatus, Confidence


class LLMAnswer(BaseModel):
    status: AnswerStatus = Field(
        description=(
            "answered: you could answer from general knowledge. "
            "needs_manual: the question needs approved data such as torques, limits or part numbers. "
            "out_of_scope: not an aircraft maintenance question."
        )
    )
    answer: str = Field(
        description="The reply to the technician, at most 3 short sentences."
    )
    confidence: Confidence = Field(
        description="How sure you are that the answer is correct."
    )
    manual_reference: str | None = Field(
        description="Which manual to check (AMM, CMM or IPC) when status is needs_manual, otherwise null."
    )
