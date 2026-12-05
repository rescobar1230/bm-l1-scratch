"""Tests for tally.rendering (rows RND-001 to RND-008)."""

from tally.counting import Counts
from tally.rendering import render_counts, render_frequencies


def test_rnd_001_one_count_row_without_total() -> None:
    """Render one count row with no total."""
    assert render_counts([("a.txt", Counts(1, 2, 3))], None) == "       1        2        3 a.txt\n"


def test_rnd_002_total_row_last() -> None:
    """Render the total row last."""
    assert render_counts(
        [("a.txt", Counts(1, 2, 3)), ("b.txt", Counts(4, 5, 6))], Counts(5, 7, 9)
    ) == (
        "       1        2        3 a.txt\n"
        "       4        5        6 b.txt\n"
        "       5        7        9 total\n"
    )


def test_rnd_003_alignment_with_wide_counts_and_long_name() -> None:
    """Align counts of 1 and 123456789 with a long name."""
    assert render_counts(
        [
            ("one.txt", Counts(1, 1, 1)),
            ("a-rather-long-file-name.txt", Counts(123456789, 123456789, 123456789)),
        ],
        None,
    ) == (
        "       1        1        1 one.txt\n"
        "123456789 123456789 123456789 a-rather-long-file-name.txt\n"
    )


def test_rnd_004_no_rows_and_no_total_render_empty() -> None:
    """Render empty text for no rows and no total."""
    assert render_counts([], None) == ""


def test_rnd_005_no_frequency_rows_render_empty() -> None:
    """Render empty text for no frequency rows."""
    assert render_frequencies([]) == ""


def test_rnd_006_frequency_rows_format_count_then_word() -> None:
    """Format frequency rows as count then word."""
    assert render_frequencies([("apple", 3), ("pear", 2)]) == ("       3 apple\n       2 pear\n")


def test_rnd_007_row_named_dash() -> None:
    """Render a row named dash."""
    assert render_counts([("-", Counts(1, 2, 3))], None) == "       1        2        3 -\n"


def test_rnd_008_exactly_one_trailing_newline() -> None:
    """End with exactly one trailing newline, not two."""
    assert render_counts([("a.txt", Counts(1, 2, 3))], None) == "       1        2        3 a.txt\n"
