import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.deps import get_llm
from app.main import create_app
from app.models.ask import AnswerStatus, Confidence
from app.models.llm import LLMAnswer
from app.services.llm import ParsedResult, StreamDone


class FakeLLM:
    def __init__(self) -> None:
        self.next_output = LLMAnswer(
            status=AnswerStatus.ANSWERED,
            answer="Fake answer.",
            confidence=Confidence.MEDIUM,
            manual_reference=None,
        )
        self.stream_chunks = ["The APU ", "supplies power."]
        self.stream_error: Exception | None = None
        self.last_system: str | None = None
        self.last_user: str | None = None

    async def parse(self, system, user, output_type):
        self.last_system = system
        self.last_user = user
        return ParsedResult(
            output=self.next_output,
            model="fake-model",
            input_tokens=10,
            output_tokens=5,
        )

    async def stream(self, system, user):
        self.last_system = system
        self.last_user = user
        for chunk in self.stream_chunks:
            yield chunk
        if self.stream_error is not None:
            raise self.stream_error
        yield StreamDone(model="fake-model", input_tokens=10, output_tokens=5)


@pytest.fixture
def fake_llm() -> FakeLLM:
    return FakeLLM()


@pytest.fixture
def client(monkeypatch, fake_llm) -> Iterator[TestClient]:
    monkeypatch.setenv("ENVIRONMENT", "test")
    get_settings.cache_clear()
    app = create_app()
    app.dependency_overrides[get_llm] = lambda: fake_llm
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()
