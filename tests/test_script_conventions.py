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


# --------------------------------------------------------------------------
# Launchers (`experiments/*.sh`)
#
# A launcher exists to pin the part of a run's configuration that must be set
# *before* the process starts -- thread-pool sizes and device visibility, which
# numpy, OpenBLAS and TensorFlow all read once at import. That configuration
# cannot live inside the Python script it governs.
#
# Error 4: the first such launcher lived in a temporary directory. Stage 6
# renamed every experiment script; the launcher was not renamed with them and
# silently went stale, and a re-run retyped its variables from memory, setting
# one of three. These two tests make both halves of that failure loud.
# --------------------------------------------------------------------------

LAUNCHERS = sorted(EXP.glob("*.sh"))

#: Every variable that sizes a thread pool. A launcher that pins one of these
#: must pin all of them: setting OMP_NUM_THREADS alone leaves TensorFlow's own
#: intra-op pool at the core count, which is how a "16-thread" re-run turned
#: into an unplanned third configuration.
_POOL_VARS = ("OMP_NUM_THREADS", "TF_NUM_INTRAOP_THREADS",
              "TF_NUM_INTEROP_THREADS")


@pytest.mark.parametrize("path", LAUNCHERS, ids=lambda p: p.name)
def test_launcher_points_at_a_script_that_exists(path):
    """Every `experiments/<name>.py` a launcher names must still be there."""
    text = path.read_text(encoding="utf-8")
    named = {tok.split("experiments/")[-1]
             for tok in text.replace('"', " ").replace("'", " ").split()
             if "experiments/" in tok and tok.endswith(".py")}
    assert named, f"{path.name} names no experiment script"
    missing = sorted(n for n in named if not (EXP / n).is_file())
    assert not missing, f"{path.name} points at scripts that no longer exist: {missing}"


@pytest.mark.parametrize("path", LAUNCHERS, ids=lambda p: p.name)
def test_launcher_pins_every_thread_pool_or_none(path):
    """Pinning one pool while leaving the others free is the Error 4 trap."""
    text = path.read_text(encoding="utf-8")
    set_here = [v for v in _POOL_VARS if f"export {v}=" in text or f" {v}=" in text]
    assert len(set_here) in (0, len(_POOL_VARS)), (
        f"{path.name} pins {set_here} but leaves "
        f"{sorted(set(_POOL_VARS) - set(set_here))} at the machine default")


@pytest.mark.parametrize("path", LAUNCHERS, ids=lambda p: p.name)
def test_launcher_propagates_the_exit_code(path):
    """A launcher whose last command is `echo` exits 0 however the run went.

    This happened: the first EMBER launcher ended with
    `echo "---- end rc=$? ..."`, so a Python traceback was reported to the
    caller as success, and only the log said otherwise. A launcher is the
    thing an automated caller watches, so its exit code has to be the run's.
    """
    text = path.read_text(encoding="utf-8")
    assert "exit $rc" in text or 'exit "$rc"' in text, (
        f"{path.name} never re-raises the python exit code; a failed run "
        f"would be reported as success. Capture it in `rc=$?` and end with "
        f"`exit $rc`.")
