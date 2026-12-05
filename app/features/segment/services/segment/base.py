import json
import logging
import re
from collections.abc import Awaitable, Callable, Sequence

from tenacity import retry, stop_after_attempt, wait_exponential

from app.features.segment.prompts import SEGMENT_SPLIT_PROMPT
from app.features.segment.schemas import (
    SplitItem,
    SplitSegmentOutput,
    TranscriptSegment,
    VocabularyOccurrencePayload,
)
from app.features.vocabulary.schemas import (
    VocabularyEntryRecord,
    VocabularyMeaningRecord,
)
from app.features.vocabulary.services.vocabulary.base import VocabularyService
from app.shared.services.llm.base import LLMService

_MAX_ATTEMPTS_SEGMENT_SPLIT = 3
_MAX_ATTEMPTS_VOCABULARY_ITEM = 3

TOKEN_PATTERN = re.compile(r"[A-Za-z0-9]+(?:[''][A-Za-z0-9]+)*(?:-[A-Za-z0-9]+)*")
GetVocabularyEntry = Callable[[str], Awaitable[VocabularyEntryRecord | None]]
logger = logging.getLogger(__name__)


class SegmentService:
    def __init__(
        self,
        llm_service: LLMService,
        vocabulary_service: VocabularyService,
    ) -> None:
        self._llm_service = llm_service
        self._vocabulary_service = vocabulary_service

    async def process_segment(
        self,
        segment: TranscriptSegment,
        get_vocabulary_entry: GetVocabularyEntry,
    ) -> tuple[list[VocabularyOccurrencePayload], int, list[str]]:
        tokens = TOKEN_PATTERN.findall(segment.text)
        if not tokens:
            return [], 0, []

        items = await self._split_segment(segment.text, tokens)
        saved_occurrences: list[VocabularyOccurrencePayload] = []
        skipped_items = 0
        diagnostics: list[str] = []

        for item in items:
            try:
                entry, meaning = await self._process_item(
                    item,
                    segment.text,
                    get_vocabulary_entry,
                )
                saved_occurrences.append(
                    VocabularyOccurrencePayload(
                        entry_id=entry.id,
                        selected_meaning_id=meaning.id,
                        positions=item.positions,
                    )
                )
            except Exception:
                logger.exception('Failed to process a vocabulary item after retries')
                skipped_items += 1
                diagnostics.append(f"Item '{item.word}' was skipped because processing failed after retries.")

        return saved_occurrences, skipped_items, diagnostics

    @retry(
        stop=stop_after_attempt(_MAX_ATTEMPTS_SEGMENT_SPLIT),
        wait=wait_exponential(multiplier=1),
        reraise=True,
    )
    async def _split_segment(self, text: str, tokens: list[str]) -> list[SplitItem]:
        split = await self._llm_service.request_structured(
            SEGMENT_SPLIT_PROMPT.format(
                text_json=json.dumps(text),
                tokens_json=json.dumps(tokens),
            ),
            SplitSegmentOutput,
        )
        self._validate_split(split.items, len(tokens))
        return split.items

    @retry(
        stop=stop_after_attempt(_MAX_ATTEMPTS_VOCABULARY_ITEM),
        wait=wait_exponential(multiplier=1),
        reraise=True,
    )
    async def _process_item(
        self,
        item: SplitItem,
        context: str,
        get_vocabulary_entry: GetVocabularyEntry,
    ) -> tuple[VocabularyEntryRecord, VocabularyMeaningRecord]:
        entry = await self._vocabulary_service.get_or_create(
            item.word,
            get_vocabulary_entry,
            context,
        )
        meaning = await self._vocabulary_service.select_meaning(
            item.word,
            context,
            entry.meanings,
        )
        return entry, meaning

    @staticmethod
    def _validate_split(items: Sequence[SplitItem], token_count: int) -> None:
        if not items:
            raise ValueError('LLM returned an empty segment split')

        covered_tokens: list[int] = []
        previous_start = 0
        for item in items:
            starts = [position.from_ for position in item.positions]
            if starts != sorted(starts) or min(starts) < previous_start:
                raise ValueError('Segment items must be returned in reading order')
            previous_start = min(starts)

            for position in item.positions:
                if position.to < position.from_ or position.to > token_count:
                    raise ValueError('LLM returned a token position outside the segment')
                covered_tokens.extend(range(position.from_, position.to + 1))

        if len(covered_tokens) != len(set(covered_tokens)):
            raise ValueError('LLM returned overlapping token positions')
        if set(covered_tokens) != set(range(1, token_count + 1)):
            raise ValueError('LLM did not map every token to an item')
