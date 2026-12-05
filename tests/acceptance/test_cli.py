"""In-process tests for the tally CLI (rows CLI-001 to CLI-037)."""

from __future__ import annotations

import io
import os
import sys
from pathlib import Path

import pytest
from conftest import FIXTURES_DIR

from tally.cli import main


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


def test_cli_016_failed_input_is_skipped(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Skip a failed input, count the others, and return 1."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["simple.txt", "missing.txt", "multi_a.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        4       24 simple.txt\n"
        "       1        3       14 multi_a.txt\n"
        "       3        7       38 total\n"
    )
    assert captured.err == "tally: missing.txt: No such file or directory\n"


def test_cli_017_only_missing_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print no output for one missing file and return 1."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["missing.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "tally: missing.txt: No such file or directory\n"


def test_cli_018_directory_operand(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report a directory operand and return 1."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["."]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "tally: .: Is a directory\n"


def test_cli_019_undecodable_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report an undecodable file and count only the readable one."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["simple.txt", "invalid_utf8.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        4       24 simple.txt\n       2        4       24 total\n"
    )
    assert captured.err == "tally: invalid_utf8.txt: Invalid UTF-8\n"


@pytest.mark.skipif(os.geteuid() == 0, reason="root can read a locked file")
def test_cli_020_permission_denied(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    """Report a permission failure for a file passed by absolute path."""
    locked = tmp_path / "locked.txt"
    locked.write_text("one\n", encoding="utf-8")
    locked.chmod(0o000)
    assert main([str(locked)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"tally: {locked}: Permission denied\n"


def test_cli_021_undecodable_stdin(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Report undecodable standard input named dash and return 1."""
    stdin = io.TextIOWrapper(io.BytesIO(b"caf\xe9 ok\n"), encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", stdin)
    assert main([]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "tally: -: Invalid UTF-8\n"


def test_cli_022_json_one_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print one JSON object for one file."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}]}\n'
    )
    assert captured.err == ""


def test_cli_023_json_two_files_and_total(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print two JSON file objects and a total object."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "multi_a.txt", "multi_b.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "multi_a.txt", "lines": 1, "words": 3, "chars": 14},'
        ' {"name": "multi_b.txt", "lines": 2, "words": 3, "chars": 14}],'
        ' "total": {"lines": 3, "words": 6, "chars": 28}}\n'
    )
    assert captured.err == ""


def test_cli_024_json_top_limit(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the top pairs as JSON when the limit is given."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "--top", "2", "mixed.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "mixed.txt", "lines": 2, "words": 7, "chars": 35}],'
        ' "top": [{"word": "the", "count": 4}, {"word": "beta", "count": 2}]}\n'
    )
    assert captured.err == ""


def test_cli_025_json_top_zero_is_empty_list(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print an empty top list for a zero limit under JSON."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "--top", "0", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}], "top": []}\n'
    )
    assert captured.err == ""


def test_cli_026_json_standard_input(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Name standard input dash in JSON output."""
    stdin = io.TextIOWrapper(io.BytesIO(b"one two three\n"), encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", stdin)
    assert main(["--json"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ('{"files": [{"name": "-", "lines": 1, "words": 3, "chars": 14}]}\n')
    assert captured.err == ""


def test_cli_027_json_with_missing_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print JSON for the readable file and return 1 for the missing one."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "simple.txt", "missing.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}],'
        ' "total": {"lines": 2, "words": 4, "chars": 24}}\n'
    )
    assert captured.err == "tally: missing.txt: No such file or directory\n"


def test_cli_028_json_version(capsys: pytest.CaptureFixture[str]) -> None:
    """Print the plain version line under JSON."""
    assert main(["--json", "--version"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "tally 0.1.0\n"
    assert captured.err == ""


def test_cli_029_negative_top_omits_frequency_block(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Omit the frequency block for a negative limit."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "-1", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"
    assert captured.err == ""


def test_cli_030_double_dash_before_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Treat a file after the sentinel as a file operand."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--", "simple.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        4       24 simple.txt\n"
    assert captured.err == ""


def test_cli_031_double_dash_top_is_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Treat the token after the sentinel as a file name."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--", "--top"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == "tally: --top: No such file or directory\n"


def test_cli_032_crlf_file(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Count CRLF text without translating newlines."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["crlf.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "       2        3        8 crlf.txt\n"
    assert captured.err == ""


def test_cli_033_json_non_ascii_words(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print non-ASCII words unescaped in JSON output."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "--top", "unicode.txt"]) == 0
    captured = capsys.readouterr()
    assert captured.out == (
        '{"files": [{"name": "unicode.txt", "lines": 2, "words": 3, "chars": 13}],'
        ' "top": [{"word": "café", "count": 1}, {"word": "naïve", "count": 1},'
        ' {"word": "☕", "count": 1}]}\n'
    )
    assert captured.err == ""


def test_cli_034_two_missing_files(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Print the zero total row and both error lines in argument order."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["missing_a.txt", "missing_b.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == "       0        0        0 total\n"
    assert captured.err == (
        "tally: missing_a.txt: No such file or directory\n"
        "tally: missing_b.txt: No such file or directory\n"
    )


def test_cli_035_top_joins_readable_inputs_only(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Build the frequency table from the readable inputs only."""
    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--top", "simple.txt", "missing.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == (
        "       2        4       24 simple.txt\n"
        "       2        4       24 total\n"
        "\n"
        "       2 beta\n"
        "       1 alpha\n"
        "       1 gamma\n"
    )
    assert captured.err == "tally: missing.txt: No such file or directory\n"


def test_cli_036_unknown_option_is_usage_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Raise the argparse usage error with status 2."""
    with pytest.raises(SystemExit) as exit_info:
        main(["--bogus"])
    assert exit_info.value.code == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.endswith("tally: error: unrecognized arguments: --bogus\n")


def test_cli_037_json_error_compositions(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Keep JSON valid when stdin is closed, every operand fails, or bare --top meets a file."""
    monkeypatch.setattr(sys, "stdin", None)
    assert main(["--json"]) == 1
    captured = capsys.readouterr()
    assert captured.out == '{"files": []}\n'
    assert captured.err == "tally: -: Bad file descriptor\n"

    monkeypatch.chdir(FIXTURES_DIR)
    assert main(["--json", "missing_a.txt", "missing_b.txt"]) == 1
    captured = capsys.readouterr()
    assert captured.out == '{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}\n'
    assert captured.err == (
        "tally: missing_a.txt: No such file or directory\n"
        "tally: missing_b.txt: No such file or directory\n"
    )

    assert main(["--json", "--top", "x"]) == 1
    captured = capsys.readouterr()
    assert captured.out == '{"files": [], "top": []}\n'
    assert captured.err == "tally: x: No such file or directory\n"
