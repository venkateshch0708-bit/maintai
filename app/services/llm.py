from dataclasses import dataclass

from openai import AsyncOpenAI
from pydantic import BaseModel


class LLMOutputError(Exception):
    """The model did not return valid structured output."""


@dataclass
class LLMResult:
    text: str
    model: str
    input_tokens: int
    output_tokens: int


@dataclass
class ParsedResult[T: BaseModel]:
    output: T
    model: str
    input_tokens: int
    output_tokens: int


class LLMClient:
    def __init__(self, client: AsyncOpenAI, model: str, max_output_tokens: int) -> None:
        self._client = client
        self._model = model
        self._max_output_tokens = max_output_tokens

    async def complete(self, system: str, user: str) -> LLMResult:
        response = await self._client.responses.create(
            model=self._model,
            instructions=system,
            input=user,
            max_output_tokens=self._max_output_tokens,
        )
        usage = response.usage
        return LLMResult(
            text=response.output_text,
            model=response.model,
            input_tokens=usage.input_tokens if usage else 0,
            output_tokens=usage.output_tokens if usage else 0,
        )

    async def parse[T: BaseModel](
        self, system: str, user: str, output_type: type[T]
    ) -> ParsedResult[T]:
        response = await self._client.responses.parse(
            model=self._model,
            instructions=system,
            input=user,
            max_output_tokens=self._max_output_tokens,
            text_format=output_type,
        )
        parsed = response.output_parsed
        if parsed is None:
            raise LLMOutputError(
                "model returned no structured output (refusal or cut-off)"
            )
        usage = response.usage
        return ParsedResult(
            output=parsed,
            model=response.model,
            input_tokens=usage.input_tokens if usage else 0,
            output_tokens=usage.output_tokens if usage else 0,
        )

    async def close(self) -> None:
        await self._client.close()
