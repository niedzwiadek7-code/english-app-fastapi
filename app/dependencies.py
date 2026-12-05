from typing import Annotated

from fastapi import Depends, Request

from app.container import Container
from app.data_access.backend.client import BackendClient
from app.features.audio.services.audio.base import AudioService
from app.features.segment.services.segment.base import SegmentService
from app.features.vocabulary.services.vocabulary.base import VocabularyService


def get_container(request: Request) -> Container:
    return request.app.state.container


ContainerDependency = Annotated[Container, Depends(get_container)]


def get_audio_service(container: ContainerDependency) -> AudioService:
    return container.audio_service


def get_backend_client(container: ContainerDependency) -> BackendClient:
    return container.backend_client


def get_segment_service(container: ContainerDependency) -> SegmentService:
    return container.segment_service


def get_vocabulary_service(container: ContainerDependency) -> VocabularyService:
    return container.vocabulary_service


AudioServiceDependency = Annotated[AudioService, Depends(get_audio_service)]
BackendClientDependency = Annotated[BackendClient, Depends(get_backend_client)]
SegmentServiceDependency = Annotated[SegmentService, Depends(get_segment_service)]
VocabularyServiceDependency = Annotated[VocabularyService, Depends(get_vocabulary_service)]
