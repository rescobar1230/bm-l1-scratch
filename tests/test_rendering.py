"""Tests for tally.rendering (rows RND-001 to RND-017)."""

from tally.counting import Counts
from tally.rendering import render_counts, render_frequencies, render_json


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


def test_rnd_009_json_one_row_without_total_or_top() -> None:
    """Render one JSON file object with no total and no top key."""
    assert render_json([("a.txt", Counts(1, 2, 3))], None, None) == (
        '{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}]}\n'
    )


def test_rnd_010_json_two_rows_and_total() -> None:
    """Render two JSON file objects and a total object after them."""
    assert render_json(
        [("a.txt", Counts(1, 2, 3)), ("b.txt", Counts(4, 5, 6))], Counts(5, 7, 9), None
    ) == (
        '{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3},'
        ' {"name": "b.txt", "lines": 4, "words": 5, "chars": 6}],'
        ' "total": {"lines": 5, "words": 7, "chars": 9}}\n'
    )


def test_rnd_011_json_top_list_in_pair_order() -> None:
    """Render the top pairs as JSON objects in pair order."""
    assert render_json([("a.txt", Counts(1, 2, 3))], None, [("apple", 3), ("pear", 2)]) == (
        '{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}],'
        ' "top": [{"word": "apple", "count": 3}, {"word": "pear", "count": 2}]}\n'
    )


def test_rnd_012_json_empty_top_list_is_present() -> None:
    """Render an empty top list rather than omitting the key."""
    assert render_json([("a.txt", Counts(1, 2, 3))], None, []) == (
        '{"files": [{"name": "a.txt", "lines": 1, "words": 2, "chars": 3}], "top": []}\n'
    )


def test_rnd_013_json_no_rows_without_total_or_top() -> None:
    """Render an empty files list."""
    assert render_json([], None, None) == '{"files": []}\n'


def test_rnd_014_json_no_rows_with_zero_total() -> None:
    """Render a zero total object even when no rows exist."""
    assert render_json([], Counts(0, 0, 0), None) == (
        '{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}\n'
    )


def test_rnd_015_json_non_ascii_written_as_utf8() -> None:
    """Write non-ASCII characters as UTF-8 instead of escape sequences."""
    rendered = render_json([("café.txt", Counts(1, 1, 5))], None, [("naïve", 1)])
    assert rendered == (
        '{"files": [{"name": "café.txt", "lines": 1, "words": 1, "chars": 5}],'
        ' "top": [{"word": "naïve", "count": 1}]}\n'
    )
    assert "é" in rendered
    assert "ï" in rendered
    assert "\\u" not in rendered


def test_rnd_016_json_escape_quote_and_backslash() -> None:
    """Escape a double quote and a backslash by JSON rules."""
    assert render_json([('q"b\\s.txt', Counts(1, 2, 3))], None, None) == (
        '{"files": [{"name": "q\\"b\\\\s.txt", "lines": 1, "words": 2, "chars": 3}]}\n'
    )


def test_rnd_017_count_total_row_without_rows() -> None:
    """Render only the total row when there are no rows."""
    assert render_counts([], Counts(0, 0, 0)) == "       0        0        0 total\n"
