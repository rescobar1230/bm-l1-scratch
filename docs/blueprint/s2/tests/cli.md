# Test table: cli (`CLI-001`..`CLI-036`)

Module: `tally.cli` (`main`). Tests: `tests/acceptance/test_cli.py`. Stories 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12.

Every row calls `main([...])` in process. Output is read with pytest's `capsys`, standard output and standard error alike (`capsys.readouterr().out` and `.err`); the standard-input rows patch `sys.stdin` with `io.TextIOWrapper(io.BytesIO(<bytes>), encoding="utf-8")`. File rows `monkeypatch.chdir(FIXTURES_DIR)` first, where `FIXTURES_DIR` is imported with `from conftest import FIXTURES_DIR` (`conventions.md` Tests), and pass the fixture name exactly as shown, so the name printed in the row is the literal fixture name. `missing.txt`, `missing_a.txt`, and `missing_b.txt` do not exist in `FIXTURES_DIR`. `CLI-020` creates its file under pytest's `tmp_path` instead. No row provokes a write failure; `ACC-011`, `ACC-012`, and `ACC-024` own that.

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
| `crlf.txt` | `"a b\r\nc\r\n"` (bytes `a b\r\nc\r\n`) | 2 | 3 | 8 |
| `invalid_utf8.txt` | bytes `b"caf\xe9 ok\n"` (`\xe9` is not valid UTF-8; never decoded) | — | — | — |
| `unicode.txt` | `"café ☕\nnaïve\n"` (bytes `caf\xc3\xa9 \xe2\x98\x95\nna\xc3\xafve\n`) | 2 | 3 | 13 |

Frequency arithmetic for `CLI-005`: `simple.txt` tokens after case-fold and punctuation stripping are `alpha`, `beta`, `gamma`, `beta`; counts are `beta` 2, `alpha` 1, `gamma` 1.

Frequency arithmetic for `CLI-010`: `mixed.txt` yields `the` 4, `beta` 2, `alpha` 1; `ties.txt` yields `alpha` 2, `beta` 1, `gamma` 1. Joined counts are `the` 4, `alpha` 3, `beta` 3, `gamma` 1, ordered by count descending then word ascending. Count arithmetic: lines `2 + 2 = 4`, words `7 + 4 = 11`, chars `35 + 23 = 58`.

Count arithmetic for `crlf.txt` (`CLI-032`), from `sequence.md` Counting contract in Slice 1: two `\n` characters give 2 lines; `\r` is whitespace, so the non-whitespace runs are `a`, `b`, `c`, 3 words; the 8 code points are `a`, ` `, `b`, `\r`, `\n`, `c`, `\r`, `\n`, 8 chars.

Count arithmetic for `unicode.txt` (`CLI-033`): two `\n` give 2 lines; runs `café`, `☕`, `naïve` give 3 words; code points `c a f é ␠ ☕ \n n a ï v e \n` give 13 chars.

Frequency arithmetic for `CLI-033`: `unicode.txt` tokens are `café`, `☕` (category `So`, not stripped), `naïve`, each count 1; code-point order puts `café` (U+0063 first) before `naïve` (U+006E) before `☕` (U+2615).

Total arithmetic for `CLI-016`: readable inputs `simple.txt` and `multi_a.txt` only; lines `2 + 1 = 3`, words `4 + 3 = 7`, chars `24 + 14 = 38`. `CLI-019`, `CLI-027`, and `CLI-035` total over `simple.txt` alone (`2 4 24`); `CLI-034` totals over no readable input (`0 0 0`).

