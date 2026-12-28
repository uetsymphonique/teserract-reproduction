"""Enforces the layering of the `tesseract_repro` package.

WHY THIS TEST EXISTS. A directory layout is only a suggestion: Python is
perfectly happy to let `tesseract_repro/core/io.py` import
`tesseract_repro.report.traceability` and create an invisible dependency cycle,
until some harmless `import` elsewhere breaks. Before the layers were split
out, all 19 modules sat flat in one directory and `config` was imported by 11
of them — there was no way to *detect* a dependency pointing the wrong way.

Four layers; imports may only go downwards:

    0  tesseract_repro.paper     what the PAPER publishes — pure data
       tesseract_repro.settings  run configuration
    1  tesseract_repro.core      infrastructure: config, io, cli, theme, plotting
    2  tesseract_repro.ml        domain logic: models, features, sampling, runners
    3  tesseract_repro.report    comparison and the traceability matrix

To add a layer or change the rule, edit `LAYER` here — deliberately.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "tesseract_repro"

LAYER = {"paper": 0, "settings": 0, "core": 1, "ml": 2, "report": 3}


def _layer_of(path: pathlib.Path) -> tuple[str, int] | None:
    """A file's layer, from its path relative to `tesseract_repro/`."""
    rel = path.relative_to(SRC).parts
    key = rel[0][:-3] if rel[0].endswith(".py") else rel[0]
    return (key, LAYER[key]) if key in LAYER else None


def _imported_p2_packages(path: pathlib.Path) -> set[str]:
    """The `tesseract_repro` subpackages this file imports, read with AST
    rather than a regex.

    A regex missed exactly three forms in this very project: imports indented
    inside a function body, multi-line parenthesised imports, and a trailing
    `# noqa`. AST misses none of them.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            parts = node.module.split(".")
            if parts[0] == "tesseract_repro":
                if len(parts) > 1:
                    out.add(parts[1])
                else:                       # from tesseract_repro import <name>
                    out.update(a.name for a in node.names)
        elif isinstance(node, ast.Import):
            for a in node.names:
                parts = a.name.split(".")
                if parts[0] == "tesseract_repro" and len(parts) > 1:
                    out.add(parts[1])
    return out


ALL_FILES = sorted(SRC.rglob("*.py"))


@pytest.mark.parametrize("path", ALL_FILES, ids=lambda p: str(p.name))
def test_module_only_imports_lower_layers(path):
    here = _layer_of(path)
    if here is None:                        # tesseract_repro/__init__.py
        return
    name, lvl = here
    for dep in _imported_p2_packages(path):
        if dep not in LAYER:                # e.g. `setup_logging` from tesseract_repro/__init__
            continue
        assert LAYER[dep] <= lvl, (
            f"{path.relative_to(SRC)} (layer {lvl}, {name}) imports "
            f"tesseract_repro.{dep} at layer {LAYER[dep]} — the dependency points "
            "UPWARDS. Either move the module or invert the dependency; do not "
            "loosen the rule.")


def test_paper_layer_imports_nothing_from_p2():
    """Layer 0 must really be a leaf: if it imports upwards, no layer is safe."""
    for path in sorted((SRC / "paper").rglob("*.py")):
        deps = {d for d in _imported_p2_packages(path) if d in LAYER}
        assert not deps, (f"{path.name} imports {sorted(deps)}; "
                          "tesseract_repro.paper must be a leaf")


def test_every_subpackage_is_declared_in_layer_map():
    """A new subpackage with no declared layer fails here instead of slipping through."""
    found = {p.name for p in SRC.iterdir()
             if p.is_dir() and not p.name.startswith(("_", "."))}
    assert found <= set(LAYER), f"subpackages with no declared layer: {found - set(LAYER)}"
