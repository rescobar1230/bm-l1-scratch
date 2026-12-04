# Slice plan: tally

Spec: [issue #1: Spec: tally, a text statistics CLI](https://github.com/rescobar1230/bm-l1-scratch/issues/1).

Active stories: 12. Superseded stories: none. Slices: 2 (⌈12 ÷ 10⌉).

Mode: greenfield. `main` holds no application code (`506344f`).

## Modules

The Spec names four modules. `errors` is added to hold the exception classes the conventions require.

| Module | Path | Slice 1 | Slice 2 |
| --- | --- | --- | --- |
| counting | `src/tally/counting.py` | added | unchanged |
| frequency | `src/tally/frequency.py` | added | unchanged |
| rendering | `src/tally/rendering.py` | added (plain text) | changed (JSON) |
| cli | `src/tally/cli.py` | added (argument parsing, reading, plain output) | changed (per-file errors, exit status, `--json`) |
| errors | `src/tally/errors.py` | added | unchanged |

## Story map

| Story | Behaviour | Modules touched | Slice |
| --- | --- | --- | --- |
| 1 | line count for one file | counting, cli, rendering | 1 |
| 2 | word count, maximal non-whitespace runs | counting, cli, rendering | 1 |
| 3 | character count in Unicode code points | counting, cli, rendering | 1 |
| 4 | no file arguments reads standard input | cli, counting, rendering | 1 |
| 5 | one row per file plus a final `total` row | cli, rendering | 1 |
| 6 | missing or unreadable file: one stderr line, exit 1, other files still counted | cli, errors | 2 |
| 7 | `--top N` prints the N most frequent words | cli, frequency, rendering | 1 |
| 8 | case-insensitive frequency, leading and trailing punctuation ignored | frequency | 1 |
| 9 | frequency ties broken alphabetically | frequency | 1 |
| 10 | `--top` with no N defaults to 10 | cli | 1 |
| 11 | `--json` prints counts and the frequency table as one JSON object | rendering, cli | 2 |
| 12 | `--version` prints the tool version and exits 0 | cli | 1 |

## Slice 1: Core counting, plain-text output, and frequency table

Stories: 1, 2, 3, 4, 5, 7, 8, 9, 10, 12 (10 stories).

Modules: adds `counting`, `frequency`, `rendering` (plain text), `cli` (one or more files or standard input, plain-text rows and `total`, `--top`, `--version`), and `errors`; adds the package scaffold.

Why first: it is the walking skeleton. One text read drives counting, frequency, and plain-text rendering through the CLI, so every module in the product exists and runs end to end at its thinnest. Stories 1–5 and 12 need the counting and rendering surfaces; stories 7–10 add the frequency module behind the same text input.

## Slice 2: JSON output and error contract

Stories: 6, 11 (2 stories).

Modules: changes `cli` (per-file error reporting, exit status, `--json` flag) and `rendering` (JSON object). `counting`, `frequency`, and `errors` stay unchanged.

Why second: the Spec's Further Notes flags stories 6 and 11 as the riskiest (error paths and output contract), and PROTOCOL §13 keeps Spec-flagged risky stories in a later Slice. Both stories extend the CLI and rendering surfaces Slice 1 establishes; story 6's "other files are still counted" needs Slice 1's multi-file reading, and story 11's JSON needs Slice 1's counts and top-N table.

## Decision register (Slice plan)

| # | Choice | Rationale | Rejected alternative | Standing preferences |
| --- | --- | --- | --- | --- |
| S1 | Stories 6 and 11 sit in Slice 2 | The Spec flags both as the riskiest; PROTOCOL §13 places Spec-flagged risky stories in a later Slice | Spread them across Slice 1 and break the 10-story cap, or one Slice for 12 stories | Not covered by the standing preferences; follows PROTOCOL §13 |
| S2 | Story 12 (`--version`) sits in Slice 1 | It is independent of the error and JSON contracts, and it keeps Slice 2's surface to the two risky stories | Move story 12 to Slice 2 to shrink Slice 1 to 9 stories | Not covered by the standing preferences |
| S3 | Story 5 (multi-file rows and `total`) sits in Slice 1 | The walking skeleton needs multi-file plain output, and story 6 in Slice 2 depends on counting the other files after one fails | Defer multi-file reading to Slice 2 and keep Slice 1 single-file | Not covered by the standing preferences |
