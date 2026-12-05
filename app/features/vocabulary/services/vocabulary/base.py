import json
from collections.abc import Awaitable, Callable

from tenacity import retry, stop_after_attempt, wait_exponential

from app.data_access.backend.client import BackendClient
from app.features.audio.services.audio.base import AudioService
from app.features.vocabulary.prompts import MEANING_SELECTION_PROMPT
from app.features.vocabulary.schemas import (
    MeaningSelection,
    VocabularyEntryRecord,
    VocabularyMeaningRecord,
)
from app.features.vocabulary.services.translation.base import TranslationService
from app.shared.services.llm.base import LLMService

_MAX_ATTEMPTS_SELECT_MEANING = 3


class VocabularyService:
    def __init__(
        self,
        llm_service: LLMService,
        translation_service: TranslationService,
        audio_service: AudioService,
        backend_client: BackendClient,
    ) -> None:
        self._llm_service = llm_service
        self._translation_service = translation_service
        self._audio_service = audio_service
        self._backend_client = backend_client

    async def get_or_create(
        self,
        word: str,
        get_vocabulary_entry: Callable[[str], Awaitable[VocabularyEntryRecord | None]],
        context: str | None = None,
    ) -> VocabularyEntryRecord:
        entry = await get_vocabulary_entry(word)

        if entry is None:
            translation_result = await self._translation_service.generate_definition(
                word,
                context,
            )
            entry = await self._backend_client.upsert_vocabulary_entry(
                translation_result.definition,
                source=translation_result.source,
            )

        if not entry.audio_url:
            audio_contents = await self._audio_service.generate(entry.lemma)
            audio_url = await self._backend_client.upload_audio(
                'entry',
                entry.id,
                audio_contents,
            )
            entry = entry.model_copy(update={'audio_url': audio_url})

        return entry

    @retry(
        stop=stop_after_attempt(_MAX_ATTEMPTS_SELECT_MEANING),
        wait=wait_exponential(multiplier=1),
        reraise=True,
    )
    async def select_meaning(
        self,
        word: str,
        context: str,
        meanings: list[VocabularyMeaningRecord],
    ) -> VocabularyMeaningRecord:
        if not meanings:
            raise ValueError(f"Vocabulary entry '{word}' has no meanings")

        prompt_meanings = [meaning.model_dump(by_alias=True) for meaning in meanings]
        selection = await self._llm_service.request_structured(
            MEANING_SELECTION_PROMPT.format(
                word_json=json.dumps(word),
                context_text_json=json.dumps(context),
                meanings_json=json.dumps(prompt_meanings),
            ),
            MeaningSelection,
        )

        if selection.meaning_index >= len(meanings):
            raise ValueError(f'LLM selected missing meaning index {selection.meaning_index}')

        return meanings[selection.meaning_index]
