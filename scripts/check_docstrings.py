"""
Audit public functions in src/ for missing one-line docstrings.
"""

from __future__ import annotations

import ast
from pathlib import Path

SRC_DIR = Path("src")


class DocstringVisitor(ast.NodeVisitor):
    """Collect public functions missing docstrings."""

    def __init__(self, filename: Path) -> None:
        self.filename = filename
        self.missing: list[tuple[str, int]] = []

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if not node.name.startswith("_"):
            if ast.get_docstring(node) is None:
                self.missing.append((node.name, node.lineno))
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        if not node.name.startswith("_"):
            if ast.get_docstring(node) is None:
                self.missing.append((node.name, node.lineno))
        self.generic_visit(node)


total_missing = 0

for file in sorted(SRC_DIR.rglob("*.py")):
    tree = ast.parse(file.read_text(encoding="utf-8"))
    visitor = DocstringVisitor(file)
    visitor.visit(tree)

    if visitor.missing:
        print(f"\n{file}")
        for func_name, line in visitor.missing:
            print(f"  Line {line}: {func_name}")
            total_missing += 1

print("\n--------------------------------")
print(f"Missing docstrings: {total_missing}")