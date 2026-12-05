from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager

from fastapi import APIRouter, FastAPI

from app.container import Container
from app.features.audio.controller import router as audio_router
from app.features.segment.controller import router as segment_router
from app.features.vocabulary.controller import router as vocabulary_router
from app.middlewares.error_handling import register_exception_handlers
from app.shared.services.llm.providers.interface import LLMProvider


def create_app(llm_provider: LLMProvider | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        async with AsyncExitStack() as resource_stack:
            container = Container(llm_provider)
            application.state.container = container
            resource_stack.push_async_callback(container.aclose)

            try:
                yield
            finally:
                application.state.container = None

    application = FastAPI(
        title='Language Tool',
        summary='Internal language processing tool',
        version='1.0.0',
        lifespan=lifespan,
    )
    register_exception_handlers(application)

    internal_router = APIRouter(prefix='/internal')
    internal_router.include_router(segment_router)
    internal_router.include_router(vocabulary_router)
    internal_router.include_router(audio_router)
    application.include_router(internal_router)

    @application.get('/health')
    async def health() -> dict[str, str]:
        """Check application health."""
        return {'status': 'ok'}

    return application


app = create_app()
