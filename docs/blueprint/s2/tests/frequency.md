# Frequency tests

Rows cover Spec stories 7, 8, and 9. Every input is a literal string or literal mapping; no fixture is read.

A test function is named `test_<row id lowercased>_<short description>`.

## Rows

| Row | Story | Behaviour | Input | Expected |
| --- | --- | --- | --- | --- |
| FRQ-001 | 8 | Empty text has no words | `word_frequencies("")` | `{}` |
| FRQ-002 | 8 | A single word counts once | `word_frequencies("hello")` | `{"hello": 1}` |
| FRQ-003 | 8 | Tabs, newlines, and repeated spaces separate tokens | `word_frequencies("one\ttwo\nthree   four")` | `{"one": 1, "two": 1, "three": 1, "four": 1}` |
| FRQ-004 | 8 | Case folding merges case variants | `word_frequencies("The THE the")` | `{"the": 3}` |
| FRQ-005 | 8 | Leading and trailing ASCII punctuation is ignored | `word_frequencies("the, (the)")` | `{"the": 2}` |
| FRQ-006 | 8 | Interior punctuation stays part of the word | `word_frequencies("don't")` | `{"don't": 1}` |
| FRQ-007 | 8 | Leading and trailing Unicode punctuation is ignored | `word_frequencies("“the” —the")` | `{"the": 2}` |
| FRQ-008 | 8 | Tokens empty after stripping are dropped | `word_frequencies("hello -- world")` | `{"hello": 1, "world": 1}` |
| FRQ-009 | 7 | `top_words` orders pairs by count descending | `top_words({"b": 3, "a": 2, "c": 1}, 10)` | `[("b", 3), ("a", 2), ("c", 1)]` |
| FRQ-010 | 9 | Equal counts break ties alphabetically | `top_words({"beta": 2, "alpha": 2, "gamma": 1}, 10)` | `[("alpha", 2), ("beta", 2), ("gamma", 1)]` |
| FRQ-011 | 7 | Limit zero returns no pairs | `top_words({"a": 1}, 0)` | `[]` |
| FRQ-012 | 7 | A limit above the vocabulary returns every pair | `top_words({"a": 1, "b": 2}, 5)` | `[("b", 2), ("a", 1)]` |

## Test names

| Row | Test function |
| --- | --- |
| FRQ-001 | `test_frq_001_empty_text` |
| FRQ-002 | `test_frq_002_single_word` |
| FRQ-003 | `test_frq_003_split_on_whitespace` |
| FRQ-004 | `test_frq_004_case_folding_merges` |
| FRQ-005 | `test_frq_005_ascii_punctuation_edges_ignored` |
| FRQ-006 | `test_frq_006_interior_punctuation_kept` |
| FRQ-007 | `test_frq_007_unicode_punctuation_edges_ignored` |
| FRQ-008 | `test_frq_008_empty_after_stripping_dropped` |
| FRQ-009 | `test_frq_009_top_words_count_descending` |
| FRQ-010 | `test_frq_010_top_words_ties_alphabetical` |
| FRQ-011 | `test_frq_011_top_words_limit_zero` |
| FRQ-012 | `test_frq_012_top_words_limit_exceeds_vocabulary` |

## Contract notes

- `word_frequencies` splits on Unicode whitespace, strips leading and trailing characters whose Unicode category starts with `P`, applies `str.casefold`, and drops tokens empty after stripping.
- `top_words` sorts by count descending, then word ascending in code-point order, and returns at most `limit` pairs; `limit` at or below zero returns `[]`.
