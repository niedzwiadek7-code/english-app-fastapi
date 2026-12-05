import asyncio
from typing import TypeVar
from uuid import uuid4

from pydantic import BaseModel
from pydantic_ai import Agent

from app.settings import settings
from app.shared.services.llm.providers.interface import LLMProvider

TOutput = TypeVar('TOutput', bound=BaseModel)

_LLM_MAX_CONCURRENCY = 3


class LLMService:
    def __init__(
        self,
        provider: LLMProvider,
    ) -> None:
        self._provider = provider
        self._request_semaphore = asyncio.Semaphore(_LLM_MAX_CONCURRENCY)

    @property
    def source(self) -> str:
        return self._provider.source

    async def request_structured(self, prompt: str, output_type: type[TOutput]) -> TOutput:

        async with self._request_semaphore:
            async with asyncio.timeout(settings.llm_timeout_seconds):
                async with self._provider.model_session(str(uuid4())) as model:
                    agent = Agent(
                        model,
                        output_type=output_type,
                        retries=0,
                    )

                    result = await agent.run(prompt)
        return result.output
