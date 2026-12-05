import asyncio

import pytest

from app.data_access.wiktapi.client import WiktApiClient
from app.features.vocabulary.schemas import VocabularyDefinition
from app.features.vocabulary.services.translation.providers.wiktapi.base import (
    WiktApiTranslationProvider,
)

_WORDS = ('take off', 'run', 'hello')

pytestmark = pytest.mark.integration


class TestWiktApiIntegration:
    def test_known_english_words_return_definitions(self) -> None:
        async def get_definitions() -> list[VocabularyDefinition | None]:
            client = WiktApiClient()
            try:
                provider = WiktApiTranslationProvider(client)
                return [await provider.generate_definition(word) for word in _WORDS]
            finally:
                await client.close()

        definitions = asyncio.run(get_definitions())

        for word, definition in zip(_WORDS, definitions, strict=True):
            assert definition is not None, f'No definition returned for {word}'
            assert definition.meanings, f'No meanings returned for {word}'
            assert all(meaning.definition.strip() for meaning in definition.meanings), (
                f'A meaning has an empty definition for {word}'
            )
