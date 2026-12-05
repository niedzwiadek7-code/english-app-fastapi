from contextlib import AbstractAsyncContextManager
from typing import Protocol

from pydantic_ai.models import Model


class LLMProvider(Protocol):
    @property
    def source(self) -> str: ...

    def model_session(self, session_id: str) -> AbstractAsyncContextManager[Model]: ...
