from fastapi import APIRouter

from app.deps import LLM
from app.models.ask import AskRequest, AskResponse, Confidence, Usage

router = APIRouter(prefix="/ask", tags=["ask"])

SYSTEM_PROMPT = (
    "You are MaintAI, an assistant for aircraft maintenance technicians. "
    "Answer briefly and clearly. You do not have access to maintenance manuals yet, "
    "so never state specific torque values, limits or part numbers as facts. "
    "If a question needs those, say the technician must check the approved manual."
)


@router.post("", response_model=AskResponse)
async def ask(request: AskRequest, llm: LLM) -> AskResponse:
    result = await llm.complete(system=SYSTEM_PROMPT, user=request.question)
    return AskResponse(
        answer=result.text,
        confidence=Confidence.LOW,
        usage=Usage(
            model=result.model,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        ),
    )