from pydantic import BaseModel, Field


class GenerateAudioRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
