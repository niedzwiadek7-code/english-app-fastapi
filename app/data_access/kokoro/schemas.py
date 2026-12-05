from enum import Enum

from pydantic import BaseModel


class KokoroModel(Enum):
    kokoro = 'kokoro'


class KokoroVoice(Enum):
    af_heart = 'af_heart'


class KokoroResponseFormat(Enum):
    wav = 'wav'
    mp3 = 'mp3'


class KokoroPayload(BaseModel):
    model: KokoroModel
    input: str
    voice: KokoroVoice
    response_format: KokoroResponseFormat
