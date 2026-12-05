"""In-process tests for the tally CLI (rows CLI-001 to CLI-015)."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest

from tally.cli import main

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


def test_cli_001_standard_input(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Read standard input when no file argument is given."""
    stdin = io.TextIOWrapper(io.BytesIO(b"one two three\n"), encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", stdin)
    assert main([]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       1        3       14 -\n"


def test_cli_002_one_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the counts of one file."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"


def test_cli_003_two_files_and_total(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print one row per file and a total row."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["multi_a.txt", "multi_b.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        "       1        3       14 multi_a.txt\n"
        "       2        3       14 multi_b.txt\n"
        "       3        6       28 total\n"
    )


def test_cli_004_single_file_has_no_total(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Omit the total row when only one input is read."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"
    assert "total" not in captured.out


def test_cli_005_bare_top_defaults_to_ten(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the frequency table with a bare top option."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        4       24 simple.txt\n\n       2 beta\n       1 alpha\n       1 gamma\n"
    )


def test_cli_006_top_with_explicit_limit(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the two most frequent words."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "2", "mixed.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ("       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n")


def test_cli_007_bare_top_leaves_file_token(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Treat the token after a bare top option as a file name."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "mixed.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n       1 alpha\n"
    )


def test_cli_008_top_equals_and_space_forms_agree(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the same table for the equals and space option forms."""
    monkeypatch.chdir(FIXTURES_DIR)
    expected = "       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n"
    assert main(["--top=2", "mixed.txt"]) == 0
    first = capsys.readouterr().out
    assert main(["--top", "2", "mixed.txt"]) == 0
    second = capsys.readouterr().out
    assert first == expected
    assert second == expected


def test_cli_009_top_zero_omits_frequency_block(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Omit the frequency block for a zero limit."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "0", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"
    assert "\n\n" not in captured.out


def test_cli_010_frequency_ranks_across_files(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rank frequencies across all inputs joined by a newline."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "mixed.txt", "ties.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        7       35 mixed.txt\n"
        "       2        4       23 ties.txt\n"
        "       4       11       58 total\n"
        "\n"
        "       4 the\n"
        "       3 alpha\n"
        "       3 beta\n"
        "       1 gamma\n"
    )


def test_cli_011_version(capsys: pytest.CaptureFixture[str]) -> None:
    """Print the version and exit zero."""
    assert main(["--version"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "tally 0.1.0\n"


def test_cli_012_version_ignores_files(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the version without reading a file argument."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--version", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "tally 0.1.0\n"


def test_cli_013_empty_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print zero counts for an empty file."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["empty.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       0        0        0 empty.txt\n"


def test_cli_014_success_prints_nothing_to_stderr(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print nothing to standard error on success."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"
    assert captured.err == ""


def test_cli_015_bare_top_caps_at_ten(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Cap a bare top option's table at ten rows."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "many.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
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
