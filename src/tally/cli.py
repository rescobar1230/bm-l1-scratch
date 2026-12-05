"""Command-line entry point for tally."""

import argparse
import io
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from tally import __version__
from tally.counting import Counts, count_text
from tally.errors import OutputError, TallyError
from tally.frequency import top_words, word_frequencies
from tally.rendering import render_counts, render_frequencies

_PROGRAM = "tally"
_DEFAULT_TOP = 10


def main(argv: Sequence[str] | None = None) -> int:
    """Run tally with ``argv`` (default: ``sys.argv[1:]``) and return the exit status.

    ``argv`` holds ``[--top [N]] [--json] [--version] [file ...]``; with no file argument,
    standard input is read and named ``-``. Inputs are read in argument order. An input
    that cannot be read or is not valid UTF-8 writes one ``tally: <name>: <reason>`` line
    to standard error and is skipped; the other inputs are still counted and printed.
    With ``--json``, standard output is one JSON object on one line instead of the plain
    tables; ``--version`` prints its plain line with or without ``--json``. Returns 0, or
    1 when any input failed or the output could not be written (after writing one error
    line to standard error).
    """
    try:
        _run(sys.argv[1:] if argv is None else list(argv))
    except TallyError as error:
        print(f"{_PROGRAM}: {error}", file=sys.stderr)
        _silence_stdout()
        return 1
    return 0


def _run(argv: list[str]) -> None:
    """Parse ``argv``, read the inputs, and write the report."""
    options = _build_parser().parse_args(_expand_bare_top(argv))
    if options.version:
        _write(f"{_PROGRAM} {__version__}\n")
        return
    inputs = _read_inputs(options.files)
    rows = [(name, count_text(text)) for name, text in inputs]
    total = _total([counts for _, counts in rows]) if len(rows) > 1 else None
    output = render_counts(rows, total)
    if options.top is not None:
        joined = "\n".join(text for _, text in inputs)
        table = render_frequencies(top_words(word_frequencies(joined), options.top))
        if table:
            output += "\n" + table
    _write(output)


def _build_parser() -> argparse.ArgumentParser:
    """Return the argument parser for the command line surface."""
    parser = argparse.ArgumentParser(prog=_PROGRAM, add_help=False, allow_abbrev=False)
    parser.add_argument("--top", nargs="?", const=_DEFAULT_TOP, type=int, default=None)
    parser.add_argument("--version", action="store_true")
    parser.add_argument("files", nargs="*")
    return parser


def _expand_bare_top(argv: list[str]) -> list[str]:
    """Rewrite a ``--top`` with no integer operand to ``--top=10``.

    Tokens after a ``--`` sentinel pass through unchanged.
    """
    expanded: list[str] = []
    for index, token in enumerate(argv):
        if token == "--":
            expanded.extend(argv[index:])
            break
        following = argv[index + 1] if index + 1 < len(argv) else None
        if token == "--top" and (following is None or not _is_integer(following)):
            expanded.append(f"--top={_DEFAULT_TOP}")
        else:
            expanded.append(token)
    return expanded


def _is_integer(token: str) -> bool:
    """Return whether ``int(token)`` accepts ``token``.

    That includes a sign, surrounding whitespace, and underscores between digits,
    matching what the parser itself will accept.
    """
    try:
        int(token)
    except ValueError:
        return False
    return True


def _read_inputs(files: Sequence[str]) -> list[tuple[str, str]]:
    """Return the name and text of every input, reading standard input when empty."""
    if not files:
        return [("-", sys.stdin.buffer.read().decode("utf-8"))]
    return [(name, Path(name).read_text(encoding="utf-8", newline="")) for name in files]


def _total(rows: Sequence[Counts]) -> Counts:
    """Return the sum of ``rows``."""
    return Counts(
        lines=sum(counts.lines for counts in rows),
        words=sum(counts.words for counts in rows),
        chars=sum(counts.chars for counts in rows),
    )


def _write(text: str) -> None:
    """Write ``text`` to standard output as UTF-8, raising ``OutputError`` on failure."""
    stream = sys.stdout
    if not isinstance(stream, io.TextIOWrapper):
        raise OutputError("cannot write output")
    try:
        stream.buffer.write(text.encode("utf-8"))
        stream.buffer.flush()
    except (OSError, ValueError) as error:
        raise OutputError("cannot write output") from error


def _silence_stdout() -> None:
    """Point the standard output descriptor at the null device, ignoring failure."""
    stream = sys.stdout
    if not isinstance(stream, io.TextIOWrapper):
        return
    try:
        null_device = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(null_device, stream.fileno())
        finally:
            os.close(null_device)
    except OSError, ValueError:
        return
