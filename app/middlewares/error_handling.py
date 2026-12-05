import logging
from collections.abc import Mapping

import httpx
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)

_HTTP_ERROR_MESSAGES: Mapping[int, tuple[str, str]] = {
    400: ('bad_request', 'The request could not be processed.'),
    401: ('unauthorized', 'Authentication failed.'),
    403: ('forbidden', 'Access to this resource is denied.'),
    404: ('not_found', 'The requested resource was not found.'),
    405: ('method_not_allowed', 'The request method is not allowed.'),
    409: ('conflict', 'The request conflicts with the current resource state.'),
    429: ('too_many_requests', 'Too many requests.'),
}


def register_exception_handlers(application: FastAPI) -> None:
    application.add_exception_handler(RequestValidationError, handle_validation_error)
    application.add_exception_handler(StarletteHTTPException, handle_http_error)
    application.add_exception_handler(httpx.TimeoutException, handle_upstream_timeout)
    application.add_exception_handler(httpx.HTTPError, handle_upstream_error)
    application.add_exception_handler(Exception, handle_unexpected_error)


async def handle_validation_error(
    request: Request,
    error: RequestValidationError,
) -> JSONResponse:
    details = [
        {
            'location': list(validation_error['loc']),
            'code': validation_error['type'],
        }
        for validation_error in error.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            'error': {
                'code': 'validation_error',
                'message': 'Request validation failed.',
                'details': details,
            }
        },
    )


async def handle_http_error(
    request: Request,
    error: StarletteHTTPException,
) -> JSONResponse:
    code, message = _HTTP_ERROR_MESSAGES.get(
        error.status_code,
        ('http_error', 'The request could not be completed.'),
    )
    if error.status_code >= 500:
        _log_exception('HTTP request failed with a server error', error)

    return JSONResponse(
        status_code=error.status_code,
        content={'error': {'code': code, 'message': message}},
        headers=error.headers,
    )


async def handle_upstream_timeout(request: Request, error: httpx.TimeoutException) -> JSONResponse:
    _log_exception('An upstream request timed out', error)
    return JSONResponse(
        status_code=504,
        content={
            'error': {
                'code': 'upstream_timeout',
                'message': 'A required service did not respond in time.',
            }
        },
    )


async def handle_upstream_error(request: Request, error: httpx.HTTPError) -> JSONResponse:
    _log_exception('An upstream request failed', error)
    return JSONResponse(
        status_code=502,
        content={
            'error': {
                'code': 'upstream_error',
                'message': 'A required service could not complete the request.',
            }
        },
    )


async def handle_unexpected_error(request: Request, error: Exception) -> JSONResponse:
    _log_exception('Unhandled application error', error)
    return JSONResponse(
        status_code=500,
        content={
            'error': {
                'code': 'internal_error',
                'message': 'An unexpected error occurred.',
            }
        },
    )


def _log_exception(message: str, error: Exception) -> None:
    logger.error(
        message,
        exc_info=(type(error), error, error.__traceback__),
    )
