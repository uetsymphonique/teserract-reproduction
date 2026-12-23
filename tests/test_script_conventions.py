"""Enforces the conventions of `experiments/`.

Three bugs actually happened in this project, and the tests here are the
guard rail for each one:

1. `--top-k` once meant TWO different things in two scripts, because each
   script built its own parser.
2. The result-file naming rule was hand-copied in 20 places, so nothing could
   answer "which run produced this result" (Error 3).
3. `core/config.py` is a temporary compatibility layer — it snapshots paths
   **at import time**, so `settings.set_defaults(...)` has no effect on
   anyone still using it.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

EXP = pathlib.Path(__file__).resolve().parents[1] / "experiments"
SCRIPTS = sorted(EXP.glob("*.py"))


def _tree(path: pathlib.Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_there_are_scripts_to_check():
    assert len(SCRIPTS) >= 10


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_builds_its_parser_through_cli(path):
    """No script may call `argparse.ArgumentParser(...)` directly.

    Shared flags must come from `cli.standard_parser`, otherwise `--seed`,
    `--top-k` and `--force` drift into a different meaning in each place.
    """
    bad = [
        n.lineno for n in ast.walk(_tree(path))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "ArgumentParser"
    ]
    assert not bad, (
        f"{path.name} builds its own argparse.ArgumentParser at line {bad} — "
        "use `cli.standard_parser(__doc__, ...)` and add its own flags to that.")


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_does_not_use_the_compat_config_module(path):
    """`core.config` snapshots paths at import — scripts must read `settings`."""
    hits = []
    for n in ast.walk(_tree(path)):
        if isinstance(n, ast.ImportFrom) and n.module:
            if n.module.endswith("core") and any(a.name == "config"
                                                 for a in n.names):
                hits.append(n.lineno)
            if n.module.endswith("core.config"):
                hits.append(n.lineno)
    assert not hits, (
        f"{path.name} imports `core.config` at line {hits} — use "
        "`settings.defaults()`, `io.result_path()` or `paper.grids`.")


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_does_not_hand_build_a_results_path(path):
    """A `results/...` path may only come from `io.result_path`."""
    src = path.read_text(encoding="utf-8")
    assert "RESULTS_DIR" not in src, (
        f"{path.name} still hand-builds a results path — "
        "use `io.result_path(...)` or `experiment.result_path(...)`.")