Frequency arithmetic for `CLI-035`: only the readable `simple.txt` text is joined, so the table equals `CLI-005`'s: `beta` 2, `alpha` 1, `gamma` 1.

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
| CLI-016 | `main` | `main(["simple.txt", "missing.txt", "multi_a.txt"])` | Returns 1; stdout `"       2        4       24 simple.txt\n       1        3       14 multi_a.txt\n       3        7       38 total\n"`; stderr `"tally: missing.txt: No such file or directory\n"` | `sequence.md` CLI contract (failed input skipped, others counted; total sums readable inputs when more than one file operand); `conventions.md` I/O policy (`OSError.strerror`); total arithmetic above |
| CLI-017 | `main` | `main(["missing.txt"])` | Returns 1; stdout `""`; stderr `"tally: missing.txt: No such file or directory\n"` | `sequence.md` CLI contract; `sequence.md` Rendering contract in Slice 1 (no rows and no total render `""`); `conventions.md` I/O policy |
| CLI-018 | `main` | `main(["."])` | Returns 1; stdout `""`; stderr `"tally: .: Is a directory\n"` | `conventions.md` I/O policy (`Is a directory` example); `sequence.md` CLI contract |
| CLI-019 | `main` | `main(["simple.txt", "invalid_utf8.txt"])` | Returns 1; stdout `"       2        4       24 simple.txt\n       2        4       24 total\n"`; stderr `"tally: invalid_utf8.txt: Invalid UTF-8\n"` | `conventions.md` I/O policy (undecodable input, none of its text counted); `sequence.md` CLI contract (total sums readable inputs only); fixture `invalid_utf8.txt` |
| CLI-020 | `main` | Skip when `os.geteuid() == 0`. `locked = tmp_path / "locked.txt"`; `locked.write_text("one\n", encoding="utf-8")`; `locked.chmod(0o000)`; `main([str(locked)])` | Returns 1; stdout `""`; stderr `f"tally: {locked}: Permission denied\n"` | `conventions.md` I/O policy (`Permission denied` example; name is the operand as given); `conventions.md` Tests (special-permission file under `tmp_path`); `sequence.md` CLI seam row |
| CLI-021 | `main` | `main([])`; stdin bytes `b"caf\xe9 ok\n"` | Returns 1; stdout `""`; stderr `"tally: -: Invalid UTF-8\n"` | `conventions.md` I/O policy (stdin decoded as UTF-8; undecodable input; name `-`); `sequence.md` CLI contract |
| CLI-022 | `main` | `main(["--json", "simple.txt"])` | Returns 0; stdout `"{\"files\": [{\"name\": \"simple.txt\", \"lines\": 2, \"words\": 4, \"chars\": 24}]}\n"`; stderr `""` | `sequence.md` Rendering contract (`render_json`) and CLI contract (`top` is `None` without `--top`; one operand, no total); `conventions.md` Output formats (JSON) |
| CLI-023 | `main` | `main(["--json", "multi_a.txt", "multi_b.txt"])` | Returns 0; stdout `"{\"files\": [{\"name\": \"multi_a.txt\", \"lines\": 1, \"words\": 3, \"chars\": 14}, {\"name\": \"multi_b.txt\", \"lines\": 2, \"words\": 3, \"chars\": 14}], \"total\": {\"lines\": 3, \"words\": 6, \"chars\": 28}}\n"`; stderr `""` | `sequence.md` Rendering and CLI contracts; `conventions.md` Output formats (JSON `total` under the plain total rule); arithmetic as `CLI-003` |
| CLI-024 | `main` | `main(["--json", "--top", "2", "mixed.txt"])` | Returns 0; stdout `"{\"files\": [{\"name\": \"mixed.txt\", \"lines\": 2, \"words\": 7, \"chars\": 35}], \"top\": [{\"word\": \"the\", \"count\": 4}, {\"word\": \"beta\", \"count\": 2}]}\n"`; stderr `""` | `sequence.md` CLI contract (`top_words(...)` with `--top`); frequencies as `CLI-006` |
| CLI-025 | `main` | `main(["--json", "--top", "0", "simple.txt"])` | Returns 0; stdout `"{\"files\": [{\"name\": \"simple.txt\", \"lines\": 2, \"words\": 4, \"chars\": 24}], \"top\": []}\n"`; stderr `""` | `conventions.md` Output formats (`top` present exactly when `--top` is given, empty list when it has no rows); `sequence.md` Frequency contract in Slice 1 (`limit` ≤ 0 returns `[]`) |
| CLI-026 | `main` | `main(["--json"])`; stdin bytes `b"one two three\n"` | Returns 0; stdout `"{\"files\": [{\"name\": \"-\", \"lines\": 1, \"words\": 3, \"chars\": 14}]}\n"`; stderr `""` | `sequence.md` CLI contract (standard input named `-`; no file operand, no total); `conventions.md` Output formats (JSON) |
| CLI-027 | `main` | `main(["--json", "simple.txt", "missing.txt"])` | Returns 1; stdout `"{\"files\": [{\"name\": \"simple.txt\", \"lines\": 2, \"words\": 4, \"chars\": 24}], \"total\": {\"lines\": 2, \"words\": 4, \"chars\": 24}}\n"`; stderr `"tally: missing.txt: No such file or directory\n"` | `sequence.md` CLI contract (two file operands pass `total`, summing readable inputs only; read failure never suppresses output); `conventions.md` I/O policy |
| CLI-028 | `main` | `main(["--json", "--version"])` | Returns 0; stdout `"tally 0.1.0\n"`; stderr `""` | `sequence.md` CLI contract (`--version` prints the plain line with or without `--json`); `conventions.md` Configuration |
| CLI-029 | `main` | `main(["--top", "-1", "simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"`; stderr `""` | `sequence.md` CLI contract in Slice 1 (integer token after `--top` consumed as N; N ≤ 0 yields no frequency rows); `conventions.md` Output formats (block omitted when it has no rows) |
| CLI-030 | `main` | `main(["--", "simple.txt"])` | Returns 0; stdout `"       2        4       24 simple.txt\n"`; stderr `""` | `sequence.md` CLI seam row (`CLI-030`); fixture `simple.txt` |
| CLI-031 | `main` | `main(["--", "--top"])` | Returns 1; stdout `""`; stderr `"tally: --top: No such file or directory\n"` | `sequence.md` CLI seam row (`--top` after `--` is a file name); `conventions.md` I/O policy |
| CLI-032 | `main` | `main(["crlf.txt"])` | Returns 0; stdout `"       2        3        8 crlf.txt\n"`; stderr `""` | `sequence.md` Counting contract in Slice 1; fixture `crlf.txt`; arithmetic above |
| CLI-033 | `main` | `main(["--json", "--top", "unicode.txt"])` | Returns 0; stdout `"{\"files\": [{\"name\": \"unicode.txt\", \"lines\": 2, \"words\": 3, \"chars\": 13}], \"top\": [{\"word\": \"café\", \"count\": 1}, {\"word\": \"naïve\", \"count\": 1}, {\"word\": \"☕\", \"count\": 1}]}\n"`; stderr `""` | `conventions.md` Output formats (non-ASCII written as UTF-8, not `\u` escapes); `sequence.md` CLI contract in Slice 1 (bare `--top` uses 10); fixture `unicode.txt`; arithmetic above |
| CLI-034 | `main` | `main(["missing_a.txt", "missing_b.txt"])` | Returns 1; stdout `"       0        0        0 total\n"`; stderr `"tally: missing_a.txt: No such file or directory\ntally: missing_b.txt: No such file or directory\n"` | `conventions.md` I/O policy (error lines in argument order); `sequence.md` CLI contract (two file operands pass `total`, summing no readable input); `tests/rendering.md` (`RND-017`) |
| CLI-035 | `main` | `main(["--top", "simple.txt", "missing.txt"])` | Returns 1; stdout `"       2        4       24 simple.txt\n       2        4       24 total\n\n       2 beta\n       1 alpha\n       1 gamma\n"`; stderr `"tally: missing.txt: No such file or directory\n"` | `sequence.md` CLI contract (frequency table joins readable inputs only; total sums readable inputs); arithmetic above |
| CLI-036 | `main` | `main(["--bogus"])` inside `pytest.raises(SystemExit)` | Raises `SystemExit` with `code == 2`; stdout `""`; stderr ends with `"tally: error: unrecognized arguments: --bogus\n"` (the usage line before it is argparse's and is not pinned) | `conventions.md` I/O policy (argparse usage errors keep argparse's status 2) |
