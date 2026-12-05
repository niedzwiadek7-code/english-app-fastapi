from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class PositionRange(BaseModel):
    from_: int = Field(alias='from', ge=1)
    to: int = Field(ge=1)


class SplitItem(BaseModel):
    word: str = Field(min_length=1)
    positions: list[PositionRange] = Field(
        min_length=1,
        validation_alias=AliasChoices('position', 'positions'),
    )


class SplitSegmentOutput(BaseModel):
    items: list[SplitItem] = Field(min_length=1)


class TranscriptSegment(BaseModel):
    text: str = Field(min_length=1)


class VocabularyOccurrencePayload(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    entry_id: int = Field(alias='entryId', gt=0)
    selected_meaning_id: int = Field(alias='selectedMeaningId', gt=0)
    positions: list[PositionRange] = Field(min_length=1)


class SegmentProcessingResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    occurrences: list[VocabularyOccurrencePayload]
    skipped_items: int = Field(default=0, alias='skippedItems', ge=0)
    diagnostics: list[str] = Field(default_factory=list)
