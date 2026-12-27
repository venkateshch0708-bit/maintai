from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.api.ask import router as ask_router
from app.api.demo import router as demo_router
from app.api.health import router as health_router
from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    # startup: runs once, before the first request
    app.state.http_client = httpx.AsyncClient(timeout=settings.http_timeout_seconds)
    yield
    # shutdown: runs once, when the server stops
    await app.state.http_client.aclose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(ask_router)
    app.include_router(demo_router)
    return app


app = create_app()