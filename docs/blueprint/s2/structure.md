# Structure

The whole tree as it stands after Slice 2, starting from the code on `main` at `de120c3`. The project root holds only the files below; anything else is generated (`.venv/`, caches) and ignored. Files marked *(s2)* are added or changed in this Slice; every other file is unchanged from `main`.

## Tree

```text
.github/
  workflows/
    ci.yml
.gitignore
.python-version
docs/
  blueprint/
    slice-plan.md
    s1/
      (Slice 1 Sheets, unchanged history)
    s2/
      index.md
      structure.md
      materials.md
      conventions.md
      sequence.md
      interfaces/
        cli.py
        counting.py
        errors.py
        frequency.py
        rendering.py
      tests/
        acceptance.md
        counting.md
        frequency.md
        rendering.md
        cli.md
      prior-art/
        counting.md
        frequency.md
        rendering.md
        cli.md
      fixtures/
        tests/fixtures/{crlf,invalid_utf8}.txt
pyproject.toml                (s2)
scripts/
  check_interfaces.py         (s2)
src/
  tally/
    __init__.py
    cli.py                    (s2)
    counting.py
    errors.py
    frequency.py
    rendering.py              (s2)
tests/
  acceptance/
    test_acceptance.py        (s2)
    test_cli.py               (s2)
  conftest.py                 (s2)
  fixtures/
    crlf.txt                  (s2)
    empty.txt
    invalid_utf8.txt          (s2)
    many.txt
    mixed.txt
    multi_a.txt
    multi_b.txt
    simple.txt
    ties.txt
    unicode.txt
  test_counting.py
  test_frequency.py
  test_rendering.py           (s2)
```

## Ownership

| Unit | Owns in this Slice |
| --- | --- |
| 01 Foundation | `pyproject.toml`, `scripts/check_interfaces.py`, `tests/conftest.py`, `tests/acceptance/test_acceptance.py`, `tests/acceptance/test_cli.py`, `tests/test_rendering.py`, `tests/fixtures/crlf.txt`, `tests/fixtures/invalid_utf8.txt`; the stub text only of `src/tally/rendering.py` and `src/tally/cli.py` |
| 02 Rendering | `src/tally/rendering.py` (after the stub handover) |
| 03 Assembly | `src/tally/cli.py` (after the stub handover) |
| 04 Amendment: CLI non-UTF-8 operand names on stdout (2026-12-05) | `src/tally/cli.py` (after Unit 03) |

Every other file (`.github/workflows/ci.yml`, `.gitignore`, `.python-version`, `src/tally/__init__.py`, `src/tally/counting.py`, `src/tally/frequency.py`, `src/tally/errors.py`, `tests/test_counting.py`, `tests/test_frequency.py`, and the eight Slice 1 fixtures) is unchanged and has no owner in this Slice.

The changed module files have one owner at a time: Unit 01 applies the stub changes, then the owning Unit edits the bodies. Units 01, 02, and 03 run strictly in sequence, and Amendment Unit 04 edits `src/tally/cli.py` after them, so no two runnable Units own the same file.

`docs/blueprint/` holds Sheets, not Unit-owned files.

## Root files

### `.python-version`

```text
3.14
```

### `.gitignore`

```text
.venv/
__pycache__/
*.py[cod]
*.egg-info/
dist/
.pytest_cache/
.mypy_cache/
.ruff_cache/
```

### `pyproject.toml`

```toml
[build-system]
requires = ["setuptools==84.2.1"]
build-backend = "setuptools.build_meta"

[project]
name = "tally"
dynamic = ["version"]
description = "Line, word, and character statistics for plain-text files."
requires-python = ">=3.14"
dependencies = []

[project.optional-dependencies]
dev = [
  "mypy==2.4.1",
  "pytest==9.2.0",
  "ruff==0.17.6",
]

[project.scripts]
tally = "tally.cli:main"

[tool.setuptools.dynamic]
version = {attr = "tally.__version__"}

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py314"
extend-exclude = ["docs/blueprint"]

[tool.ruff.lint]
select = ["E", "F", "W", "I", "D"]
ignore = ["D107"]

[tool.ruff.lint.pydocstyle]
convention = "pep257"

[tool.mypy]
strict = true
disallow_any_explicit = true
```

