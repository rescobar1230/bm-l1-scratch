# Construction sequence

## Units

| Unit | Title | Owns | Blocked by |
| --- | --- | --- | --- |
| 01 | Foundation | changed stubs, pinned-materials change, `scripts/check_interfaces.py`, new fixtures, new failing tests, shared test helpers | none |
| 02 | Rendering module | `src/tally/rendering.py` | 01 |
| 03 | Assembly: CLI | `src/tally/cli.py` | 02 |
| 04 | CLI non-UTF-8 operand names on stdout | `src/tally/cli.py` | none (Amendment Unit; 01–03 merged) |

The Units run strictly in order: 01, then 02, then 03. Unit 03 composes the JSON output through `render_json`, so it waits for Unit 02.

Unit 04 is the 2026-12-05 Amendment Unit for Blocking question #15; it runs after 01–03 and changes only `src/tally/cli.py`.

`src/tally/counting.py`, `src/tally/frequency.py`, and `src/tally/errors.py` are unchanged in this Slice and have no owner.

## Seams

Two seams change in this Slice. Each row names the stub files, the test table, the Prior art Sheet, the row-id range, and the stories it covers. Every earlier row (`CNT-001`–`CNT-008`, `FRQ-001`–`FRQ-012`, `RND-001`–`RND-008`, `CLI-001`–`CLI-015`, `ACC-001`–`ACC-012`) is carried over unchanged and stays green. The 2026-12-05 Amendment keeps the seams and adds stdout name handling to the cli seam, pinned by `ACC-027` and `ACC-028`.

| Seam | Interfaces | Tests | Prior art | New row ids | Stories |
| --- | --- | --- | --- | --- | --- |
| rendering | `interfaces/rendering.py` (changed) | `tests/rendering.md` | `prior-art/rendering.md` | `RND-009`–`RND-017` | 11 (`RND-009`–`RND-016`), 5 (`RND-017`) |
| cli | `interfaces/cli.py` (changed) | `tests/cli.md` | `prior-art/cli.md` | `CLI-016`–`CLI-037` | 6, 11 |
| cli (Amendment 2026-12-05) | `interfaces/cli.py` (unchanged) | `tests/acceptance.md` | `prior-art/cli.md` | `ACC-027`–`ACC-029` | 5 (`ACC-027`), 11 (`ACC-028`, `ACC-029`) |

Unchanged stubs, copied verbatim from `docs/blueprint/s1/interfaces/`: `counting.py`, `frequency.py`, `errors.py`. Unchanged Prior art Sheets, copied verbatim from `docs/blueprint/s1/prior-art/`: `counting.md`, `frequency.md`. Unchanged test tables: `counting.md`, `frequency.md`.

### Rendering seam row

- Rows `RND-009`–`RND-017`, appended to `tests/rendering.md` after `RND-008`. Every input is literal; no fixture is read.
- Behaviours, one row each, in this order:
  - `RND-009`: `render_json`, one row, no total, no top.
  - `RND-010`: `render_json`, two rows and a total.
  - `RND-011`: `render_json`, top list with two pairs.
  - `RND-012`: `render_json`, top given as an empty list (the `top` key is present with `[]`).
  - `RND-013`: `render_json`, no rows, no total, no top.
  - `RND-014`: `render_json`, no rows with a non-`None` total of zeros.
  - `RND-015`: `render_json`, a non-ASCII name and word, written unescaped.
  - `RND-016`: `render_json`, a name holding a double quote and a backslash, escaped by JSON rules.
  - `RND-017`: `render_counts`, no rows with a non-`None` total of zeros (the plain-text total row alone).
- Imports: `Counts` from `tally.counting`.
- Authors no fixture.
- Draft-scaffold targets: `src/tally/rendering.py`, `tests/test_rendering.py`.

### CLI seam row

- Rows `CLI-016`–`CLI-037`, appended to `tests/cli.md` after `CLI-015`. Every row calls `main([...])` in process.
- Behaviours, one row each, in this order:
  - `CLI-016`: `simple.txt missing.txt multi_a.txt`: rows for the two readable files, a total over them, one error line, returns 1.
  - `CLI-017`: one missing file only: empty stdout, one error line, returns 1.
  - `CLI-018`: a directory operand (`.`): error line with the directory reason, returns 1.
  - `CLI-019`: `simple.txt invalid_utf8.txt`: the simple row, a total, the undecodable error line, returns 1.
  - `CLI-020`: a file with mode `000` under `tmp_path`, passed by absolute path: the permission error line, returns 1; skipped when the effective uid is 0.
  - `CLI-021`: standard input holding invalid UTF-8: empty stdout, error line named `-`, returns 1.
  - `CLI-022`: `--json simple.txt`.
  - `CLI-023`: `--json multi_a.txt multi_b.txt` (with total).
  - `CLI-024`: `--json --top 2 mixed.txt`.
  - `CLI-025`: `--json --top 0 simple.txt` (`top` is `[]`).
  - `CLI-026`: `--json` on standard input (name `-`).
  - `CLI-027`: `--json simple.txt missing.txt`: JSON for the readable file plus a total, one error line, returns 1.
  - `CLI-028`: `--json --version`: the plain version line.
  - `CLI-029`: `--top -1 simple.txt`: no frequency rows.
  - `CLI-030`: `-- simple.txt`: the normal row.
  - `CLI-031`: `-- --top`: `--top` read as a file name, missing-file error, returns 1.
  - `CLI-032`: `crlf.txt`: the CRLF counts.
  - `CLI-033`: `--json --top unicode.txt`: non-ASCII words unescaped in stdout.
  - `CLI-034`: `missing_a.txt missing_b.txt`: two error lines in argument order, stdout is the zero total row only, returns 1.
  - `CLI-035`: `--top simple.txt missing.txt`: frequency table built from the readable file only, returns 1.
  - `CLI-036`: `--bogus`: argparse usage error, `SystemExit` with status 2.
  - `CLI-037`: `--json` error compositions, each returning 1: closed standard input (`{"files": []}`, `Bad file descriptor`); two failing operands (`total` of zeros); `--json --top x`, where bare `--top` leaves the non-integer `x` a file operand (`top` is `[]`).
