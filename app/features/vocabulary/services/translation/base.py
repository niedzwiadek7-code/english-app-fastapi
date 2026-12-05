import logging
from dataclasses import dataclass

from tenacity import retry, stop_after_attempt, wait_exponential

from app.data_access.wiktapi.client import WiktApiClient
from app.features.vocabulary.schemas import VocabularyDefinition
from app.features.vocabulary.services.translation.providers.interface import (
    TranslationProvider,
)
from app.features.vocabulary.services.translation.providers.llm.base import (
    LLMTranslationProvider,
)
from app.features.vocabulary.services.translation.providers.wiktapi.base import (
    WiktApiTranslationProvider,
)
from app.shared.services.llm.base import LLMService

_MAX_ATTEMPTS_PER_PROVIDER = 3
logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class TranslationResult:
    definition: VocabularyDefinition
    source: str


class TranslationService:
    def __init__(
        self,
        llm_service: LLMService,
        wiktapi_client: WiktApiClient,
    ) -> None:
        self._providers: list[TranslationProvider] = [
            WiktApiTranslationProvider(wiktapi_client),
            LLMTranslationProvider(llm_service),
        ]

    async def generate_definition(
        self,
        word: str,
        context: str | None = None,
    ) -> TranslationResult:
        errors: list[Exception] = []

        for provider in self._providers:
            try:
                definition = await self._generate_with_provider(provider, word, context)
            except Exception as error:
                errors.append(error)
                logger.warning(
                    "Translation provider '%s' failed",
                    provider.source,
                    exc_info=(type(error), error, error.__traceback__),
                )
                continue

            if definition is not None:
                return TranslationResult(definition=definition, source=provider.source)

        if errors:
            raise RuntimeError('All translation providers failed to generate a definition') from errors[-1]

        raise LookupError('No translation provider found a suitable definition')

    @retry(
        stop=stop_after_attempt(_MAX_ATTEMPTS_PER_PROVIDER),
        wait=wait_exponential(multiplier=1),
        reraise=True,
    )
    async def _generate_with_provider(
        self,
        provider: TranslationProvider,
        word: str,
        context: str | None,
    ) -> VocabularyDefinition | None:
        return await provider.generate_definition(word, context)
