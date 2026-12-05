SEGMENT_SPLIT_PROMPT = """
Choose dictionary-searchable entries from this English sentence.
Prefer single words. Combine words only when they form an established dictionary \
expression, such as "take off", "close eyes", or "point of view". Do not return \
whole clauses or sentence fragments.
Use every token exactly once, in reading order. Return each entry as word and \
one-based inclusive position ranges. Use multiple ranges for separated words.
Sentence: {text_json}
Tokens: {tokens_json}
"""
