# Acceptance tests

Every row runs the installed `tally` console script from `tests/fixtures` with `LC_ALL=C.UTF-8`; the shared `run_cli` fixture runs the passing rows. A test function is named `test_acc_<id>_<short description>`.

Rows `ACC-011`, `ACC-012`, `ACC-014`, `ACC-017`, `ACC-018`, `ACC-022`, `ACC-023`, `ACC-024`, `ACC-025`, `ACC-026`, `ACC-027`, `ACC-028`, and `ACC-029` need a special descriptor, byte-level stdin or stdout, a file under `tmp_path`, a bytes argument, or an extra environment variable; they build their own `subprocess.run` call with `cwd=FIXTURES_DIR` and `env=tally_environment(...)` from `conftest` (`conventions.md` Tests). The other rows use `run_cli`.

`missing.txt`, `café.txt`, and the file named by the bytes `b"\xff.txt"` do not exist in `tests/fixtures/`. Fixture counts are in `tests/cli.md` Fixture literals. Rows `ACC-027` and `ACC-028` create a readable file with that name under pytest `tmp_path`; it is not a fixture.

## ACC-001 — story 1: line count for one file

Command: `tally simple.txt`

Stdout:

```text
       2        4       24 simple.txt
```

Stderr: empty. Exit: 0.

## ACC-002 — story 2: word count for one file

Command: `tally mixed.txt`

Stdout:

```text
       2        7       35 mixed.txt
```

Stderr: empty. Exit: 0.

## ACC-003 — story 3: character count for non-ASCII text

Command: `tally unicode.txt`

Stdout:

```text
       2        3       13 unicode.txt
```

Stderr: empty. Exit: 0. The count is code points, not bytes (the file is 17 bytes).

## ACC-004 — story 4: standard input with no file arguments

Command: `tally` with stdin `one two three\n`

Stdout:

```text
       1        3       14 -
```

Stderr: empty. Exit: 0.

## ACC-005 — story 5: one row per file and a total row

Command: `tally multi_a.txt multi_b.txt`

Stdout:

```text
       1        3       14 multi_a.txt
       2        3       14 multi_b.txt
       3        6       28 total
```

Stderr: empty. Exit: 0.

## ACC-006 — story 7: `--top N` frequency table

Command: `tally --top 2 mixed.txt`

Stdout:

```text
       2        7       35 mixed.txt

       4 the
       2 beta
```

Stderr: empty. Exit: 0.

## ACC-007 — story 8: case-insensitive frequency with punctuation ignored

Command: `tally --top 3 mixed.txt`

Stdout:

```text
       2        7       35 mixed.txt

       4 the
       2 beta
       1 alpha
```

Stderr: empty. Exit: 0. `The`, `the,`, `THE.`, and `the` all count as `the`.

## ACC-008 — story 9: ties broken alphabetically

Command: `tally --top 3 ties.txt`

Stdout:

```text
       2        4       23 ties.txt

       2 alpha
       1 beta
       1 gamma
```

Stderr: empty. Exit: 0.

## ACC-009 — story 10: `--top` with no explicit N defaults to 10

Command: `tally --top many.txt`

Stdout:

```text
       1       12       73 many.txt

       1 alpha
       1 bravo
       1 charlie
       1 delta
       1 echo
       1 foxtrot
       1 golf
       1 hotel
       1 india
       1 juliet
```

Stderr: empty. Exit: 0. `many.txt` is still read as a file argument, and its 12 distinct words prove the default cap of 10.

## ACC-010 — story 12: `--version`

Command: `tally --version`

Stdout:

```text
tally 0.1.0
```

Stderr: empty. Exit: 0.

## ACC-011 — conventions: closed-pipe write failure

Steps: create a pipe, close its read end, and start `tally simple.txt` with the pipe's write end as stdout and `LC_ALL=C.UTF-8` in the environment.

Stderr:

```text
tally: cannot write output
```

Exit: 1. No traceback appears on stderr.

## ACC-012 — conventions: full-disk write failure

Steps: open `/dev/full` for writing and start `tally simple.txt` with it as stdout and `LC_ALL=C.UTF-8` in the environment.

Stderr:

```text
tally: cannot write output
```

Exit: 1. No traceback appears on stderr.

## ACC-013 — story 6: a missing file among readable files

