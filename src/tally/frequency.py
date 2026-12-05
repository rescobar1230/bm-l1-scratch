"""Word frequencies for one text."""

import unicodedata
from collections.abc import Mapping


def _strip_punctuation(token: str) -> str:
    start = 0
    end = len(token)
    while start < end and unicodedata.category(token[start]).startswith("P"):
        start += 1
    while end > start and unicodedata.category(token[end - 1]).startswith("P"):
        end -= 1
    return token[start:end]


def word_frequencies(text: str) -> dict[str, int]:
    """Return each normalised word's count in ``text``.

    Tokens are split on Unicode whitespace, stripped of leading and trailing
    characters whose Unicode category starts with ``P``, and case-folded.
    Tokens empty after stripping are dropped.
    """
    counts: dict[str, int] = {}
    for token in text.split():
        word = _strip_punctuation(token).casefold()
        if word:
            counts[word] = counts.get(word, 0) + 1
    return counts


def top_words(frequencies: Mapping[str, int], limit: int) -> list[tuple[str, int]]:
    """Return up to ``limit`` ``(word, count)`` pairs, most frequent first.

    Pairs are ordered by count descending, then word ascending. A ``limit``
    at or below zero returns no pairs.
    """
    if limit <= 0:
        return []
    ordered = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:limit]
