"""Command-line entry point for tally."""

from collections.abc import Sequence


def main(argv: Sequence[str] | None = None) -> int:
    """Run tally with ``argv`` (default: ``sys.argv[1:]``) and return the exit status.

    ``argv`` holds ``[--top [N]] [--version] [file ...]``; with no file argument,
    standard input is read and named ``-``. Returns 0 on success, or 1 after
    writing one error line to standard error when the output cannot be written.
    """
    raise NotImplementedError
