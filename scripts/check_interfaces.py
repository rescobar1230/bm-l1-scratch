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
