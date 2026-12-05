"""Plain-text and JSON rendering of count tables and frequency tables."""

import json
from collections.abc import Sequence

from tally.counting import Counts


def render_counts(rows: Sequence[tuple[str, Counts]], total: Counts | None) -> str:
    """Return the count table for ``rows`` and ``total``.

    Each row is ``f"{lines:>8} {words:>8} {chars:>8} {name}"``; the output ends with one
    trailing newline, the ``total`` row comes last, and no rows with no total render ``""``.
    """
    lines = [
        f"{counts.lines:>8} {counts.words:>8} {counts.chars:>8} {name}" for name, counts in rows
    ]
    if total is not None:
        lines.append(f"{total.lines:>8} {total.words:>8} {total.chars:>8} total")
    if not lines:
        return ""
    return "\n".join(lines) + "\n"


def render_frequencies(rows: Sequence[tuple[str, int]]) -> str:
    """Return the frequency table for ``rows``.

    Each row is ``f"{count:>8} {word}"``; the output ends with one trailing newline, and
    empty ``rows`` renders ``""``.
    """
    if not rows:
        return ""
    return "\n".join(f"{count:>8} {word}" for word, count in rows) + "\n"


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
    document: dict[str, object] = {
        "files": [
            {
                "name": name,
                "lines": counts.lines,
                "words": counts.words,
                "chars": counts.chars,
            }
            for name, counts in rows
        ]
    }
    if total is not None:
        document["total"] = {"lines": total.lines, "words": total.words, "chars": total.chars}
    if top is not None:
        document["top"] = [{"word": word, "count": count} for word, count in top]
    return json.dumps(document, ensure_ascii=False) + "\n"
