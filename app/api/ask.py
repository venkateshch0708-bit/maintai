from fastapi import APIRouter

from app.deps import LLM
from app.models.ask import AskRequest, AskResponse, Usage
from app.models.llm import LLMAnswer
from app.prompts.ask import PROMPT_VERSION, SYSTEM_PROMPT, build_user_message
from app.services.rules import cap_confidence

router = APIRouter(prefix="/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
async def ask(request: AskRequest, llm: LLM) -> AskResponse:
    result = await llm.parse(
        system=SYSTEM_PROMPT,
        user=build_user_message(request.question, request.aircraft_type),
        output_type=LLMAnswer,
    )
    out = result.output
    citations: list = []  # filled by RAG in Phase 4
    return AskResponse(
        status=out.status,
        answer=out.answer,
        confidence=cap_confidence(out.confidence, has_citations=bool(citations)),
        manual_reference=out.manual_reference,
        citations=citations,
        usage=Usage(
            model=result.model,
            prompt_version=PROMPT_VERSION,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        ),
    )