- Fixtures it may read: every `tests/fixtures/*.txt` file in `materials.md`. `missing.txt`, `missing_a.txt`, and `missing_b.txt` must not exist.
- Imports: `main` from `tally.cli`; `FIXTURES_DIR` from `conftest`.
- Authors no fixture: `crlf.txt` and `invalid_utf8.txt` are authored by the Manager under `docs/blueprint/s2/fixtures/`.
- Draft-scaffold targets: `src/tally/cli.py`, `tests/acceptance/test_cli.py`.
- Amendment (2026-12-05): the cli seam also owns stdout name handling, pinned by acceptance rows `ACC-027` (plain) and `ACC-028` (`--json`); Unit 04's draft-scaffold targets are `src/tally/cli.py` and `tests/acceptance/test_acceptance.py`.
- Amendment (2026-12-05, #16): three JSON error compositions join the cli seam: closed standard input, two failing operands, and a bare `--top` whose non-integer token becomes a file operand. `CLI-037` pins them in process and `ACC-029` end to end; expected values are the observed outputs.

### Shared surface (the stubs implement exactly this)

Unchanged from Slice 1: `Counts`, `count_text`, `word_frequencies`, `top_words`, `render_counts`, `render_frequencies`, `TallyError`, `OutputError`, and `main`'s signature. New in this Slice:

```python
# rendering.py
def render_json(
    rows: Sequence[tuple[str, Counts]],
    total: Counts | None,
    top: Sequence[tuple[str, int]] | None,
) -> str: ...
```

The cli seam imports `render_json` from `tally.rendering` in addition to its Slice 1 imports.

### Counting and frequency contracts

Unchanged from Slice 1 (`docs/blueprint/s1/sequence.md`).

### Rendering contract

- `render_counts` and `render_frequencies` are unchanged.
- `render_json` returns `json.dumps(document, ensure_ascii=False) + "\n"`, with default separators, on one line. `document` holds, in this key order: `files`, a list with one `{"name", "lines", "words", "chars"}` object per row in row order; `total`, a `{"lines", "words", "chars"}` object, only when `total` is not `None`; `top`, a list of `{"word", "count"}` objects in pair order, only when `top` is not `None`.

### CLI contract

- `main` parses `[--top [N]] [--json] [--version] [file ...]`. Every Slice 1 rule holds, except where this list changes it.
- Each input is read in argument order. An input that cannot be read or decoded is reported on stderr as `tally: <name>: <reason>` at once and skipped; the other inputs are still read and counted. `<name>` is the operand as given, or `-` for standard input. `<reason>` is fixed in `conventions.md` I/O policy.
- A readable input whose operand name is not valid UTF-8 (it arrived with surrogate escapes) keeps its row. Plain output echoes the operand's original bytes: the composed text is written with `errors="surrogateescape"`, equivalently `os.fsencode(name)` written to `sys.stdout.buffer`. JSON `name` replaces each undecodable byte with one U+FFFD: `"".join("\ufffd" if "\udc80" <= char <= "\udcff" else char for char in name)` before the row enters `render_json` (each surrogateescape code point U+DC80–U+DCFF is one undecodable byte; `bytes.decode(..., "replace")` is not used because it collapses a multi-byte invalid sequence into a single U+FFFD). Acceptance rows `ACC-027` (story 5) and `ACC-028` (story 11) pin both.
- The `total` slot is passed when more than one file operand is given, and sums the readable inputs only.
- The frequency table joins the readable inputs' texts with `"\n"`.
- Without `--json`, the output is composed as in Slice 1. With `--json`, the output is `render_json(rows, total, top)`, where `top` is `None` without `--top` and `top_words(...)` with it.
- `--version` prints the plain version line, with or without `--json`.
- Exit status: 1 when any input failed or the output could not be written; otherwise 0. A read failure never suppresses the output for the readable inputs.
- Write failure is unchanged from Slice 1.
