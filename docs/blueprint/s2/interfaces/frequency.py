"""Word frequencies for one text."""

from collections.abc import Mapping


def word_frequencies(text: str) -> dict[str, int]:
    """Return each normalised word's count in ``text``.

    Tokens are split on Unicode whitespace, stripped of leading and trailing
    characters whose Unicode category starts with ``P``, and case-folded.
    Tokens empty after stripping are dropped.
    """
    raise NotImplementedError


def top_words(frequencies: Mapping[str, int], limit: int) -> list[tuple[str, int]]:
    """Return up to ``limit`` ``(word, count)`` pairs, most frequent first.

    Pairs are ordered by count descending, then word ascending. A ``limit``
    at or below zero returns no pairs.
    """
    raise NotImplementedError
