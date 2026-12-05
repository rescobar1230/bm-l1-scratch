# Structure

Greenfield tree. The project root holds only the files below; anything else is generated (`.venv/`, caches) and ignored.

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
        tests/fixtures/{simple,unicode,mixed,ties,many,empty,multi_a,multi_b}.txt
pyproject.toml
scripts/
  check_interfaces.py
src/
  tally/
    __init__.py
    cli.py
    counting.py
    errors.py
    frequency.py
    rendering.py
tests/
  acceptance/
    test_acceptance.py
    test_cli.py
  conftest.py
  fixtures/
    empty.txt
    many.txt
    mixed.txt
    multi_a.txt
    multi_b.txt
    simple.txt
    ties.txt
    unicode.txt
  test_counting.py
  test_frequency.py
  test_rendering.py
```

## Ownership

| Unit | Owns |
| --- | --- |
| 01 Foundation | `.github/workflows/ci.yml`, `.gitignore`, `.python-version`, `pyproject.toml`, `scripts/check_interfaces.py`, `src/tally/__init__.py`, every `src/tally/<module>.py` stub (stub text only), `tests/conftest.py`, `tests/acceptance/test_acceptance.py`, `tests/acceptance/test_cli.py`, `tests/fixtures/*.txt`, `tests/test_counting.py`, `tests/test_frequency.py`, `tests/test_rendering.py` |
| 02 Counting | `src/tally/counting.py` (after the stub handover) |
| 03 Frequency | `src/tally/frequency.py` (after the stub handover) |
| 04 Rendering | `src/tally/rendering.py` (after the stub handover) |
| 05 Assembly | `src/tally/cli.py`, `src/tally/errors.py` (after the stub handover) |

The module files have one owner at a time: Unit 01 writes each stub verbatim from `interfaces/`, and the owning module Unit then edits that file's bodies. Units 01 and 02–05 never run concurrently, so no two runnable Units own the same file.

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
version = "0.1.0"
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

Foundation-owned. Compares each `docs/blueprint/s1/interfaces/<module>.py` public surface with `src/tally/<module>.py` and exits 1 on any drift. Compared: module docstring, public function name, argument list, return annotation, and docstring; public class name, bases, annotated fields, public method surfaces, and docstring. When the interfaces directory is absent (draft scaffold before any stub exists), it prints a notice and exits 0.

```python
"""Fail when a module's public surface drifts from its Blueprint interfaces stub."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

SLICE = "s1"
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

The Foundation unit copies every `docs/blueprint/s1/interfaces/<module>.py` stub verbatim into `src/tally/<module>.py`; the owning module Unit replaces each stub body with the implementation and changes nothing else.

| File | Contents |
| --- | --- |
| `src/tally/__init__.py` | package docstring and `__version__ = "0.1.0"` (full text below) |
| `src/tally/counting.py` | stub from `interfaces/counting.py` |
| `src/tally/frequency.py` | stub from `interfaces/frequency.py` |
| `src/tally/rendering.py` | stub from `interfaces/rendering.py` |
| `src/tally/errors.py` | stub from `interfaces/errors.py` |
| `src/tally/cli.py` | stub from `interfaces/cli.py` |

### `src/tally/__init__.py`

```python
"""Text statistics for plain-text files."""

__version__ = "0.1.0"
```

## Test support

### `tests/conftest.py`

Foundation-owned shared helper.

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


def run_tally(
    args: list[str], *, input_text: str | None = None
) -> subprocess.CompletedProcess[str]:
    """Run the installed tally console script from the fixtures directory."""
    environment = dict(os.environ)
    environment["LC_ALL"] = "C.UTF-8"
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

Every test file is written by the Foundation unit from its test table, with literal inputs and expected values.

| File | Source |
| --- | --- |
| `tests/test_counting.py` | `tests/counting.md` rows `CNT-001`–`CNT-008` |
| `tests/test_frequency.py` | `tests/frequency.md` rows `FRQ-001`–`FRQ-012` |
| `tests/test_rendering.py` | `tests/rendering.md` rows `RND-001`–`RND-008` |
| `tests/acceptance/test_cli.py` | `tests/cli.md` rows `CLI-001`–`CLI-015` |
| `tests/acceptance/test_acceptance.py` | `tests/acceptance.md` rows `ACC-001`–`ACC-012` |

## Fixtures

`tests/fixtures/` holds the eight fixture files from the `materials.md` fixtures manifest, copied byte for byte from `docs/blueprint/s1/fixtures/tests/fixtures/`.
