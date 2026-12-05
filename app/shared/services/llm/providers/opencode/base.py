from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from openai import AsyncOpenAI
from pydantic import BaseModel
from pydantic_ai.models import Model
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from app.settings import settings
from app.shared.services.llm.providers.interface import LLMProvider

DEFAULT_MODEL_ID = 'big-pickle'


class OpenCodeModelConfig(BaseModel):
    model_config = {'frozen': True}
    model_id: str
    base_url: str


OPENCODE_MODELS: dict[str, OpenCodeModelConfig] = {
    'beam-free': OpenCodeModelConfig(
        model_id='beam-free',
        base_url='https://opencode.ai/inference/openai/v1',
    ),
    'iceman-contributor-free': OpenCodeModelConfig(
        model_id='iceman-contributor-free',
        base_url='https://opencode.ai/inference/openai/v1',
    ),
    'big-pickle': OpenCodeModelConfig(
        model_id='big-pickle',
        base_url='https://opencode.ai/inference/openai/v1',
    ),
}


class OpenCodeProvider(LLMProvider):
    @property
    def source(self) -> str:
        return 'opencode'

    def __init__(self, model_id: str = DEFAULT_MODEL_ID) -> None:
        if model_id not in OPENCODE_MODELS:
            raise ValueError(f'Unsupported OpenCode model: {model_id}')
        self._config = OPENCODE_MODELS[model_id]

    @asynccontextmanager
    async def model_session(self, session_id: str) -> AsyncIterator[Model]:
        if not settings.opencode_api_key:
            raise ValueError('OPENCODE_API_KEY must be configured')
        client = AsyncOpenAI(
            base_url=self._config.base_url,
            api_key=settings.opencode_api_key,
            timeout=settings.llm_timeout_seconds,
            default_headers={
                'user-agent': 'english-language-tool/0.1',
                'x-opencode-session': session_id,
            },
        )
        try:
            provider = OpenAIProvider(openai_client=client)
            yield OpenAIChatModel(self._config.model_id, provider=provider)
        finally:
            await client.close()
