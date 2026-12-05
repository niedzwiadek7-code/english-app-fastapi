DEFINITION_PROMPT = """\
Create a concise English-to-Polish dictionary entry for this item in context. \
Return structured data with lemma, meanings, and inflections. Include common \
Polish translations as separate meanings, each with a concise Polish definition, \
partOfSpeech from noun, verb, adjective, adverb, pronoun, preposition, conjunction, \
determiner, interjection, auxiliary_verb, particle, numeral, phrase, other; domain \
from general, business, technology, medicine; and a short English example sentence \
where useful. Add known English inflections with tags from past, \
past_participle, present_participle, third_person_singular, plural, singular, \
comparative, superlative, feminine, masculine, neuter, infinitive. \
Keep the lemma in English.
If no suitable meaning can be determined, return an empty meanings list.
Vocabulary item: {word_json}
Context: {context_text_json}
"""

MEANING_SELECTION_PROMPT = """\
Choose the meaning that best fits the English item in this sentence. Return the \
zero-based meaningIndex from the supplied meanings.
Vocabulary item: {word_json}
Sentence: {context_text_json}
Meanings: {meanings_json}
"""
