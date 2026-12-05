import httpx

from app.data_access.kokoro.schemas import (
    KokoroModel,
    KokoroPayload,
    KokoroResponseFormat,
    KokoroVoice,
)
from app.settings import settings


class KokoroClient:
    def __init__(self) -> None:
        self._client = httpx.AsyncClient(timeout=settings.audio_timeout_seconds)

    async def close(self) -> None:
        await self._client.aclose()

    async def generate_audio(
        self,
        text: str,
        voice: KokoroVoice = KokoroVoice.af_heart,
    ) -> bytes:
        response = await self._client.post(
            f'{settings.kokoro_url}/v1/audio/speech',
            json=KokoroPayload(
                model=KokoroModel.kokoro,
                input=text,
                voice=voice,
                response_format=KokoroResponseFormat.wav,
            ).model_dump(),
        )
        response.raise_for_status()

        if not response.content:
            raise ValueError('Kokoro returned an empty audio file')

        return response.content