## CI

### `.github/workflows/ci.yml`

```yaml
name: ci

on:
  push:
  pull_request:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: actions/setup-python@v7.1.0
        with:
          python-version-file: .python-version
      - run: python$(cat .python-version) -m venv .venv
      - run: .venv/bin/pip install -e '.[dev]'
      - run: .venv/bin/mypy --strict src tests scripts
      - run: .venv/bin/ruff check . && .venv/bin/ruff format --check .
      - run: .venv/bin/python scripts/check_interfaces.py
      - run: .venv/bin/pytest -q
```

## Scripts

### `scripts/check_interfaces.py`

Foundation-owned. Compares each `docs/blueprint/s2/interfaces/<module>.py` public surface with `src/tally/<module>.py` and exits 1 on any drift. Compared: module docstring, public function name, argument list, return annotation, and docstring; public class name, bases, annotated fields, public method surfaces, and docstring. When the interfaces directory is absent (draft scaffold before any stub exists), it prints a notice and exits 0. The only change in this Slice is the `SLICE` constant.

```python
"""Fail when a module's public surface drifts from its Blueprint interfaces stub."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

SLICE = "s2"
ROOT = Path(__file__).resolve().parent.parent
INTERFACES = ROOT / "docs" / "blueprint" / SLICE / "interfaces"
SOURCE = ROOT / "src" / "tally"


def function_surface(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    """Return the normalised signature and docstring of one function."""
    arguments = ast.unparse(node.args)
    returns = ast.unparse(node.returns) if node.returns is not None else ""
    return f"def {node.name}({arguments}) -> {returns}\n{ast.get_docstring(node) or ''}"


def class_surface(node: ast.ClassDef) -> str:
    """Return the normalised name, bases, fields, methods, and docstring of one class."""
    bases = ", ".join(ast.unparse(base) for base in node.bases)
    parts = [f"class {node.name}({bases})", ast.get_docstring(node) or ""]
    for item in node.body:
        if isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            parts.append(f"{item.target.id}: {ast.unparse(item.annotation)}")
        elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not item.name.startswith("_"):
                parts.append(function_surface(item))
    return "\n".join(parts)


def public_surface(module: ast.Module) -> dict[str, str]:
    """Return the module docstring and every public definition's surface."""
    surface = {"<module>": ast.get_docstring(module) or ""}
    for node in module.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if not node.name.startswith("_"):
                surface[node.name] = function_surface(node)
        elif isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            surface[node.name] = class_surface(node)
    return surface


def compare(stub_path: Path, target_path: Path) -> list[str]:
    """Return one problem per missing or drifted definition."""
    relative = target_path.relative_to(ROOT)
    if not target_path.is_file():
        return [f"{relative}: module is missing"]
    stub = public_surface(ast.parse(stub_path.read_text(encoding="utf-8")))
    target = public_surface(ast.parse(target_path.read_text(encoding="utf-8")))
    problems = [
        f"{relative}: missing or drifted definition {name!r}"
        for name in sorted(stub)
        if stub[name] != target.get(name)
    ]
    problems.extend(
        f"{relative}: unexpected public definition {name!r}"
        for name in sorted(target)
        if name not in stub and name != "<module>"
    )
    return problems


def main() -> int:
    """Return 0 when every interface matches, 1 otherwise."""
    if not INTERFACES.is_dir():
        print(f"interfaces directory not present: {INTERFACES.relative_to(ROOT)}")
        return 0
    problems: list[str] = []
    for stub_path in sorted(INTERFACES.glob("*.py")):
        problems.extend(compare(stub_path, SOURCE / stub_path.name))
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Source files

Every `docs/blueprint/s2/interfaces/<module>.py` stub mirrors its `src/tally/<module>.py` public surface. In this Slice the Foundation unit applies only the changed stubs: it replaces the public surface (signatures and docstrings) of `src/tally/rendering.py` and `src/tally/cli.py` with the `interfaces/` text, adds `render_json` with a `raise NotImplementedError` body, and keeps every existing body. The owning Unit then fills or changes the bodies and nothing else in the public surface.

| File | Contents | This Slice |
| --- | --- | --- |
| `src/tally/__init__.py` | package docstring and `__version__ = "0.1.0"` (full text below) | unchanged |
| `src/tally/counting.py` | `interfaces/counting.py` surface | unchanged |
| `src/tally/frequency.py` | `interfaces/frequency.py` surface | unchanged |
| `src/tally/errors.py` | `interfaces/errors.py` surface | unchanged |
| `src/tally/rendering.py` | `interfaces/rendering.py` surface: `render_counts`, `render_frequencies`, `render_json` | changed: `render_json` added |
| `src/tally/cli.py` | `interfaces/cli.py` surface: `main` | changed: `main` docstring (`--json`, read failures) |

### `src/tally/__init__.py`

```python
"""Text statistics for plain-text files."""

