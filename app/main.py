from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.api.ask import router as ask_router
from app.api.health import router as health_router
from app.config import get_settings

from openai import AsyncOpenAI

from app.services.llm import LLMClient


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.http_client = httpx.AsyncClient(timeout=settings.http_timeout_seconds)
    app.state.llm = LLMClient(
        client=AsyncOpenAI(
            api_key=settings.openai_api_key.get_secret_value(),
            timeout=settings.llm_timeout_seconds,
            max_retries=2,
        ),
        model=settings.llm_model,
        max_output_tokens=settings.llm_max_output_tokens,
    )
    yield
    await app.state.http_client.aclose()
    await app.state.llm.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(ask_router)
    return app


app = create_app()
