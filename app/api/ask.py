from fastapi import APIRouter

from app.models.ask import AskRequest, AskResponse, Confidence

router = APIRouter(prefix="/ask", tags=["ask"])


@router.post("", response_model=AskResponse)
async def ask(request: AskRequest) -> AskResponse:
    # Lesson 6 replaces this stub with a real LLM call.
    return AskResponse(
        answer=f"(stub) You asked: {request.question}",
        confidence=Confidence.LOW,
    )
