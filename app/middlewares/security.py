import hmac
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from app.settings import settings

internal_api_key_header = APIKeyHeader(
    name='x-internal-api-key',
    scheme_name='internal',
    auto_error=False,
)


async def require_internal_api_key(
    api_key: Annotated[str | None, Depends(internal_api_key_header)] = None,
) -> None:
    if (
        not settings.internal_api_key
        or not api_key
        or not hmac.compare_digest(
            api_key,
            settings.internal_api_key,
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Unauthorized',
        )
