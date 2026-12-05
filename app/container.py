from contextlib import AsyncExitStack

from app.data_access.backend.client import BackendClient
from app.data_access.kokoro.client import KokoroClient
from app.data_access.wiktapi.client import WiktApiClient
from app.features.audio.services.audio.base import AudioService
from app.features.segment.services.segment.base import SegmentService
from app.features.vocabulary.services.translation.base import TranslationService
from app.features.vocabulary.services.vocabulary.base import VocabularyService
from app.shared.services.llm.base import LLMService
from app.shared.services.llm.providers.interface import LLMProvider
from app.shared.services.llm.providers.openai.base import OpenAIProvider


class Container:
    """Owns clients, concurrency semaphores, and services for one app lifespan."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self.backend_client = BackendClient()
        self.kokoro_client = KokoroClient()
        self.wiktapi_client = WiktApiClient()
        self.llm_provider = llm_provider if llm_provider is not None else OpenAIProvider()

        self.llm_service = LLMService(self.llm_provider)
        self.translation_service = TranslationService(
            self.llm_service,
            self.wiktapi_client,
        )
        self.audio_service = AudioService(self.kokoro_client)
        self.vocabulary_service = VocabularyService(
            self.llm_service,
            self.translation_service,
            self.audio_service,
            self.backend_client,
        )
        self.segment_service = SegmentService(self.llm_service, self.vocabulary_service)
        self._resources = AsyncExitStack()
        self._resources.push_async_callback(self.backend_client.close)
        self._resources.push_async_callback(self.kokoro_client.close)
        self._resources.push_async_callback(self.wiktapi_client.close)

    async def aclose(self) -> None:
        await self._resources.aclose()
