"""Plain-text rendering of count tables and frequency tables."""

from collections.abc import Sequence

from tally.counting import Counts


def render_counts(rows: Sequence[tuple[str, Counts]], total: Counts | None) -> str:
    """Return the count table for ``rows`` and ``total``.

    Each row is ``f"{lines:>8} {words:>8} {chars:>8} {name}"``; the output ends with one
    trailing newline, the ``total`` row comes last, and no rows with no total render ``""``.
    """
    raise NotImplementedError


def render_frequencies(rows: Sequence[tuple[str, int]]) -> str:
    """Return the frequency table for ``rows``.

    Each row is ``f"{count:>8} {word}"``; the output ends with one trailing newline, and
    empty ``rows`` renders ``""``.
    """
    raise NotImplementedError
