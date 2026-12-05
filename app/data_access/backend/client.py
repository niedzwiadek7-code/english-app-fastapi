from urllib.parse import quote

import httpx

from app.data_access.backend.schemas import (
    VocabularyEntryCreatePayload,
    VocabularyExamplePayload,
    VocabularyInflectionPayload,
    VocabularyMeaningPayload,
)
from app.features.vocabulary.schemas import (
    VocabularyDefinition,
    VocabularyEntryRecord,
)
from app.settings import settings


class BackendClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=settings.backend_url,
            timeout=30,
            headers={'x-internal-api-key': settings.internal_api_key},
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def get_vocabulary_entry(self, lemma: str) -> VocabularyEntryRecord | None:
        response = await self._client.get(f'/internal/language/entries/{quote(lemma, safe="")}')
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return VocabularyEntryRecord.model_validate(response.json())

    async def upsert_vocabulary_entry(
        self,
        definition: VocabularyDefinition,
        source: str,
    ) -> VocabularyEntryRecord:
        payload = VocabularyEntryCreatePayload(
            lemma=definition.lemma,
            source=source,
            meanings=[
                VocabularyMeaningPayload(
                    definition=meaning.definition,
                    part_of_speech=meaning.part_of_speech,
                    domain=meaning.domain,
                    source=source,
                    examples=[
                        VocabularyExamplePayload(
                            sentence=example.sentence,
                            source=source,
                        )
                        for example in meaning.examples
                    ],
                )
                for meaning in definition.meanings
            ],
            inflections=[
                VocabularyInflectionPayload(
                    form=inflection.form,
                    tags=inflection.tags,
                )
                for inflection in definition.inflections
            ],
        )

        response = await self._client.post('/internal/language/entries', json=payload.model_dump(by_alias=True))
        response.raise_for_status()
        return VocabularyEntryRecord.model_validate(response.json())

    async def upload_audio(
        self,
        resource_type: str,
        resource_id: int,
        contents: bytes,
    ) -> str:
        response = await self._client.post(
            f'/internal/language/audio/{resource_type}/{resource_id}',
            files={
                'file': (
                    f'{resource_type}-{resource_id}.wav',
                    contents,
                    'audio/wav',
                )
            },
        )
        response.raise_for_status()
        audio_url = response.json().get('audioUrl')
        if not isinstance(audio_url, str) or not audio_url:
            raise ValueError('Backend did not return the stored audio URL')
        return audio_url
