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

Pending.

## Amendments

None.
