import asyncio

import pytest
from pydantic import BaseModel
from pydantic_ai import Agent

from app.settings import settings
from app.shared.services.llm.base import LLMService
from app.shared.services.llm.providers.openai.base import OpenAIProvider

pytestmark = pytest.mark.integration


OPENAI_PROMPT = """\
Reply with a short confirmation that the connection works.\
"""


class StructuredResponse(BaseModel):
    message: str


@pytest.mark.skipif(
    not settings.openai_api_key,
    reason='Set OPENAI_API_KEY to run the OpenAI integration test',
)
class TestOpenAIIntegration:
    def test_openai_answers_prompt(self) -> None:
        async def run_request() -> str:
            provider = OpenAIProvider(model_id=settings.openai_model_id)
            async with provider.model_session('openai-integration-test') as model:
                result = await Agent(model).run(OPENAI_PROMPT)
            return str(result.output)

        response = asyncio.run(run_request())

        assert response.strip()

    def test_openai_returns_structured_response(self) -> None:
        async def run_request() -> StructuredResponse:
            provider = OpenAIProvider(model_id=settings.openai_model_id)
            llm_service = LLMService(provider)
            return await llm_service.request_structured(OPENAI_PROMPT, StructuredResponse)

        response = asyncio.run(run_request())

        assert isinstance(response, StructuredResponse)
