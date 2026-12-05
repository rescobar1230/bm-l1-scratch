# Materials

## Runtime

- Python 3.14, pinned in `.python-version` (contents `3.14`). Verified on the host: `python3.14 --version` reports 3.14.4.
- CI and every command read `.python-version`.

## Package manifest

`pyproject.toml` (PEP 621, `src/` layout) — full text in `structure.md`. Slice 2 changes only the version source: `dynamic = ["version"]` read from `tally.__version__` through `[tool.setuptools.dynamic]`, supported by the pinned setuptools 84.2.1 (verified in the draft scaffold: the installed distribution reports `0.1.0`). No dependency is added or changed; JSON output uses the standard library `json` module.

- Build backend: setuptools 84.2.1 (`requires_python >=3.10`), resolved by pip in the isolated build environment.
- Runtime dependencies: none (standard library only).
- Dev dependencies, pinned exactly: pytest 9.2.0 (`requires_python >=3.10`), ruff 0.17.6 (`>=3.7`), mypy 2.4.1 (`>=3.10`). Each pin's `requires_python` admits 3.14, and all three were installed and run on 3.14.4.
- Console script: `tally = "tally.cli:main"`.

## Commands

| Purpose | Command |
| --- | --- |
| install | `python$(cat .python-version) -m venv .venv && .venv/bin/pip install -e '.[dev]'` |
| typecheck | `.venv/bin/mypy --strict src tests scripts` |
| lint | `.venv/bin/ruff check . && .venv/bin/ruff format --check .` |
| format one file | `.venv/bin/ruff format <file>` |
| interfaces | `.venv/bin/python scripts/check_interfaces.py` |
| test | `.venv/bin/pytest -q` |
| single test file | `.venv/bin/pytest -q <path>` |
| build | `.venv/bin/pip wheel --no-deps --wheel-dir dist .` |
| red-state collection (Foundation only) | `.venv/bin/pytest --collect-only -q` |
| red-state failure (Foundation only) | `.venv/bin/pytest -q --tb=no` |

## Lint and format configuration

Ruff configures `select = ["E", "F", "W", "I", "D"]`, `ignore = ["D107"]`, `convention = "pep257"`, `line-length = 100`, and `target-version = "py314"`. `extend-exclude = ["docs/blueprint"]` keeps the Sheet stubs under `docs/` out of lint and format, because they are Blueprint artifacts rather than project code.

## CI

One GitHub Actions workflow, `.github/workflows/ci.yml`, on `push` and `pull_request`. `actions/checkout` is pinned to `v7.0.1` and `actions/setup-python` to `v7.1.0`; `setup-python` reads `python-version-file: .python-version`. It runs install, typecheck, lint, interfaces, and test.

## Credentials manifest

The project uses no secret. `GH_TOKEN` and `SOFA_API_KEY` are pipeline credentials owned by the Blueprint run, not project secrets; no code, test, or CI step reads them.

| Name | Used in | How to obtain |
| --- | --- | --- |
| (none) | — | — |

## Fixtures manifest

Every fixture is hand-made for this Spec and authored at the listed Blueprint path. All are real files (no captured or derived data, no personal data, no secrets). Slice 2 adds `crlf.txt` and `invalid_utf8.txt`; the eight Slice 1 files are unchanged on `main`.

| Repo path | Source | Kind |
| --- | --- | --- |
| `tests/fixtures/simple.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/simple.txt` | hand-made, real |
| `tests/fixtures/unicode.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/unicode.txt` | hand-made, real |
| `tests/fixtures/mixed.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/mixed.txt` | hand-made, real |
| `tests/fixtures/ties.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/ties.txt` | hand-made, real |
| `tests/fixtures/many.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/many.txt` | hand-made, real |
| `tests/fixtures/empty.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/empty.txt` | hand-made, real |
| `tests/fixtures/multi_a.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/multi_a.txt` | hand-made, real |
| `tests/fixtures/multi_b.txt` | `docs/blueprint/s1/fixtures/tests/fixtures/multi_b.txt` | hand-made, real |
| `tests/fixtures/crlf.txt` | `docs/blueprint/s2/fixtures/tests/fixtures/crlf.txt` (bytes `a b\r\nc\r\n`, 8 bytes) | hand-made, real |
| `tests/fixtures/invalid_utf8.txt` | `docs/blueprint/s2/fixtures/tests/fixtures/invalid_utf8.txt` (bytes `caf\xe9 ok\n`, 8 bytes; `\xe9` is not valid UTF-8) | hand-made, real |

No fixture is added by the 2026-12-05 Amendment. Acceptance rows `ACC-027` and `ACC-028` create their operand, the file `<tmp_path>/\xff.txt` holding `hi there\n`, under pytest `tmp_path`; it is not a repository file.
