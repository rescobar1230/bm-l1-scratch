"""Acceptance tests that run the installed tally console script (rows ACC-001 to ACC-029)."""

from __future__ import annotations

import os
import subprocess
from typing import TYPE_CHECKING

import pytest
from conftest import FIXTURES_DIR, TALLY_SCRIPT, tally_environment

if TYPE_CHECKING:
    from pathlib import Path

    from conftest import RunCli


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
            env=tally_environment(),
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
            env=tally_environment(),
            check=False,
        )
    assert result.returncode == 1
    assert result.stderr == "tally: cannot write output\n"


def test_acc_013_missing_file_among_readable(run_cli: RunCli) -> None:
    """Report one missing file, count the others, and return 1."""
    result = run_cli(["simple.txt", "missing.txt", "multi_a.txt"])
    assert result.returncode == 1
    assert result.stdout == (
        "       2        4       24 simple.txt\n"
        "       1        3       14 multi_a.txt\n"
        "       3        7       38 total\n"
    )
    assert result.stderr == "tally: missing.txt: No such file or directory\n"


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read a locked file")
def test_acc_014_unreadable_file(tmp_path: Path) -> None:
    """Report an unreadable file named by its operand."""
    locked = tmp_path / "locked.txt"
    locked.write_text("a\n", encoding="utf-8")
    locked.chmod(0o000)
    result = subprocess.run(
        [str(TALLY_SCRIPT), str(locked)],
        cwd=FIXTURES_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == f"tally: {locked}: Permission denied\n"


def test_acc_015_undecodable_file_is_error_for_that_file(run_cli: RunCli) -> None:
    """Count the readable file and report the undecodable one."""
    result = run_cli(["invalid_utf8.txt", "simple.txt"])
    assert result.returncode == 1
    assert result.stdout == (
        "       2        4       24 simple.txt\n       2        4       24 total\n"
    )
    assert result.stderr == "tally: invalid_utf8.txt: Invalid UTF-8\n"


def test_acc_016_directory_operand(run_cli: RunCli) -> None:
    """Report a directory operand."""
    result = run_cli(["."])
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr == "tally: .: Is a directory\n"


def test_acc_017_undecodable_stdin() -> None:
    """Report undecodable standard input."""
    result = subprocess.run(
        [str(TALLY_SCRIPT)],
        cwd=FIXTURES_DIR,
        input=b"\xff\n",
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.decode("utf-8") == "tally: -: Invalid UTF-8\n"


def test_acc_018_closed_stdin() -> None:
    """Report a standard input that is closed at startup."""
    result = subprocess.run(
        ["/bin/sh", "-c", 'exec "$0" 0<&-', str(TALLY_SCRIPT)],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.decode("utf-8") == "tally: -: Bad file descriptor\n"


def test_acc_019_json_for_one_file(run_cli: RunCli) -> None:
    """Print one JSON file object without a total or top key."""
    result = run_cli(["--json", "simple.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        '{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}]}\n'
    )
    assert result.stderr == ""


def test_acc_020_json_with_top_and_total(run_cli: RunCli) -> None:
    """Print JSON rows, a total, and the top pairs."""
    result = run_cli(["--json", "--top", "2", "mixed.txt", "ties.txt"])
    assert result.returncode == 0
    assert result.stdout == (
        '{"files": [{"name": "mixed.txt", "lines": 2, "words": 7, "chars": 35},'
        ' {"name": "ties.txt", "lines": 2, "words": 4, "chars": 23}],'
        ' "total": {"lines": 4, "words": 11, "chars": 58},'
        ' "top": [{"word": "the", "count": 4}, {"word": "alpha", "count": 3}]}\n'
    )
    assert result.stderr == ""


def test_acc_021_json_with_missing_file(run_cli: RunCli) -> None:
    """Keep stdout one valid JSON object when a file is missing."""
    result = run_cli(["--json", "simple.txt", "missing.txt"])
    assert result.returncode == 1
    assert result.stdout == (
        '{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}],'
        ' "total": {"lines": 2, "words": 4, "chars": 24}}\n'
    )
    assert result.stderr == "tally: missing.txt: No such file or directory\n"


def test_acc_022_json_is_utf8_under_ascii_locale() -> None:
    """Write JSON as UTF-8 whatever the locale says."""
    result = subprocess.run(
        [str(TALLY_SCRIPT), "--json", "--top", "unicode.txt"],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(PYTHONIOENCODING="ascii"),
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout.decode("utf-8") == (
        '{"files": [{"name": "unicode.txt", "lines": 2, "words": 3, "chars": 13}],'
        ' "top": [{"word": "café", "count": 1}, {"word": "naïve", "count": 1},'
        ' {"word": "☕", "count": 1}]}\n'
    )
    assert result.stderr == b""


def test_acc_023_non_ascii_missing_path_under_ascii_locale() -> None:
    """Echo a non-ASCII operand as UTF-8 on stderr."""
    result = subprocess.run(
        [str(TALLY_SCRIPT), "café.txt"],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(PYTHONIOENCODING="ascii"),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr.decode("utf-8") == "tally: café.txt: No such file or directory\n"


def test_acc_024_closed_stdout() -> None:
    """Report a closed standard output."""
    result = subprocess.run(
        ["/bin/sh", "-c", 'exec "$0" simple.txt 1>&-', str(TALLY_SCRIPT)],
        cwd=FIXTURES_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stderr == "tally: cannot write output\n"


def test_acc_025_non_utf8_missing_path() -> None:
    """Echo a non-UTF-8 operand as its original bytes."""
    result = subprocess.run(
        [str(TALLY_SCRIPT), b"\xff.txt"],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert result.stderr == b"tally: \xff.txt: No such file or directory\n"


def test_acc_026_closed_stderr() -> None:
    """Ignore a failure writing to a closed standard error."""
    result = subprocess.run(
        ["/bin/sh", "-c", 'exec "$0" missing.txt 2>&-', str(TALLY_SCRIPT)],
        cwd=FIXTURES_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout == ""


def test_acc_027_non_utf8_readable_file_plain(tmp_path: Path) -> None:
    """Print a readable file whose name is not valid UTF-8, echoing the operand bytes."""
    operand = os.fsencode(tmp_path) + b"/\xff.txt"
    with open(operand, "wb") as stream:
        stream.write(b"hi there\n")
    result = subprocess.run(
        [str(TALLY_SCRIPT), operand],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == b"       1        2        9 " + operand + b"\n"
    assert result.stderr == b""


def test_acc_028_non_utf8_readable_file_json(tmp_path: Path) -> None:
    """Print a JSON row whose name replaces each undecodable byte with U+FFFD."""
    operand = os.fsencode(tmp_path) + b"/\xff.txt"
    with open(operand, "wb") as stream:
        stream.write(b"hi there\n")
    result = subprocess.run(
        [str(TALLY_SCRIPT), "--json", operand],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 0
    name = f"{tmp_path}/\ufffd.txt"
    assert result.stdout.decode("utf-8") == (
        f'{{"files": [{{"name": "{name}", "lines": 1, "words": 2, "chars": 9}}]}}\n'
    )
    assert result.stderr == b""


def test_acc_029_json_error_compositions() -> None:
    """Keep JSON output valid when every operand fails or standard input is closed."""
    result = subprocess.run(
        [str(TALLY_SCRIPT), "--json", "missing_a.txt", "missing_b.txt"],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout.decode("utf-8") == (
        '{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}\n'
    )
    assert result.stderr.decode("utf-8") == (
        "tally: missing_a.txt: No such file or directory\n"
        "tally: missing_b.txt: No such file or directory\n"
    )

    result = subprocess.run(
        ["/bin/sh", "-c", 'exec "$0" --json 0<&-', str(TALLY_SCRIPT)],
        cwd=FIXTURES_DIR,
        capture_output=True,
        env=tally_environment(),
        check=False,
    )
    assert result.returncode == 1
    assert result.stdout.decode("utf-8") == '{"files": []}\n'
    assert result.stderr.decode("utf-8") == "tally: -: Bad file descriptor\n"