Command: `tally simple.txt missing.txt multi_a.txt`

Stdout:

```text
       2        4       24 simple.txt
       1        3       14 multi_a.txt
       3        7       38 total
```

Stderr:

```text
tally: missing.txt: No such file or directory
```

Exit: 1. Total arithmetic: lines `2 + 1`, words `4 + 3`, chars `24 + 14`; the missing file adds nothing (`conventions.md` Output formats, I/O policy).

## ACC-014 — story 6: an unreadable file

Steps: create `<tmp_path>/locked.txt` holding `a\n`, set its mode to `0o000`, and run `tally <tmp_path>/locked.txt` with the absolute path as the operand. Skip the row when the effective uid is 0 (root can read the file).

Stdout: empty.

Stderr:

```text
tally: <tmp_path>/locked.txt: Permission denied
```

`<tmp_path>/locked.txt` is the operand exactly as passed. Exit: 1.

## ACC-015 — story 6: an undecodable file is an error for that file

Command: `tally invalid_utf8.txt simple.txt`

Stdout:

```text
       2        4       24 simple.txt
       2        4       24 total
```

Stderr:

```text
tally: invalid_utf8.txt: Invalid UTF-8
```

Exit: 1. Two file operands are given, so the `total` row is printed; it sums the readable `simple.txt` only (Spec Implementation Decisions: an undecodable file is an error under story 6).

## ACC-016 — story 6: a directory operand

Command: `tally .`

Stdout: empty.

Stderr:

```text
tally: .: Is a directory
```

Exit: 1.

## ACC-017 — story 6: undecodable standard input

Steps: run `tally` with no arguments and the bytes `b"\xff\n"` on standard input.

Stdout: empty.

Stderr:

```text
tally: -: Invalid UTF-8
```

Exit: 1.

## ACC-018 — story 6: closed standard input

Steps: start `tally` with no arguments and file descriptor 0 closed (for example `subprocess.run(["/bin/sh", "-c", 'exec "$0" 0<&-', str(TALLY_SCRIPT)], ...)`).

Stdout: empty.

Stderr:

```text
tally: -: Bad file descriptor
```

Exit: 1. No traceback appears on stderr.

## ACC-019 — story 11: `--json` for one file

Command: `tally --json simple.txt`

Stdout:

```text
{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}]}
```

Stderr: empty. Exit: 0. No `total` key with one file operand; no `top` key without `--top`.

## ACC-020 — story 11: `--json` with `--top` and a total

Command: `tally --json --top 2 mixed.txt ties.txt`

Stdout:

```text
{"files": [{"name": "mixed.txt", "lines": 2, "words": 7, "chars": 35}, {"name": "ties.txt", "lines": 2, "words": 4, "chars": 23}], "total": {"lines": 4, "words": 11, "chars": 58}, "top": [{"word": "the", "count": 4}, {"word": "alpha", "count": 3}]}
```

Stderr: empty. Exit: 0. Frequency arithmetic as `CLI-010` in `tests/cli.md`: `the` 4, `alpha` 3, `beta` 3, `gamma` 1; `--top 2` keeps `the` and `alpha` (tie with `beta` broken alphabetically).

## ACC-021 — stories 6 and 11: `--json` with a missing file

Command: `tally --json simple.txt missing.txt`

Stdout:

```text
{"files": [{"name": "simple.txt", "lines": 2, "words": 4, "chars": 24}], "total": {"lines": 2, "words": 4, "chars": 24}}
```

Stderr:

```text
tally: missing.txt: No such file or directory
```

Exit: 1. Stdout stays one valid JSON object; the error goes to stderr only.

## ACC-022 — story 11: `--json` writes UTF-8 whatever the locale says

Steps: run `tally --json --top unicode.txt` with `PYTHONIOENCODING=ascii` added to the environment (`tally_environment(PYTHONIOENCODING="ascii")`), capturing stdout as bytes and decoding it as UTF-8.

Stdout (decoded):

```text
{"files": [{"name": "unicode.txt", "lines": 2, "words": 3, "chars": 13}], "top": [{"word": "café", "count": 1}, {"word": "naïve", "count": 1}, {"word": "☕", "count": 1}]}
```

