from fastapi import APIRouter

from app.deps import LLM
from app.models.ask import AskRequest, AskResponse, Confidence, Usage
from app.prompts.ask import PROMPT_VERSION, SYSTEM_PROMPT, build_user_message

router = APIRouter(prefix="/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
async def ask(request: AskRequest, llm: LLM) -> AskResponse:
    result = await llm.complete(
        system=SYSTEM_PROMPT,
        user=build_user_message(request.question, request.aircraft_type),
    )
    return AskResponse(
        answer=result.text,
        confidence=Confidence.LOW,
        usage=Usage(
            model=result.model,
            prompt_version=PROMPT_VERSION,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        ),
    )
