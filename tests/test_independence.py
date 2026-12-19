"""Project rule 4: verify/ and search/ share no code (checked statically via imports)."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _imported_modules(package: str) -> set[str]:
    mods: set[str] = set()
    for py in (ROOT / package).rglob("*.py"):
        for node in ast.walk(ast.parse(py.read_text())):
            if isinstance(node, ast.Import):
                mods.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                mods.add(node.module.split(".")[0])
    return mods


def test_verify_does_not_import_search_or_networkx():
    mods = _imported_modules("verify")
    assert "search" not in mods
    assert "networkx" not in mods  # networkx only in tests/viz


def test_search_does_not_import_verify():
    assert "verify" not in _imported_modules("search")