Stderr: empty. Exit: 0. `unicode.txt` is `café ☕\nnaïve\n`; its three tokens each occur once and sort by code point (`c` < `n` < U+2615). `☕` is category `So`, not punctuation, so it is kept (`docs/blueprint/s1/sequence.md` Frequency contract).

## ACC-023 — story 6: a non-ASCII missing path under an ASCII locale setting

Steps: run `tally café.txt` with `PYTHONIOENCODING=ascii` added to the environment, capturing stderr as bytes and decoding it as UTF-8.

Stdout: empty.

Stderr (decoded):

```text
tally: café.txt: No such file or directory
```

Exit: 1. No traceback appears on stderr (`conventions.md` I/O policy: stderr is UTF-8 regardless of locale).

## ACC-024 — conventions: closed standard output

Steps: start `tally simple.txt` with file descriptor 1 closed (for example `subprocess.run(["/bin/sh", "-c", 'exec "$0" simple.txt 1>&-', str(TALLY_SCRIPT)], ...)`), capturing stderr.

Stderr:

```text
tally: cannot write output
```

Exit: 1. No traceback appears on stderr.

## ACC-025 — story 6: a missing path that is not valid UTF-8

Steps: run the console script with the single argument `b"\xff.txt"` (passed as bytes), capturing stderr as bytes.

Stdout: empty.

Stderr (bytes): `b"tally: \xff.txt: No such file or directory\n"`

Exit: 1. The operand is echoed as its original bytes, and no traceback appears (`conventions.md` I/O policy).

## ACC-026 — story 6: closed standard error

Steps: start `tally missing.txt` with file descriptor 2 closed (for example `subprocess.run(["/bin/sh", "-c", 'exec "$0" missing.txt 2>&-', str(TALLY_SCRIPT)], ...)`), capturing stdout.

Stdout: empty.

Exit: 1 (`conventions.md` I/O policy: a failure writing to stderr is ignored; the read failure still sets exit 1).

## ACC-027 — story 5: a readable file whose name is not valid UTF-8, plain output (Amendment 2026-12-05, #15)

Steps: create the file `<tmp_path>/\xff.txt` holding `hi there\n` (path bytes `os.fsencode(tmp_path) + b"/\xff.txt"`), then run the console script with that path bytes as its single argument, capturing stdout as bytes.

Stdout (bytes): `b"       1        2        9 " + <operand bytes> + b"\n"`

Stderr: empty. Exit: 0. The plain row echoes the operand's original bytes (`conventions.md` I/O policy), so the readable row is not lost.

## ACC-028 — story 11: a readable file whose name is not valid UTF-8, `--json` (Amendment 2026-12-05, #15)

Steps: create the same `<tmp_path>/\xff.txt` file holding `hi there\n`, then run `tally --json <operand>` with the path bytes as the argument, capturing stdout as bytes and decoding it as UTF-8.

Stdout (decoded), where `<tmp_path>` is the pytest directory path and `�` is U+FFFD:

```text
{"files": [{"name": "<tmp_path>/�.txt", "lines": 1, "words": 2, "chars": 9}]}
```

Stderr: empty. Exit: 0. Each undecodable byte of the name maps to exactly one U+FFFD: here `\xff` is the only undecodable byte, so the name ends `\ufffd.txt` (Amendment 2026-12-05, Blocking question #15). One operand means no `total` key (`conventions.md` Output formats).

## ACC-029 — story 11: `--json` when every operand fails or standard input is closed (Amendment 2026-12-05, #16)

Commands, both from `tests/fixtures`: `tally --json missing_a.txt missing_b.txt`; then `tally --json` with file descriptor 0 closed (for example `subprocess.run(["/bin/sh", "-c", 'exec "$0" --json 0<&-', str(TALLY_SCRIPT)], ...)`).

First command — stdout:

```text
{"files": [], "total": {"lines": 0, "words": 0, "chars": 0}}
```

Stderr:

```text
tally: missing_a.txt: No such file or directory
tally: missing_b.txt: No such file or directory
```

Exit: 1. Two file operands pass `total`, and it sums no readable input, so every count is zero (`conventions.md` Output formats).

Second command — stdout:

```text
{"files": []}
```

Stderr:

```text
tally: -: Bad file descriptor
```

Exit: 1. No file operand means no `total` key and standard input named `-` (`conventions.md` I/O policy).
