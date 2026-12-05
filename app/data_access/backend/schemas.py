from pydantic import BaseModel, ConfigDict, Field

from app.features.vocabulary.schemas import InflectionTag, MeaningDomain, PartOfSpeech


class VocabularyExamplePayload(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    sentence: str
    source: str


class VocabularyMeaningPayload(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    definition: str
    part_of_speech: PartOfSpeech = Field(alias='partOfSpeech')
    domain: MeaningDomain
    source: str
    examples: list[VocabularyExamplePayload] = Field(default_factory=list)


class VocabularyInflectionPayload(BaseModel):
    form: str
    tags: list[InflectionTag]


class VocabularyEntryCreatePayload(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    lemma: str
    source: str
    meanings: list[VocabularyMeaningPayload]
    inflections: list[VocabularyInflectionPayload] = Field(default_factory=list)
