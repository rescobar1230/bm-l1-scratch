"""Count lines, words, and characters in one text."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Counts:
    """The line, word, and character counts of one text."""

    lines: int
    words: int
    chars: int


def count_text(text: str) -> Counts:
    """Return the counts of ``text``.

    A line is a newline-terminated run; a final unterminated line counts as a
    line, and empty text has 0 lines. A word is a maximal run of non-whitespace
    characters. Characters are Unicode code points.
    """
    lines = text.count("\n")
    if text and not text.endswith("\n"):
        lines += 1
    return Counts(lines=lines, words=len(text.split()), chars=len(text))
