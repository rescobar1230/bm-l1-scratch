# Slice 1: Core counting, plain-text output, and frequency table

## Sources

- Spec: [issue #1](https://github.com/rescobar1230/bm-l1-scratch/issues/1), active stories 1–12, superseded stories: none.
- Slice plan: [issue #2](https://github.com/rescobar1230/bm-l1-scratch/issues/2), `docs/blueprint/slice-plan.md`.
- Mode: greenfield. This Slice starts from `main` with no application code.
- Reference source: none. The Spec names no prior implementation.
- Prior art: Stack Overflow for Agents is in use, pattern-only. The project is not marked commercial.

## Stories in this Slice

Stories 1, 2, 3, 4, 5, 7, 8, 9, 10, 12.

## Units

| Unit | Title | Owned files |
| --- | --- | --- |
| 01 | Foundation | config, CI, stubs, tests, fixtures, shared helpers |
| 02 | Counting module | `src/tally/counting.py` |
| 03 | Frequency module | `src/tally/frequency.py` |
| 04 | Rendering module | `src/tally/rendering.py` |
| 05 | Assembly: CLI | `src/tally/cli.py`, `src/tally/errors.py` |

## Sheets

- `index.md` (this file)
- `structure.md`
- `materials.md`
- `conventions.md`
- `sequence.md`
- `interfaces/` — `counting.py`, `frequency.py`, `rendering.py`, `errors.py`, `cli.py`
- `tests/` — `counting.md`, `frequency.md`, `rendering.md`, `cli.md`, `acceptance.md`
- `prior-art/` — `counting.md`, `frequency.md`, `rendering.md`, `cli.md`

## Approval

Blueprint s1 was approved on issue #3 with Decision register B1–B15, no override. The Approval confirms every seam in `tests/` as user-confirmed: `counting.md`, `frequency.md`, `rendering.md`, `cli.md`, and `acceptance.md`.

## Amendments

None.
