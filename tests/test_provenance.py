"""The ledger must trace back to code that still exists — not just to a string.

WHY THIS TEST EXISTS. The ledger's `command` column is a promise that "running
this command reproduces that number". The promise was never checked. Two ways
it fails silently:

  1.  Rename a script -> 146/148 ledger rows point at nothing. This very
      refactor renamed all 11 scripts; a missed `sed` would go unreported.
  2.  Error 3 (see NOTES.md): `results/` once held numbers from TWO code
      versions for the same figure, because nothing tied a result to the code
      that produced it.

This test closes the first hole completely. The second needs a version stamp
inside every result file — now possible, since `codespace/` is a git repo.
"""
from __future__ import annotations

import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def ledger_df():
    from tesseract_repro.report import ledger
    return ledger.collect()


def _scripts_in(cmd: str) -> list[str]:
    return re.findall(r"experiments/([A-Za-z_0-9]+)\.py", str(cmd))


def test_every_command_names_a_script_that_exists(ledger_df):
    missing = sorted({
        name for cmd in ledger_df["command"].dropna()
        for name in _scripts_in(cmd)
        if not (ROOT / "experiments" / f"{name}.py").exists()})
    assert not missing, (
        f"the ledger points at scripts that do not exist: {missing}. "
        "Renaming a script must update the `command` column in the same commit.")


def test_most_rows_actually_carry_a_command(ledger_df):
    """A row without a regeneration command cannot be verified."""
    has = ledger_df["command"].fillna("").str.contains("experiments/").sum()
    assert has >= 0.9 * len(ledger_df), (
        f"only {has}/{len(ledger_df)} rows carry a regeneration command")


def test_every_experiment_script_is_reachable_from_the_ledger(ledger_df):
    """A script in no ledger row means its results are never compared."""
    named = {n for cmd in ledger_df["command"].dropna() for n in _scripts_in(cmd)}
    on_disk = {p.stem for p in (ROOT / "experiments").glob("*.py")
               if p.stem != "make_ledger"}
    orphan = sorted(on_disk - named)
    assert not orphan, (
        f"scripts the ledger never mentions: {orphan}. Either write a collector "
        "for it, or state why it produces no artifact.")


def test_run_id_prefixes_are_decoupled_from_script_names():
    """Run ids (`exp01-...`) DELIBERATELY do not track script names.

    A script name says *which artifact it builds*
    (`fig06_decay_and_tau.py`); the run id is a stable label that appears
    both in the result file's name and in the JSON's `run.name` field. Tying
    the two together would mean rewriting 44 result files and their contents
    on every script rename — exactly the kind of change that breaks the
    comparison without changing a single number.

    This test records that decision, and fails if someone changes a prefix by
    accident.
    """
    import json

    from tesseract_repro.core import io

    # Ask `io.result_path` where runs live rather than assuming `results/`:
    # the layout is its business, and a test that hard-codes the layout breaks
    # on the next reorganisation for no good reason.
    runs = io.result_path("probe.json").parent
    sample = sorted(runs.glob("exp*.json"))
    assert sample, "no result file carries a run-id prefix any more"
    for p in sample[:8]:
        name = json.loads(p.read_text())["run"]["name"]
        assert name == p.stem, (
            f"{p.name}: the file name and `run.name` ({name}) must agree — "
            "that is what binds a number to the run that produced it")
