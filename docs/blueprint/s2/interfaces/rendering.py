"""Plain-text and JSON rendering of count tables and frequency tables."""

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


def render_json(
    rows: Sequence[tuple[str, Counts]],
    total: Counts | None,
    top: Sequence[tuple[str, int]] | None,
) -> str:
    """Return the JSON document for ``rows``, ``total``, and ``top``.

    The output is one JSON object on one line followed by one trailing newline, with
    separators ``", "`` and ``": "`` and non-ASCII text written as UTF-8 characters, not
    as escape sequences. Keys, in order: ``files``, a list of one
    ``{"name", "lines", "words", "chars"}`` object per row in row order; ``total``, a
    ``{"lines", "words", "chars"}`` object, present only when ``total`` is not ``None``;
    ``top``, a list of ``{"word", "count"}`` objects in pair order, present only when
    ``top`` is not ``None`` (an empty list when ``top`` is empty).
    """
    raise NotImplementedError
