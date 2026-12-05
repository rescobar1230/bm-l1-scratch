"""Acceptance tests that run the installed tally console script (rows ACC-001 to ACC-012)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Protocol

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"
TALLY_SCRIPT = Path(sys.executable).with_name("tally")


class RunCli(Protocol):
    """Run the tally console script and capture its text output."""

    def __call__(
        self, args: list[str], *, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Run the script with arguments and optional standard input."""
        ...


def _environment() -> dict[str, str]:
    """Return the subprocess environment with the C.UTF-8 locale."""
    environment = dict(os.environ)
    environment["LC_ALL"] = "C.UTF-8"
    return environment


def test_acc_001_line_count_for_one_file(run_cli: RunCli) -> None:
    """Print the line count, word count, and character count of one file."""
    result = run_cli(["simple.txt"])
    assert result.returncode == 0
    assert result.stdout == "       2        4       24 simple.txt\n"
    assert result.stderr == ""


def test_acc_002_word_count_for_one_file(run_cli: RunCli) -> None:
    """Print the word count of one file."""
    result = run_cli(["mixed.txt"])
    assert result.returncode == 0
    assert result.stdout == "       2        7       35 mixed.txt\n"
    assert result.stderr == ""


def test_acc_003_character_count_for_non_ascii_text(run_cli: RunCli) -> None:
    """Count characters as code points, not bytes."""
    result = run_cli(["unicode.txt"])
    assert result.returncode == 0
    assert result.stdout == "       2        3       13 unicode.txt\n"
    assert result.stderr == ""


def test_acc_004_standard_input_without_files(run_cli: RunCli) -> None:
    """Read standard input when no file argument is given."""
    result = run_cli([], input_text="one two three\n")
    assert result.returncode == 0
    assert result.stdout == "       1        3       14 -\n"
    assert result.stderr == ""


def test_acc_005_one_row_per_file_and_total(run_cli: RunCli) -> None:
    """Print one row per file plus a total row."""
    result = run_cli(["multi_a.txt", "multi_b.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        "       1        3       14 multi_a.txt\n"
        "       2        3       14 multi_b.txt\n"
        "       3        6       28 total\n"
    )
    assert result.stderr == ""


def test_acc_006_top_limit_frequency_table(run_cli: RunCli) -> None:
    """Print a bounded frequency table after the count rows."""
    result = run_cli(["--top", "2", "mixed.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        "       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n"
    )
    assert result.stderr == ""


def test_acc_007_case_insensitive_frequency(run_cli: RunCli) -> None:
    """Merge case variants and ignore edge punctuation."""
    result = run_cli(["--top", "3", "mixed.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        "       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n       1 alpha\n"
    )
    assert result.stderr == ""


def test_acc_008_ties_broken_alphabetically(run_cli: RunCli) -> None:
    """Break equal frequency counts alphabetically."""
    result = run_cli(["--top", "3", "ties.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        "       2        4       23 ties.txt\n\n       2 alpha\n       1 beta\n       1 gamma\n"
    )
    assert result.stderr == ""


def test_acc_009_bare_top_defaults_to_ten(run_cli: RunCli) -> None:
    """Cap a bare top option's table at ten rows."""
    result = run_cli(["--top", "many.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        "       1       12       73 many.txt\n"
        "\n"
        "       1 alpha\n"
        "       1 bravo\n"
        "       1 charlie\n"
        "       1 delta\n"
        "       1 echo\n"
        "       1 foxtrot\n"
        "       1 golf\n"
        "       1 hotel\n"
        "       1 india\n"
        "       1 juliet\n"
    )
    assert result.stderr == ""


def test_acc_010_version(run_cli: RunCli) -> None:
    """Print the version and exit zero."""
    result = run_cli(["--version"])
    assert result.returncode == 0
    assert result.stdout == "tally 0.1.0\n"
    assert result.stderr == ""


def test_acc_011_closed_pipe_write_failure() -> None:
    """Report a closed-pipe write failure with exit 1 and no traceback."""
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    try:
        result = subprocess.run(
            [str(TALLY_SCRIPT), "simple.txt"],
            cwd=FIXTURES_DIR,
            stdout=write_fd,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=_environment(),
            check=False,
        )
    finally:
        os.close(write_fd)
    assert result.returncode == 1
    assert result.stderr == "tally: cannot write output\n"


def test_acc_012_full_disk_write_failure() -> None:
    """Report a full-disk write failure with exit 1 and no traceback."""
    with open("/dev/full", "w") as stdout:
        result = subprocess.run(
            [str(TALLY_SCRIPT), "simple.txt"],
            cwd=FIXTURES_DIR,
            stdout=stdout,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=_environment(),
            check=False,
        )
    assert result.returncode == 1
    assert result.stderr == "tally: cannot write output\n"
