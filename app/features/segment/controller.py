from fastapi import APIRouter, Depends

from app.dependencies import BackendClientDependency, SegmentServiceDependency
from app.features.segment.schemas import SegmentProcessingResponse, TranscriptSegment
from app.middlewares.security import require_internal_api_key

router = APIRouter(
    prefix='/segments',
    tags=['Segments'],
    dependencies=[Depends(require_internal_api_key)],
)


@router.post('/process', response_model=SegmentProcessingResponse)
async def process_segment(
    segment: TranscriptSegment,
    segment_service: SegmentServiceDependency,
    backend_client: BackendClientDependency,
) -> SegmentProcessingResponse:
    occurrences, skipped_items, diagnostics = await segment_service.process_segment(
        segment,
        backend_client.get_vocabulary_entry,
    )
    return SegmentProcessingResponse(
        occurrences=occurrences,
        skipped_items=skipped_items,
        diagnostics=diagnostics,
    )
