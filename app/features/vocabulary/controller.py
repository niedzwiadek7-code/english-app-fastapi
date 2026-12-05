from fastapi import APIRouter, Depends

from app.dependencies import (
    BackendClientDependency,
    VocabularyServiceDependency,
)
from app.features.vocabulary.schemas import (
    VocabularyAnalysisRequest,
    VocabularyEntryRecord,
)
from app.middlewares.security import require_internal_api_key

router = APIRouter(
    prefix='/vocabulary',
    tags=['Vocabulary'],
    dependencies=[Depends(require_internal_api_key)],
)


@router.post('/entries', response_model=VocabularyEntryRecord)
async def analyze_word(
    request: VocabularyAnalysisRequest,
    vocabulary_service: VocabularyServiceDependency,
    backend_client: BackendClientDependency,
) -> VocabularyEntryRecord:
    return await vocabulary_service.get_or_create(
        request.word,
        backend_client.get_vocabulary_entry,
        request.context,
    )