__version__ = "0.1.0"
```

## Test support

### `tests/conftest.py`

Foundation-owned shared helper. Changed in this Slice: `tally_environment` is added and `run_tally` uses it.

```python
"""Shared fixtures for the tally test suite."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from typing import Protocol

import pytest

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"
TALLY_SCRIPT = Path(sys.executable).with_name("tally")


class RunCli(Protocol):
    """Run the tally console script and capture its text output."""

    def __call__(
        self, args: list[str], *, input_text: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        """Run the script with arguments and optional standard input."""
        ...


def tally_environment(**extra: str) -> dict[str, str]:
    """Return the subprocess environment: the current one with ``LC_ALL=C.UTF-8`` and ``extra``."""
    environment = dict(os.environ)
    environment["LC_ALL"] = "C.UTF-8"
    environment.update(extra)
    return environment


def run_tally(
    args: list[str], *, input_text: str | None = None
) -> subprocess.CompletedProcess[str]:
    """Run the installed tally console script from the fixtures directory."""
    environment = tally_environment()
    return subprocess.run(
        [str(TALLY_SCRIPT), *args],
        input=input_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=FIXTURES_DIR,
        env=environment,
        check=False,
    )


@pytest.fixture(name="run_cli")
def fixture_run_cli() -> RunCli:
    """Return the console-script runner."""
    return run_tally
```

## Tests

Every test file is written by the Foundation unit from its test table, with literal inputs and expected values. Rows from Slice 1 stay as they are, except that the two acceptance modules drop their local copies of shared helpers and import them from `conftest` (`conventions.md` Tests).

| File | Source | This Slice |
| --- | --- | --- |
| `tests/test_counting.py` | `tests/counting.md` rows `CNT-001`–`CNT-008` | unchanged |
| `tests/test_frequency.py` | `tests/frequency.md` rows `FRQ-001`–`FRQ-012` | unchanged |
| `tests/test_rendering.py` | `tests/rendering.md` rows `RND-001`–`RND-017` | adds `RND-009`–`RND-017`; imports `render_json` |
| `tests/acceptance/test_cli.py` | `tests/cli.md` rows `CLI-001`–`CLI-037` | adds `CLI-016`–`CLI-037`; replaces its local `FIXTURES_DIR` with `from conftest import FIXTURES_DIR` |
| `tests/acceptance/test_acceptance.py` | `tests/acceptance.md` rows `ACC-001`–`ACC-029` | adds `ACC-013`–`ACC-029`; replaces its local `_environment()` with `tally_environment` from `conftest`; the 2026-12-05 Amendment adds `ACC-027` and `ACC-028` after Unit 03, and the #16 Amendment adds `ACC-029` |

## Fixtures

`tests/fixtures/` holds the ten fixture files from the `materials.md` fixtures manifest. The eight Slice 1 files are unchanged. The Foundation unit copies the two new files byte for byte from `docs/blueprint/s2/fixtures/tests/fixtures/`.
