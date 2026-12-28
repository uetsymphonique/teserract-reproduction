"""The traceability matrix must trace back to code that still exists — not just to a string.

WHY THIS TEST EXISTS. The traceability matrix's `command` column is a promise that "running
this command reproduces that number". The promise was never checked. Two ways
it fails silently:

  1.  Rename a script -> 146/148 traceability rows point at nothing. This very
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
def traceability_df():
    from tesseract_repro.report import traceability
    return traceability.collect()


def _scripts_in(cmd: str) -> list[str]:
    return re.findall(r"experiments/([A-Za-z_0-9]+)\.py", str(cmd))


def test_every_command_names_a_script_that_exists(traceability_df):
    missing = sorted({
        name for cmd in traceability_df["command"].dropna()
        for name in _scripts_in(cmd)
        if not (ROOT / "experiments" / f"{name}.py").exists()})
    assert not missing, (
        f"the traceability matrix points at scripts that do not exist: {missing}. "
        "Renaming a script must update the `command` column in the same commit.")


def test_most_rows_actually_carry_a_command(traceability_df):
    """A row without a regeneration command cannot be verified."""
    has = traceability_df["command"].fillna("").str.contains("experiments/").sum()
    assert has >= 0.9 * len(traceability_df), (
        f"only {has}/{len(traceability_df)} rows carry a regeneration command")


def test_every_experiment_script_is_reachable_from_the_matrix(traceability_df):
    """A script in no traceability row means its results are never compared."""
    named = {n for cmd in traceability_df["command"].dropna() for n in _scripts_in(cmd)}
    on_disk = {p.stem for p in (ROOT / "experiments").glob("*.py")
               if p.stem != "make_traceability"}
    orphan = sorted(on_disk - named)
    assert not orphan, (
        f"scripts the traceability matrix never mentions: {orphan}. Either write a collector "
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


# --------------------------------------------------------------------------
# The device belongs in the provenance
#
# WHY. Figure 2c cost five hours to teach this. DeepDrebin, same code, same
# seed, same library versions, gave AUT(F1,48m) = 0.4662 on the CPU against
# 0.4879 and 0.4922 on a Tesla T4 — a spread wider than the gap between our
# numbers and the paper's. Until these fields existed, a stored result could
# not say which device made it, so a re-run that disagreed was indistinguish-
# able from a re-run on different hardware.
# --------------------------------------------------------------------------
def test_a_sklearn_run_is_cpu_even_when_a_gpu_is_present():
    """`device` must say what the run USED, not what the box HAS.

    Importing TensorFlow anywhere in the process makes a GPU visible, and
    `_environment` imports it to record its version. Reading "a GPU exists"
    as "this run used one" would stamp `device: gpu` on every LinearSVC
    result — provenance that is worse than none, because it reads as fact.
    """
    from tesseract_repro.ml.experiment import _environment

    env = _environment("drebin")
    assert env["device"] == "cpu"
    assert "gpu_name" not in env, (
        "a scikit-learn run must not claim a GPU it never touched")


def test_the_device_fields_are_present_and_plausible():
    from tesseract_repro.ml.experiment import _environment

    env = _environment("deepdrebin")
    assert env["device"] in {"cpu", "gpu"}
    assert int(env["cpu_count"]) >= 1
    if env["device"] == "gpu":
        assert env["gpu_name"] and int(env["gpu_count"]) >= 1
    # Op determinism is only meaningful once TensorFlow is in play.
    assert env.get("op_determinism") in {None, "true", "false", "unknown"}


def test_forcing_cpu_is_recorded_as_such(monkeypatch):
    """`CUDA_VISIBLE_DEVICES=""` hides a GPU that is physically there.

    That is not the same state as a machine with no GPU, and the difference
    decides whether a number is reproducible — so the empty string has to
    survive into the file rather than being dropped as falsy.
    """
    from tesseract_repro.ml.experiment import _device

    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "")
    assert _device("drebin")["cuda_visible_devices"] == ""


def test_thread_counts_are_recorded_when_pinned(monkeypatch):
    """Thread count fixes the order of floating-point reductions."""
    from tesseract_repro.ml.experiment import _device

    monkeypatch.setenv("OMP_NUM_THREADS", "8")
    assert _device("drebin")["omp_num_threads"] == "8"


def test_an_unpinned_thread_count_is_absent_rather_than_guessed(monkeypatch):
    from tesseract_repro.ml.experiment import _device

    monkeypatch.delenv("OMP_NUM_THREADS", raising=False)
    assert "omp_num_threads" not in _device("drebin")


def test_op_determinism_never_lies(monkeypatch):
    """If the private getter disappears, say "unknown", never "false".

    A wrong `false` would be read as "this run was not pinned, so expect
    drift"; a wrong `false` on a run that WAS pinned hides a real guarantee.
    `unknown` is the only honest answer when the question cannot be asked.
    """
    import builtins

    from tesseract_repro.ml import experiment

    real_import = builtins.__import__

    def boom(name, *a, **kw):
        if name == "tensorflow.python.framework":
            raise ImportError("pretend TensorFlow moved it")
        return real_import(name, *a, **kw)

    monkeypatch.setattr(builtins, "__import__", boom)
    assert experiment._op_determinism() == "unknown"


def test_models_declares_which_backends_use_tensorflow():
    from tesseract_repro.ml import models

    assert models.uses_tensorflow("deepdrebin") is True
    assert models.uses_tensorflow("drebin") is False


# --------------------------------------------------------------------------
# The code stamp — the other half of Error 3
#
# WHY. `results/tables/table1-drebin.csv` was caught holding numbers from two
# code versions at once: its static cells written before the fix that seeds
# both RNGs, its 10-fold cells after it, and nothing in the file saying so.
# The device fields answer "what machine"; these answer "what code".
# --------------------------------------------------------------------------
def test_the_code_hash_is_stable_between_calls():
    from tesseract_repro.ml.experiment import _code_hash

    assert _code_hash() == _code_hash()


def test_the_code_hash_changes_when_a_source_file_changes(tmp_path):
    """Hash the files, not the commit.

    A commit id says nothing about uncommitted edits, and this project has
    already run experiments against a working tree ahead of HEAD.
    """
    from tesseract_repro.ml import experiment

    before = experiment._code_hash()
    scratch = ROOT / "src" / "tesseract_repro" / "_stamp_probe.py"
    try:
        scratch.write_text("# written by a test\n", encoding="utf-8")
        assert experiment._code_hash() != before
    finally:
        scratch.unlink(missing_ok=True)
    assert experiment._code_hash() == before, (
        "removing the file must restore the hash, or it is not a function "
        "of the source alone")


def test_notes_are_not_part_of_the_code_hash():
    """Editing prose must not make every stored result look stale.

    A staleness flag that trips on a note is a flag nobody reads.
    """
    from tesseract_repro.ml import experiment

    before = experiment._code_hash()
    notes = ROOT / "NOTES.md"
    original = notes.read_bytes()
    try:
        notes.write_bytes(original + b"\n<!-- written by a test -->\n")
        assert experiment._code_hash() == before
    finally:
        notes.write_bytes(original)


def test_code_provenance_reports_dirtiness_rather_than_hiding_it():
    from tesseract_repro.ml.experiment import _code_provenance

    info = _code_provenance()
    assert info["hash"]
    if "git_commit" in info:
        assert info["dirty"] in {"true", "false"}, (
            "a commit id on a run made against an edited tree is a false "
            "promise; it has to be recorded as one")


def test_a_result_written_before_the_stamp_existed_still_loads(tmp_path):
    """70 files predate the field. Adding it must not orphan them."""
    import json

    from tesseract_repro.ml.experiment import Results

    legacy = {
        "run": {"name": "legacy-probe", "model": "drebin"},
        "metrics": {"f1": [0.5]}, "n_train": 1, "n_test_periods": 1,
        "train_malware_rate": 0.1, "duration_s": 1.0,
        "environment": {"python": "3.12.16"}, "created": "2026-12-21T00:00:00",
    }
    p = tmp_path / "legacy.json"
    p.write_text(json.dumps(legacy), encoding="utf-8")

    loaded = Results.load(p)
    assert loaded.code == {}, (
        'an unstamped file must read as "unknown", never as "same code"')


def test_the_survey_separates_current_from_stale_from_unstamped(tmp_path):
    import json

    from tesseract_repro.ml.experiment import _code_hash
    from tesseract_repro.report import provenance

    now = _code_hash()
    (tmp_path / "a.json").write_text(json.dumps(
        {"code": {"hash": now, "dirty": "false"}}), encoding="utf-8")
    (tmp_path / "b.json").write_text(json.dumps(
        {"code": {"hash": "0" * 16, "dirty": "false"}}), encoding="utf-8")
    (tmp_path / "c.json").write_text(json.dumps({}), encoding="utf-8")

    sv = provenance.survey(tmp_path)
    assert sv.current == ["a.json"]
    assert sv.stale == ["b.json"]
    assert sv.uncommitted == []
    assert sv.unstamped == ["c.json"]
    assert sv.total == 3


def test_a_run_made_against_an_edited_tree_is_never_called_current(tmp_path):
    """Matching hashes are not enough if the tree was dirty.

    A dirty run's hash describes code that was never committed anywhere, so
    nobody else can check it out and re-run it.
    """
    import json

    from tesseract_repro.ml.experiment import _code_hash
    from tesseract_repro.report import provenance

    (tmp_path / "d.json").write_text(json.dumps(
        {"code": {"hash": _code_hash(), "dirty": "true"}}), encoding="utf-8")

    sv = provenance.survey(tmp_path)
    assert sv.current == [] and sv.uncommitted == ["d.json"]


def test_an_edited_tree_is_not_reported_as_other_code(tmp_path):
    """"Dirty" and "different code" are two facts, and they need two buckets.

    They shared one until the DeepDrebin Table 4 runs landed: the traceability matrix
    announced six runs finished minutes earlier as coming "from other code",
    when their hash was character-for-character the code on disk and the only
    blemish was an uncommitted launcher sitting beside them. A provenance
    report that overstates its own doubt is as useless as one that hides it.
    """
    import json

    from tesseract_repro.ml.experiment import _code_hash
    from tesseract_repro.report import provenance

    (tmp_path / "e.json").write_text(json.dumps(
        {"code": {"hash": _code_hash(), "dirty": "true"}}), encoding="utf-8")

    sv = provenance.survey(tmp_path)
    assert sv.stale == [], (
        "a run whose hash matches the code on disk did not come from other "
        f"code, however dirty the tree was: {sv.stale}")
    assert "1 from other code" not in sv.summary()
    assert "1 from this code but an edited tree" in sv.summary()


def test_the_survey_survives_an_unreadable_file(tmp_path):
    """A file we cannot parse is not a verdict about provenance."""
    from tesseract_repro.report import provenance

    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")
    assert provenance.survey(tmp_path).total == 0
