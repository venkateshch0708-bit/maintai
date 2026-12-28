from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.deps import get_llm
from app.main import create_app
from app.services.llm import LLMResult


class FakeLLM:
    async def complete(self, system: str, user: str) -> LLMResult:
        return LLMResult(
            text=f"fake answer to: {user}",
            model="fake-model",
            input_tokens=10,
            output_tokens=5,
        )


@pytest.fixture
def client(monkeypatch) -> Iterator[TestClient]:
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("ENVIRONMENT", "test")
    get_settings.cache_clear()
    app = create_app()
    app.dependency_overrides[get_llm] = lambda: FakeLLM()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()
