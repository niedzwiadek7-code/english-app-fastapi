from typing import Protocol

from app.features.vocabulary.schemas import VocabularyDefinition


class TranslationProvider(Protocol):
    @property
    def source(self) -> str: ...

    async def generate_definition(
        self,
        word: str,
        context: str | None = None,
    ) -> VocabularyDefinition | None: ...
