from io import BytesIO

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.dependencies import AudioServiceDependency
from app.features.audio.schemas import GenerateAudioRequest
from app.middlewares.security import require_internal_api_key

router = APIRouter(
    prefix='/audio',
    tags=['Audio'],
    dependencies=[Depends(require_internal_api_key)],
)


@router.post('')
async def generate_audio(
    request: GenerateAudioRequest,
    audio_service: AudioServiceDependency,
) -> StreamingResponse:
    contents = await audio_service.generate(request.text)
    return StreamingResponse(
        BytesIO(contents),
        media_type='audio/wav',
        headers={'Content-Disposition': 'inline; filename="generated-audio.wav"'},
    )
