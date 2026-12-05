# Acceptance tests

Every row runs the installed `tally` console script from `tests/fixtures` with `LC_ALL=C.UTF-8`; the shared `run_cli` fixture runs the passing rows. A test function is named `test_acc_<id>_<short description>`.

Rows `ACC-011` and `ACC-012` provoke a write failure; they build their own `subprocess.run` call.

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
