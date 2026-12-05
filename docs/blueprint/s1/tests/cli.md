# Test table: cli (`CLI-001`..`CLI-015`)

Module: `tally.cli` (`main`). Tests: `tests/acceptance/test_cli.py`. Stories 1, 2, 3, 4, 5, 7, 8, 9, 10, 12.

Every row calls `main([...])` in process. Output is read with pytest's `capsys`; the standard-input row patches `sys.stdin` with a UTF-8 `io.TextIOWrapper` over `io.BytesIO`. File rows `monkeypatch.chdir(FIXTURES_DIR)` first, where `FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"`, and pass the fixture name exactly as shown, so the name printed in the row is the literal fixture name. No row provokes a write failure; `ACC-011` and `ACC-012` own that.

## Fixture literals

| File | Contents | Lines | Words | Chars |
|---|---|---|---|---|
| `simple.txt` | `"alpha beta\nGamma, beta.\n"` | 2 | 4 | 24 |
| `mixed.txt` | `"The the, THE. the\nbeta Beta! alpha\n"` | 2 | 7 | 35 |
| `ties.txt` | `"gamma alpha\nbeta alpha\n"` | 2 | 4 | 23 |
| `multi_a.txt` | `"one two three\n"` | 1 | 3 | 14 |
| `multi_b.txt` | `"four\nfive six\n"` | 2 | 3 | 14 |
| `many.txt` | `"alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima\n"` | 1 | 12 | 73 |
| `empty.txt` | `""` | 0 | 0 | 0 |

Frequency arithmetic for `CLI-005`: `simple.txt` tokens after case-fold and punctuation stripping are `alpha`, `beta`, `gamma`, `beta`; counts are `beta` 2, `alpha` 1, `gamma` 1.

Frequency arithmetic for `CLI-010`: `mixed.txt` yields `the` 4, `beta` 2, `alpha` 1; `ties.txt` yields `alpha` 2, `beta` 1, `gamma` 1. Joined counts are `the` 4, `alpha` 3, `beta` 3, `gamma` 1, ordered by count descending then word ascending. Count arithmetic: lines `2 + 2 = 4`, words `7 + 4 = 11`, chars `35 + 23 = 58`.

## Rows

| Id | Function | Input (literal) | Expected (literal) | Source |
|---|---|---|---|---|
| CLI-001 | `main` | `main([])`; stdin text `"one two three\n"` | Returns 0; stdout `"       1        3       14 -\n"` | `sequence.md` CLI contract (no file means standard input, named `-`); `conventions.md` Output formats |
| CLI-002 | `main` | `main(["simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"` | `sequence.md` CLI contract; fixture `simple.txt` |
| CLI-003 | `main` | `main(["multi_a.txt", "multi_b.txt"])` | Returns 0; stdout `"       1        3       14 multi_a.txt\n       2        3       14 multi_b.txt\n       3        6       28 total\n"` | `sequence.md` CLI contract; `conventions.md` Output formats (total row follows when more than one input); fixtures `multi_a.txt`, `multi_b.txt` |
| CLI-004 | `main` | `main(["simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"`; `"total"` not in stdout | `conventions.md` Output formats (total row only when more than one input) |
| CLI-005 | `main` | `main(["--top", "simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n\n       2 beta\n       1 alpha\n       1 gamma\n"` | `sequence.md` CLI contract (bare `--top` uses 10; smaller vocabulary prints every word) |
| CLI-006 | `main` | `main(["--top", "2", "mixed.txt"])` | Returns 0; stdout `"       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n"` | `sequence.md` CLI contract (`--top N`); fixture `mixed.txt` |
| CLI-007 | `main` | `main(["--top", "mixed.txt"])` | Returns 0; stdout `"       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n       1 alpha\n"` | `sequence.md` CLI contract (bare `--top` leaves the token for normal parsing) |
| CLI-008 | `main` | `main(["--top=2", "mixed.txt"])`, then `main(["--top", "2", "mixed.txt"])` | Each returns 0; both stdouts equal `"       2        7       35 mixed.txt\n\n       4 the\n       2 beta\n"` | `sequence.md` CLI contract (`--top=5` and `--top 5` both use 5) |
| CLI-009 | `main` | `main(["--top", "0", "simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"`; `"\n\n"` not in stdout | `sequence.md` CLI contract (N ≤ 0 yields no frequency rows); `conventions.md` Output formats (block omitted when it has no rows) |
| CLI-010 | `main` | `main(["--top", "mixed.txt", "ties.txt"])` | Returns 0; stdout `"       2        7       35 mixed.txt\n       2        4       23 ties.txt\n       4       11       58 total\n\n       4 the\n       3 alpha\n       3 beta\n       1 gamma\n"` | `sequence.md` CLI contract (all texts joined, ranked across inputs); arithmetic above |
| CLI-011 | `main` | `main(["--version"])` | Returns 0; stdout `"tally 0.1.0\n"` | `conventions.md` Configuration (`tally <version>`); `src/tally/__init__.py` (`0.1.0`) |
| CLI-012 | `main` | `main(["--version", "simple.txt"])` | Returns 0; stdout `"tally 0.1.0\n"` | `sequence.md` CLI contract (`--version` exits 0 without reading input) |
| CLI-013 | `main` | `main(["empty.txt"])` | Returns 0; stdout `"       0        0        0 empty.txt\n"` | `sequence.md` Counting contract (empty text has 0 lines); fixture `empty.txt` |
| CLI-014 | `main` | `main(["simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"`; stderr `""` | `sequence.md` CLI contract (success returns 0 and prints nothing to stderr); `conventions.md` Output formats |
| CLI-015 | `main` | `main(["--top", "many.txt"])` | Returns 0; stdout `"       1       12       73 many.txt\n\n       1 alpha\n       1 bravo\n       1 charlie\n       1 delta\n       1 echo\n       1 foxtrot\n       1 golf\n       1 hotel\n       1 india\n       1 juliet\n"` | `sequence.md` CLI contract (bare `--top` uses 10); fixture `many.txt` (12 distinct words, so exactly 10 rows appear) |
