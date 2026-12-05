import json

from app.features.vocabulary.prompts import DEFINITION_PROMPT
from app.features.vocabulary.schemas import (
    VocabularyDefinition,
    VocabularyDefinitionCandidate,
)
from app.features.vocabulary.services.translation.providers.interface import (
    TranslationProvider,
)
from app.shared.services.llm.base import LLMService


class LLMTranslationProvider(TranslationProvider):
    def __init__(self, llm_service: LLMService) -> None:
        self._llm_service = llm_service

    @property
    def source(self) -> str:
        return self._llm_service.source

    async def generate_definition(
        self,
        word: str,
        context: str | None = None,
    ) -> VocabularyDefinition | None:
        candidate = await self._llm_service.request_structured(
            DEFINITION_PROMPT.format(
                word_json=json.dumps(word),
                context_text_json=json.dumps(context or ''),
            ),
            VocabularyDefinitionCandidate,
        )

        if not candidate.meanings:
            return None

        return VocabularyDefinition.model_validate(candidate.model_dump())
