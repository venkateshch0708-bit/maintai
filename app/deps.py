from typing import Annotated

import httpx
from fastapi import Depends, Request

from app.config import Settings, get_settings
from app.services.llm import LLMClient


def get_llm(request: Request) -> LLMClient:
    return request.app.state.llm


LLM = Annotated[LLMClient, Depends(get_llm)]


def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


HttpClient = Annotated[httpx.AsyncClient, Depends(get_http_client)]
SettingsDep = Annotated[Settings, Depends(get_settings)]
