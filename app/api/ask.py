import json
import logging
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.deps import LLM
from app.models.ask import AskRequest, AskResponse, Usage
from app.models.llm import LLMAnswer
from app.prompts.ask import (
    PROMPT_VERSION,
    STREAM_PROMPT_VERSION,
    STREAM_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_user_message,
)
from app.services.llm import StreamDone
from app.services.rules import cap_confidence

logger = logging.getLogger(__name__)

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


def sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("/stream")
async def ask_stream(request: AskRequest, llm: LLM) -> StreamingResponse:
    async def events() -> AsyncIterator[str]:
        try:
            async for item in llm.stream(
                system=STREAM_SYSTEM_PROMPT,
                user=build_user_message(request.question, request.aircraft_type),
            ):
                if isinstance(item, StreamDone):
                    yield sse(
                        "done",
                        {
                            "usage": {
                                "model": item.model,
                                "prompt_version": STREAM_PROMPT_VERSION,
                                "input_tokens": item.input_tokens,
                                "output_tokens": item.output_tokens,
                            }
                        },
                    )
                else:
                    yield sse("delta", {"text": item})
        except Exception:
            logger.exception("streaming answer failed")
            yield sse(
                "error",
                {"message": "The answer could not be completed. Please try again."},
            )

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
