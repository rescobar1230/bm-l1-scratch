"""Command-line entry point for tally."""

from collections.abc import Sequence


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
    raise NotImplementedError
