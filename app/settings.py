import os

from pydantic import BaseModel


class Settings(BaseModel):
    model_config = {'frozen': True}

    # backend
    backend_url: str = os.getenv('BACKEND_URL', 'http://localhost:3000/api').rstrip('/')
    internal_api_key: str = os.getenv('LANGUAGE_TOOL_INTERNAL_API_KEY', '')

    # llm
    openai_api_key: str = os.getenv('OPENAI_API_KEY', '')
    openai_model_id: str = os.getenv('OPENAI_MODEL_ID', 'gpt-4.1-2025-04-14')
    opencode_api_key: str = os.getenv('OPENCODE_API_KEY', '')
    llm_timeout_seconds: float = float(os.getenv('LLM_TIMEOUT_SECONDS', '300'))

    # kokoro
    kokoro_url: str = os.getenv('KOKORO_URL', 'http://localhost:8880').rstrip('/')
    audio_timeout_seconds: float = float(os.getenv('AUDIO_TIMEOUT_SECONDS', '180'))

    # wiktapi
    wiktapi_url: str = os.getenv('WIKTAPI_URL', 'https://api.wiktapi.dev').rstrip('/')
    wiktapi_timeout_seconds: float = float(os.getenv('WIKTAPI_TIMEOUT_SECONDS', '10'))


settings = Settings()
