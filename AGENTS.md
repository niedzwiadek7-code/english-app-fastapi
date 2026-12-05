# LanguageTool project guidelines

## Project Structure

- `app/main.py` - FastAPI application, lifespan, and shared `/internal` router. Keep `/health` outside that router.
- `app/settings.py` - environment-backed application settings.
- `app/container.py` - creates shared clients, the LLM provider, and services for one application lifespan.
- `app/dependencies.py` - exposes container-owned services and clients to FastAPI controllers.
- `app/middlewares/` - cross-cutting HTTP concerns such as internal API key validation.
- `app/data_access/<integration>/` - external clients and integration-specific schemas, such as Backend and Kokoro.
- `app/features/<feature>/` - feature code. Keep controllers, schemas, prompts, and services with the feature that owns them.
- `app/features/vocabulary/services/translation/` - owns the ordered translation provider chain and definition generation; keep provider-specific implementations under `providers/`.
- `app/shared/` - shared services, consts, etc. in application

## API and Features

- Keep controllers thin: accept validated Pydantic request models, call services, and return typed responses. Put business logic in services.
- Give each feature router a local prefix and include it in the shared `/internal` router in `app/main.py`.
- Keep prompt templates and feature-specific validation close to the service that uses them.
- Use FastAPI dependencies from `app/dependencies.py`; do not construct clients or services per request.

## Code Style

- Use type annotations and focused functions/classes with one responsibility. Prefer `async`/`await` for I/O.
- Use Pydantic models for request, response, and external API data; validate external responses before using them.
- Keep provider-specific LLM behavior in `app/shared/services/llm/providers/` and call it through `LLMService`.
- Write identifiers, comments, and user-visible API text in English.

## Security

- Protect internal feature routers with `require_internal_api_key`; keep `/health` outside the protected `/internal` router.
- Read API keys and other secrets only through `app/settings.py`. Never log, return, or commit secrets.
- Validate all incoming and external data with Pydantic schemas. Encode user-controlled values used in URL paths.

## Integrations, Lifecycle, and Concurrency

- Reuse async clients owned by the application container and close them during application shutdown.
- Configure outbound request timeouts. Keep integration-specific request/response handling in `app/data_access/`.
- Enforce concurrency limits with `asyncio.Semaphore` in the service that owns the limited operation; do not create a new semaphore per request.
- Read configuration through `app/settings.py`. Declare Python dependencies with concrete versions in `pyproject.toml` and keep `uv.lock` synchronized.
- Do not run commands unless explicitly asked. If a requirement is unclear or a materially better design may fit, ask before implementing.
