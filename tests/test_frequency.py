"""Tests for tally.frequency (rows FRQ-001 to FRQ-012)."""

from tally.frequency import top_words, word_frequencies


def test_frq_001_empty_text() -> None:
    """Count no words in empty text."""
    assert word_frequencies("") == {}


def test_frq_002_single_word() -> None:
    """Count a single word once."""
    assert word_frequencies("hello") == {"hello": 1}


def test_frq_003_split_on_whitespace() -> None:
    """Split tokens on tabs, newlines, and repeated spaces."""
    assert word_frequencies("one\ttwo\nthree   four") == {
        "one": 1,
        "two": 1,
        "three": 1,
        "four": 1,
    }


def test_frq_004_case_folding_merges() -> None:
    """Merge case variants by case folding."""
    assert word_frequencies("The THE the") == {"the": 3}


def test_frq_005_ascii_punctuation_edges_ignored() -> None:
    """Ignore leading and trailing ASCII punctuation."""
    assert word_frequencies("the, (the)") == {"the": 2}


def test_frq_006_interior_punctuation_kept() -> None:
    """Keep interior punctuation as part of the word."""
    assert word_frequencies("don't") == {"don't": 1}


def test_frq_007_unicode_punctuation_edges_ignored() -> None:
    """Ignore leading and trailing Unicode punctuation."""
    assert word_frequencies("“the” —the") == {"the": 2}


def test_frq_008_empty_after_stripping_dropped() -> None:
    """Drop tokens that are empty after punctuation stripping."""
    assert word_frequencies("hello -- world") == {"hello": 1, "world": 1}


def test_frq_009_top_words_count_descending() -> None:
    """Order top pairs by count descending."""
    assert top_words({"b": 3, "a": 2, "c": 1}, 10) == [("b", 3), ("a", 2), ("c", 1)]


def test_frq_010_top_words_ties_alphabetical() -> None:
    """Break equal counts alphabetically."""
    assert top_words({"beta": 2, "alpha": 2, "gamma": 1}, 10) == [
        ("alpha", 2),
        ("beta", 2),
        ("gamma", 1),
    ]


def test_frq_011_top_words_limit_zero() -> None:
    """Return no pairs for a zero limit."""
    assert top_words({"a": 1}, 0) == []


def test_frq_012_top_words_limit_exceeds_vocabulary() -> None:
    """Return every pair when the limit exceeds the vocabulary."""
    assert top_words({"a": 1, "b": 2}, 5) == [("b", 2), ("a", 1)]
