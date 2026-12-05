"""Tests for tally.counting.count_text (rows CNT-001 to CNT-008)."""

from tally.counting import Counts, count_text


def test_cnt_001_empty_text() -> None:
    """Count nothing in empty text."""
    assert count_text("") == Counts(lines=0, words=0, chars=0)


def test_cnt_002_one_newline_terminated_line() -> None:
    """Count one newline-terminated line."""
    assert count_text("alpha beta\n") == Counts(lines=1, words=2, chars=11)


def test_cnt_003_final_line_without_trailing_newline() -> None:
    """Count the final unterminated line as a line."""
    assert count_text("alpha beta") == Counts(lines=1, words=2, chars=10)


def test_cnt_004_interior_blank_line() -> None:
    """Count an interior blank line as a line."""
    assert count_text("alpha\n\nbeta\n") == Counts(lines=3, words=2, chars=12)


def test_cnt_005_tabs_and_multiple_spaces() -> None:
    """Separate words on tabs and repeated spaces."""
    assert count_text("alpha\t beta  gamma\n") == Counts(lines=1, words=3, chars=19)


def test_cnt_006_non_ascii_code_points() -> None:
    """Count characters as code points, not bytes."""
    assert count_text("café ☕") == Counts(lines=1, words=2, chars=6)


def test_cnt_007_crlf() -> None:
    """Count CR as a character and both LF endings as lines."""
    assert count_text("one\r\ntwo\r\n") == Counts(lines=2, words=2, chars=10)


def test_cnt_008_whitespace_only() -> None:
    """Count lines and characters but no words in whitespace-only text."""
    assert count_text(" \n\t\n") == Counts(lines=2, words=0, chars=4)
