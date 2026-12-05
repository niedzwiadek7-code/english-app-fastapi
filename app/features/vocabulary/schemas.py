from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class PartOfSpeech(Enum):
    NOUN = 'noun'
    VERB = 'verb'
    ADJECTIVE = 'adjective'
    ADVERB = 'adverb'
    PRONOUN = 'pronoun'
    PREPOSITION = 'preposition'
    CONJUNCTION = 'conjunction'
    DETERMINER = 'determiner'
    INTERJECTION = 'interjection'
    AUXILIARY_VERB = 'auxiliary_verb'
    PARTICLE = 'particle'
    NUMERAL = 'numeral'
    PHRASE = 'phrase'
    OTHER = 'other'


class MeaningDomain(Enum):
    GENERAL = 'general'
    BUSINESS = 'business'
    TECHNOLOGY = 'technology'
    MEDICINE = 'medicine'


class InflectionTag(Enum):
    PAST = 'past'
    PAST_PARTICIPLE = 'past_participle'
    PRESENT_PARTICIPLE = 'present_participle'
    THIRD_PERSON_SINGULAR = 'third_person_singular'
    PLURAL = 'plural'
    SINGULAR = 'singular'
    COMPARATIVE = 'comparative'
    SUPERLATIVE = 'superlative'
    FEMININE = 'feminine'
    MASCULINE = 'masculine'
    NEUTER = 'neuter'
    INFINITIVE = 'infinitive'


class ExampleDefinition(BaseModel):
    sentence: str


class MeaningDefinition(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    definition: str
    part_of_speech: PartOfSpeech = Field(alias='partOfSpeech')
    domain: MeaningDomain = Field(default=MeaningDomain.GENERAL)
    examples: list[ExampleDefinition] = Field(default_factory=list)


class InflectionDefinition(BaseModel):
    form: str
    tags: list[InflectionTag]


class VocabularyDefinitionCandidate(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    lemma: str
    meanings: list[MeaningDefinition]
    inflections: list[InflectionDefinition] = Field(default_factory=list)


class VocabularyDefinition(VocabularyDefinitionCandidate):
    meanings: list[MeaningDefinition] = Field(min_length=1)


class VocabularyMeaningRecord(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    definition: str
    part_of_speech: PartOfSpeech = Field(alias='partOfSpeech')
    domain: MeaningDomain
    source: str


class VocabularyEntryRecord(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int
    lemma: str
    source: str
    audio_url: str | None = Field(default=None, alias='audioUrl')
    meanings: list[VocabularyMeaningRecord]


class VocabularyAnalysisRequest(BaseModel):
    word: str = Field(min_length=1, max_length=255)
    context: str | None = None


class MeaningSelection(BaseModel):
    meaning_index: int = Field(alias='meaningIndex', ge=0)
