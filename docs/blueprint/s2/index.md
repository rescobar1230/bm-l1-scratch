# Slice 2: JSON output and error contract

## Sources

- Spec: [issue #1](https://github.com/rescobar1230/bm-l1-scratch/issues/1), active stories 1–12, superseded stories: none.
- Slice plan: [issue #2](https://github.com/rescobar1230/bm-l1-scratch/issues/2), `docs/blueprint/slice-plan.md`.
- Mode: Next Slice (N = 2), greenfield Slice plan. This Slice starts from `main` at `de120c3` (Slice 1 PR #11 merged); Slice 1 Blueprint: [issue #3](https://github.com/rescobar1230/bm-l1-scratch/issues/3), Sheets under `docs/blueprint/s1/`.
- Reference source: none. The Spec names no prior implementation.
- Prior art: Stack Overflow for Agents is in use, pattern-only. The project is not marked commercial.
- Slice 1 retro: [issue #3 comment](https://github.com/rescobar1230/bm-l1-scratch/issues/3#issuecomment-7428982671). This Slice takes up findings 3, 10, 11, 12, 16, 18, 19, 21, and 22.

## Stories in this Slice

Stories 6, 11.

## Units

| Unit | Title | Owned files |
| --- | --- | --- |
| 01 | Foundation | `pyproject.toml`, `scripts/check_interfaces.py`, test files, test helpers, new fixtures, changed stub text |
| 02 | Rendering module | `src/tally/rendering.py` |
| 03 | Assembly: CLI | `src/tally/cli.py` |
| 04 | CLI non-UTF-8 operand names on stdout | `src/tally/cli.py` |

## Sheets

- `index.md` (this file)
- `structure.md`
- `materials.md`
- `conventions.md`
- `sequence.md`
- `interfaces/` — `counting.py`, `frequency.py`, `errors.py` (unchanged), `rendering.py`, `cli.py` (changed)
- `tests/` — `counting.md`, `frequency.md` (unchanged), `rendering.md`, `cli.md`, `acceptance.md` (rows added)
- `prior-art/` — `counting.md`, `frequency.md` (unchanged), `rendering.md`, `cli.md` (rows added)
- `fixtures/` — `tests/fixtures/crlf.txt`, `tests/fixtures/invalid_utf8.txt`

## Approval

Blueprint s2 was approved on issue #4 with Decision register C1–C12, M1–M3, Q1–Q2, T1–T3, no override (C10 kept as written; the retro cleanups C11 and M2 confirmed in scope). The Approval confirms every seam in `tests/` as user-confirmed: `counting.md`, `frequency.md`, `rendering.md`, `cli.md`, and `acceptance.md`.

## Amendments

- 2026-12-05 — Blocking question [#15](https://github.com/rescobar1230/bm-l1-scratch/issues/15) answered Option 1: a readable input whose operand name is not valid UTF-8 keeps its row; plain output echoes the operand's original bytes and `--json` replaces each undecodable byte of `name` with U+FFFD. Adds the `conventions.md` stdout clause, acceptance rows `ACC-027` (plain) and `ACC-028` (`--json`), and Amendment Unit 04 (`src/tally/cli.py`).
- 2026-12-05 — Blocking question [#16](https://github.com/rescobar1230/bm-l1-scratch/issues/16) answered Option 1: pin the three JSON error compositions (closed standard input, two failing operands, bare `--top` with a non-integer token) with in-process row `CLI-037` and end-to-end row `ACC-029`. Test-only; expected values are the observed outputs and no source file changes.
