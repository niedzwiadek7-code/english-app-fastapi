from urllib.parse import quote

import httpx

from app.data_access.wiktapi.schemas import WiktApiWordResponse
from app.settings import settings


class WiktApiClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(
            base_url=settings.wiktapi_url,
            timeout=settings.wiktapi_timeout_seconds,
        )

    async def close(self) -> None:
        await self._client.aclose()

    async def get_english_word(self, word: str) -> WiktApiWordResponse | None:
        encoded_word = quote(word, safe='')
        response = await self._client.get(
            f'/v1/en/word/{encoded_word}',
            params={'lang': 'en'},
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return WiktApiWordResponse.model_validate(response.json())
