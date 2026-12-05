import asyncio

from tenacity import retry, stop_after_attempt, wait_exponential

from app.data_access.kokoro.client import KokoroClient
from app.settings import settings

_MAX_ATTEMPTS_AUDIO_GENERATE = 3
_AUDIO_MAX_CONCURRENCY = 10


class AudioService:
    def __init__(
        self,
        kokoro_client: KokoroClient,
    ) -> None:
        self._kokoro_client = kokoro_client
        self._request_semaphore = asyncio.Semaphore(_AUDIO_MAX_CONCURRENCY)

    @retry(
        stop=stop_after_attempt(_MAX_ATTEMPTS_AUDIO_GENERATE),
        wait=wait_exponential(multiplier=1),
        reraise=True,
    )
    async def generate(self, text: str) -> bytes:
        async with self._request_semaphore:
            async with asyncio.timeout(settings.audio_timeout_seconds):
                return await self._kokoro_client.generate_audio(text)
