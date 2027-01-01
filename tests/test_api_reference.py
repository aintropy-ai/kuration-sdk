"""Keep public objects self-explanatory and install hints correct."""
from __future__ import annotations

import inspect
from pathlib import Path

import kuration


ROOT = Path(__file__).parents[1]


def test_public_objects_have_source_docstrings():
    # Typing aliases have no independent runtime ``__doc__`` slot; their contracts are
    # documented where they are defined. Every ordinary exported object must
    # explain itself.
    exemptions = {"ProgressCallback", "ProgressSpec"}
    missing = [
        name for name in kuration.__all__
        if name not in exemptions and not inspect.getdoc(getattr(kuration, name))
    ]
    assert not missing, f"public kuration objects without docstrings: {missing}"


def test_runtime_dependency_hints_use_the_published_package_name():
    offenders = []
    for path in (ROOT / "src" / "kuration").rglob("*.py"):
        if "pip install -e '.[" in path.read_text():
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, f"runtime install hints are contributor-only editable commands: {offenders}"
