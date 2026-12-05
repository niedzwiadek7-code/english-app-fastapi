from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from openai import AsyncOpenAI
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIResponsesModel
from pydantic_ai.providers.openai import OpenAIProvider as PydanticOpenAIProvider

from app.settings import settings
from app.shared.services.llm.providers.interface import LLMProvider

DEFAULT_MODEL_ID = 'gpt-4.1-2025-04-14'

OPENAI_MODELS: dict[str, str] = {
    'gpt-4.1-2025-04-14': 'gpt-4.1-2025-04-14',
}


class OpenAIProvider(LLMProvider):
    @property
    def source(self) -> str:
        return 'openai'

    def __init__(self, model_id: str = DEFAULT_MODEL_ID) -> None:
        if model_id not in OPENAI_MODELS:
            raise ValueError(f'Unsupported OpenAI model: {model_id}')
        self._model_id = OPENAI_MODELS[model_id]

    @asynccontextmanager
    async def model_session(self, session_id: str) -> AsyncIterator[Model]:
        if not settings.openai_api_key:
            raise ValueError('OPENAI_API_KEY must be configured')

        client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            timeout=settings.llm_timeout_seconds,
        )
        try:
            provider = PydanticOpenAIProvider(openai_client=client)
            yield OpenAIResponsesModel(self._model_id, provider=provider)
        finally:
            await client.close()
