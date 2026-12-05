from app.data_access.wiktapi.client import WiktApiClient
from app.data_access.wiktapi.schemas import WiktApiEntry
from app.features.vocabulary.schemas import (
    ExampleDefinition,
    InflectionDefinition,
    InflectionTag,
    MeaningDefinition,
    MeaningDomain,
    PartOfSpeech,
    VocabularyDefinition,
)
from app.features.vocabulary.services.translation.providers.interface import (
    TranslationProvider,
)

_INFLECTION_TAGS = {
    'past': InflectionTag.PAST,
    'past participle': InflectionTag.PAST_PARTICIPLE,
    'present participle': InflectionTag.PRESENT_PARTICIPLE,
    'third person singular': InflectionTag.THIRD_PERSON_SINGULAR,
    'plural': InflectionTag.PLURAL,
    'singular': InflectionTag.SINGULAR,
    'comparative': InflectionTag.COMPARATIVE,
    'superlative': InflectionTag.SUPERLATIVE,
    'feminine': InflectionTag.FEMININE,
    'masculine': InflectionTag.MASCULINE,
    'neuter': InflectionTag.NEUTER,
    'infinitive': InflectionTag.INFINITIVE,
}


class WiktApiTranslationProvider(TranslationProvider):
    def __init__(self, wiktapi_client: WiktApiClient) -> None:
        self._wiktapi_client = wiktapi_client

    @property
    def source(self) -> str:
        return 'WiktApi'

    async def generate_definition(
        self,
        word: str,
        context: str | None = None,
    ) -> VocabularyDefinition | None:
        response = await self._wiktapi_client.get_english_word(word)
        if response is None:
            return None

        entries = [entry for entry in response.entries if entry.lang_code in (None, 'en')]
        meanings = [meaning for entry in entries for meaning in self._get_meanings(entry)]
        if not meanings:
            return None

        inflections = self._get_inflections(entries)
        return VocabularyDefinition(
            lemma=response.word,
            meanings=meanings,
            inflections=inflections,
        )

    @staticmethod
    def _get_meanings(entry: WiktApiEntry) -> list[MeaningDefinition]:
        meanings: list[MeaningDefinition] = []
        for sense in entry.senses:
            glosses = [gloss.strip() for gloss in sense.glosses if gloss.strip()]
            if not glosses:
                continue

            examples = [
                ExampleDefinition(sentence=example.text.strip())
                for example in sense.examples
                if example.text and example.text.strip()
            ]
            meanings.append(
                MeaningDefinition(
                    definition='; '.join(glosses),
                    part_of_speech=WiktApiTranslationProvider._get_part_of_speech(
                        entry.pos,
                        sense.categories,
                    ),
                    domain=MeaningDomain.GENERAL,
                    examples=examples,
                )
            )

        return meanings

    @staticmethod
    def _get_part_of_speech(pos: str | None, categories: list[str]) -> PartOfSpeech:
        if pos is not None:
            try:
                return PartOfSpeech(pos)
            except ValueError:
                pass

        category_words = {word.casefold() for category in categories for word in category.split()}
        category_pos = {
            'nouns': PartOfSpeech.NOUN,
            'noun': PartOfSpeech.NOUN,
            'verbs': PartOfSpeech.VERB,
            'verb': PartOfSpeech.VERB,
            'adjectives': PartOfSpeech.ADJECTIVE,
            'adjective': PartOfSpeech.ADJECTIVE,
            'adverbs': PartOfSpeech.ADVERB,
            'adverb': PartOfSpeech.ADVERB,
            'pronouns': PartOfSpeech.PRONOUN,
            'pronoun': PartOfSpeech.PRONOUN,
            'prepositions': PartOfSpeech.PREPOSITION,
            'preposition': PartOfSpeech.PREPOSITION,
            'conjunctions': PartOfSpeech.CONJUNCTION,
            'conjunction': PartOfSpeech.CONJUNCTION,
            'determiners': PartOfSpeech.DETERMINER,
            'determiner': PartOfSpeech.DETERMINER,
            'interjections': PartOfSpeech.INTERJECTION,
            'interjection': PartOfSpeech.INTERJECTION,
            'particles': PartOfSpeech.PARTICLE,
            'particle': PartOfSpeech.PARTICLE,
            'numerals': PartOfSpeech.NUMERAL,
            'numeral': PartOfSpeech.NUMERAL,
            'phrases': PartOfSpeech.PHRASE,
            'phrase': PartOfSpeech.PHRASE,
        }

        for category_word, part_of_speech in category_pos.items():
            if category_word in category_words:
                return part_of_speech

        return PartOfSpeech.OTHER

    @staticmethod
    def _get_inflections(entries: list[WiktApiEntry]) -> list[InflectionDefinition]:
        inflections: dict[str, InflectionDefinition] = {}
        for entry in entries:
            for form in entry.forms:
                normalized_tags = {tag.casefold().replace('-', ' ').replace('_', ' ') for tag in form.tags}
                tags = {_INFLECTION_TAGS[tag] for tag in normalized_tags if tag in _INFLECTION_TAGS}
                if 'participle' in normalized_tags:
                    if 'past' in normalized_tags:
                        tags.add(InflectionTag.PAST_PARTICIPLE)
                        tags.discard(InflectionTag.PAST)
                    elif 'present' in normalized_tags:
                        tags.add(InflectionTag.PRESENT_PARTICIPLE)
                if 'third person' in normalized_tags and 'singular' in normalized_tags:
                    tags.add(InflectionTag.THIRD_PERSON_SINGULAR)
                if not tags:
                    continue
                inflections[form.form] = InflectionDefinition(
                    form=form.form,
                    tags=sorted(tags, key=lambda tag: tag.value),
                )

        return list(inflections.values())
