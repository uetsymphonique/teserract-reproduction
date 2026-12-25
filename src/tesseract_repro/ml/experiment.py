"""The time-aware experiment runner.

It wraps the whole chain: split by time -> (feature selection) -> rolling
train/predict -> compute AUT -> write the result, with enough metadata to know
where that result came from.

Every run writes `results/<name>.json` holding both the configuration and the
library versions — without that file an AUT number is just a number with no
provenance.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import platform
import subprocess
import sys
import time
from dataclasses import InitVar, asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------
@dataclass
class RunConfig:
    """A complete description of ONE run, enough to recreate it.

    Every field left as `None`/`UNSET` is resolved to a concrete value by
    `__post_init__` **at construction**, so this object never carries an
    unknown. That matters because it is written straight into
    `results/<name>.json`: a configuration that records "the default" is not
    traceable, since the default may have changed between the run and the
    reading.
    """

    name: str
    model: str
    train_months: int | None = None
    test_months: int | None = None
    granularity: str | None = None
    # UNSET -> take §2.4 (10,000). None -> NO feature selection, chosen
    # deliberately by the caller (the "all features" arm of Figure 2). See
    # `tesseract_repro.settings.Unset`.
    top_k_features: int | None | Unset = UNSET
    start_date: str | None = None
    model_overrides: dict[str, Any] = field(default_factory=dict)
    # Algorithm 1 (§4.3): force the training mw ratio to phi before fitting.
    # None = keep the natural ratio sigma-hat.
    train_mw_rate: float | None = None
    # C3 (§4.1): force the mw ratio of EVERY TEST PERIOD to sigma-hat.
    # None = keep whatever ratio the data has, which is right for the Android
    # dataset (already ~10% a month) and wrong for EMBER, where the monthly
    # ratio swings between 33% and 66%.
    test_mw_rate: float | None = None
    seed: int | None = None
    # Decay-delay strategy (§6.1). None = no retraining (Figure 6);
    # "full_retrain" = Figure 10; "al:1%" … "al:25%" = Figure 11.
    strategy: str | None = None
    # Not serialised: the source configuration used to resolve the fields above.
    settings: InitVar[Settings | None] = None

    def __post_init__(self, settings: Settings | None) -> None:
        st = resolve(settings)
        if self.train_months is None:
            self.train_months = st.train_months
        if self.test_months is None:
            self.test_months = st.test_months
        if self.granularity is None:
            self.granularity = st.granularity
        if self.seed is None:
            self.seed = st.seed
        if self.top_k_features is UNSET:
            self.top_k_features = st.top_k_features


@dataclass
class Results:
    run: RunConfig
    metrics: dict[str, list[float]]
    n_train: int
    n_test_periods: int
    train_malware_rate: float
    duration_s: float
    environment: dict[str, str]
    created: str
    #: Which code produced these numbers. Defaulted, and deliberately last,
    #: so that the 70 result files written before the stamp existed still
    #: load — they simply answer `{}`, which reads as "unknown", not as
    #: "same code".
    code: dict[str, str] = field(default_factory=dict)

    # -- derived -----------------------------------------------------------
    def aut(self, metric: str = "f1") -> float:
        from tesseract import metrics as tm
        return float(tm.aut(self.metrics, metric))

    def aut_windows(self, metric: str = "f1", tau: int = 12) -> list[float]:
        """AUT by observation window tau — exactly the rows of P2's Table 2."""
        from tesseract import metrics as tm
        n = len(self.metrics[metric])
        if n % tau:
            raise ValueError(
                f"the number of test periods ({n}) is not divisible by tau={tau}")
        return [float(v) for v in
                tm.aut_with_observation_window(self.metrics, metric, tau)]

    # -- persistence -------------------------------------------------------
    def save(self, path: Path | None = None) -> Path:
        from tesseract_repro.core import io
        path = io._ensure_parent(
            Path(path or io.result_path(f"{self.run.name}.json")))
        payload = {**asdict(self), "run": asdict(self.run)}
        path.write_text(json.dumps(payload, indent=2, default=_jsonable),
                        encoding="utf-8")
        log.info("wrote %s", path)
        return path

    @classmethod
    def load(cls, path: Path) -> "Results":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        d["run"] = RunConfig(**d["run"])
        return cls(**d)


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"not serialisable: {type(o)}")


#: Thread-count variables that constrain the BLAS and TensorFlow pools.
#: TensorFlow's own getters answer 0 for "let the runtime decide", which
#: records nothing useful, so we store the variables that actually do the
#: constraining. They belong in the provenance because thread count fixes the
#: order in which floating-point reductions are summed: the same run pinned to
#: 8 threads and spread over 96 is not obliged to agree in the last digits.
_THREAD_VARS = ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS",
                "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS")


def _op_determinism() -> str:
    """Whether `tf.config.experimental.enable_op_determinism()` is in force.

    TensorFlow 2.18 ships the setter but no public getter, so this reads the
    private one and answers `"unknown"` rather than guessing if that ever
    moves. A wrong `"false"` would be worse than no answer at all: it would
    make a non-reproducible run look like a checkable one.
    """
    try:
        from tensorflow.python.framework import config as tf_config
        return "true" if tf_config.is_op_determinism_enabled() else "false"
    except Exception:
        return "unknown"


def _device(model: str | None) -> dict[str, str]:
    """Which device this run computed on, and under what determinism setting.

    `model` decides whether the GPU is even relevant: a LinearSVC run is
    scikit-learn on the CPU no matter what hardware the box has, while a
    TensorFlow model silently takes any GPU it can see.
    """
    from tesseract_repro.ml import models

    info: dict[str, str] = {"device": "cpu", "cpu_count": str(os.cpu_count())}

    cvd = os.environ.get("CUDA_VISIBLE_DEVICES")
    if cvd is not None:
        # The empty string is the interesting case: it means a GPU was present
        # and deliberately hidden, which is not the same as no GPU at all.
        info["cuda_visible_devices"] = cvd
    for var in _THREAD_VARS:
        if os.environ.get(var):
            info[var.lower()] = os.environ[var]

    if not (model and models.uses_tensorflow(model)):
        return info

    tf = sys.modules.get("tensorflow")
    if tf is None:                      # not imported: nothing ran through it
        return info
    try:
        gpus = tf.config.list_physical_devices("GPU")
    except Exception:
        return info

    info["op_determinism"] = _op_determinism()
    if not gpus:
        return info
    info["device"] = "gpu"
    info["gpu_count"] = str(len(gpus))
    try:
        detail = tf.config.experimental.get_device_details(gpus[0])
        info["gpu_name"] = str(detail.get("device_name", "?"))
        cc = detail.get("compute_capability")
        if cc:
            info["compute_capability"] = ".".join(str(x) for x in cc)
    except Exception:          # device details are best-effort, never fatal
        pass
    return info


#: The project root, found by walking up from this file. Used only to locate
#: the source trees below; everything here degrades to "unknown" if it is
#: wrong, and nothing raises.
_PROJECT_ROOT = Path(__file__).resolve().parents[3]

#: Source trees whose contents can change a number — our own code and the
#: borrowed code that runs. NOTES.md, README.md and `tests/` are deliberately
#: absent: editing a note must not make every stored result look stale, or
#: the staleness flag stops being read and the stamp is worthless.
_CODE_ROOTS = ("src", "experiments")


def _code_hash() -> str:
    """A digest of every `.py` that can affect a number.

    Hashing the files rather than trusting the git commit, because the commit
    says nothing about uncommitted edits — and this project has already run
    experiments against a working tree that was ahead of HEAD. Paths go into
    the digest as well as contents, so that renaming a module counts as a
    change.
    """
    h = hashlib.sha256()
    for root in _CODE_ROOTS:
        base = _PROJECT_ROOT / root
        if not base.is_dir():
            continue
        for path in sorted(base.rglob("*.py")):
            h.update(str(path.relative_to(_PROJECT_ROOT)).encode())
            h.update(path.read_bytes())
    return h.hexdigest()[:16]


def _git(*args: str) -> str | None:
    """Run a read-only git command, or answer None if that is not possible."""
    try:
        out = subprocess.run(("git", "-C", str(_PROJECT_ROOT), *args),
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def _code_provenance() -> dict[str, str]:
    """Which code produced this result — the other half of Error 3.

    `results/table1-drebin.csv` was found holding numbers from two different
    code versions: its static cells predated the fix that seeds both random
    number generators, its 10-fold cells came after it, and nothing in the
    file said so. The device fields answer "what machine"; these answer
    "what code".

    `dirty` is the field that matters most. A commit id on a run made against
    an edited working tree is a false promise, so it is recorded as such.
    """
    info = {"hash": _code_hash()}
    commit = _git("rev-parse", "--short=12", "HEAD")
    if commit:
        info["git_commit"] = commit
        # Only the source trees count: a run is not made unreproducible by an
        # unsaved paragraph of NOTES.md.
        status = _git("status", "--porcelain", "--", *_CODE_ROOTS)
        info["dirty"] = "true" if status else "false"
    return info


def _environment(model: str | None = None) -> dict[str, str]:
    """Everything about this machine that is allowed to change the numbers.

    Library versions alone are not enough, and this project paid to find out.
    The same code, the same seed and the same versions gave DeepDrebin
    AUT(F1,48m) = 0.4662 on the CPU against 0.4879 and 0.4922 on a Tesla T4 —
    a spread wider than the gap between our numbers and the paper's. A stored
    result that does not name its device cannot be checked by re-running it,
    because a genuine mismatch and a change of hardware look exactly alike.
    """
    import sklearn
    import scipy
    mods = {"python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__}
    try:
        import tensorflow as tf
        mods["tensorflow"] = tf.__version__
    except Exception:          # TF is optional when only Drebin SVM is used
        pass
    mods.update(_device(model))
    return mods


# --------------------------------------------------------------------------
def build_selectors(strategy: str | None) -> list:
    """Translate a strategy name into tesseract Selector objects.

    Kept as a string (rather than passing objects through) so that RunConfig
    stays JSON-serialisable — a run that cannot record its own strategy makes
    its AUT number meaningless.
    """
    if not strategy:
        return []
    from tesseract import selection

    if strategy == "full_retrain":
        # Figure 10: each month appends that month's ENTIRE test data to train.
        return [selection.FullRetrainingSelector()]
    if strategy.startswith("al:"):
        # Figure 11: uncertainty sampling — the n% of points closest to the
        # hyperplane (Drebin, which has decision_function) or with the most
        # uncertain probability (DeepDrebin, which has predict_proba).
        rate = strategy.split(":", 1)[1]
        if rate in ("0%", "0"):
            return []                      # 0% = no retraining
        return [selection.UncertaintySamplingSelector(n=rate)]
    raise ValueError(f"unknown strategy: {strategy!r}")


def run(dataset, cfg: RunConfig, *, save: bool = True,
        settings: Settings | None = None) -> Results:
    """Run one time-aware experiment end to end."""
    from tesseract import evaluation, temporal

    from tesseract_repro.ml import features, models

    t0 = time.time()
    log.info("=== %s | model=%s ===", cfg.name, cfg.model)

    splits = temporal.time_aware_train_test_split(
        dataset.X, dataset.y, dataset.t,
        train_size=cfg.train_months, test_size=cfg.test_months,
        granularity=cfg.granularity, start_date=cfg.start_date)
    X_train, X_tests, y_train, y_tests, t_train, t_tests = splits

    log.info("train=%d samples (malware %.1f%%) | %d test periods",
             len(y_train), 100 * y_train.mean(), len(y_tests))

    # C1: no training sample may be later than the first test sample.
    if not temporal.assert_train_test_temporal_consistency(t_train, t_tests[0]):
        raise AssertionError("constraint C1 violated")

    # C3 applies to each test period SEPARATELY. Downsampling the pooled test
    # set instead would leave the individual months at their own ratios and
    # only fix the average, which is not what the constraint says.
    if cfg.test_mw_rate is not None:
        from tesseract_repro.ml import sampling
        X_tests, y_tests, t_tests = list(X_tests), list(y_tests), list(t_tests)
        before = sum(len(v) for v in y_tests)
        # One period at a time, each slot overwritten as soon as it is
        # resampled. Building the whole new list first would hold both
        # copies of the test matrix at once — on EMBER that is an extra
        # 13 GB of anonymous memory on a shared machine.
        for i in range(len(X_tests)):
            X_tests[i], y_tests[i], t_tests[i] = sampling.to_mw_rate(
                X_tests[i], y_tests[i], t_tests[i], cfg.test_mw_rate,
                seed=cfg.seed, settings=settings)
        after = sum(len(v) for v in y_tests)
        log.info("forcing test delta=%.4f: %d -> %d test samples",
                 cfg.test_mw_rate, before, after)

    # Downsample train to phi BEFORE feature selection: the selector must see
    # exactly the set that will be trained on, otherwise top-k comes from a
    # different distribution.
    if cfg.train_mw_rate is not None:
        from tesseract_repro.ml import sampling
        n0 = len(y_train)
        X_train, y_train, t_train = sampling.to_mw_rate(
            X_train, y_train, t_train, cfg.train_mw_rate, seed=cfg.seed,
            settings=settings)
        log.info("forcing phi=%.2f: train %d -> %d samples (mw %.1f%%)",
                 cfg.train_mw_rate, n0, len(y_train), 100 * y_train.mean())

    if cfg.top_k_features:
        idx = features.fit_selector(X_train, y_train, cfg.top_k_features,
                                    settings=settings)
        X_train = X_train[:, idx]
        X_tests = [x[:, idx] for x in X_tests]

    clf = models.build(cfg.model, **cfg.model_overrides)
    selectors = build_selectors(cfg.strategy)
    if selectors:
        log.info("strategy: %s", cfg.strategy)
    results = evaluation.fit_predict_update(
        clf, X_train, X_tests, y_train, y_tests, t_train, t_tests,
        selectors=selectors)

    metrics = {k: [float(x) for x in v]
               for k, v in results.items()
               if isinstance(v, list) and v and isinstance(v[0], (int, float,
                                                                  np.number))}

    out = Results(
        run=cfg,
        metrics=metrics,
        n_train=int(len(y_train)),
        n_test_periods=len(y_tests),
        train_malware_rate=float(y_train.mean()),
        duration_s=round(time.time() - t0, 1),
        environment=_environment(cfg.model),
        code=_code_provenance(),
        created=datetime.now().isoformat(timespec="seconds"),
    )
    log.info("done in %.0fs — AUT(F1,%dm) = %.4f",
             out.duration_s, out.n_test_periods, out.aut("f1"))
    if save:
        out.save(result_path(cfg.name, settings))
    return out


# --------------------------------------------------------------------------
def result_path(name: str, settings: Settings | None = None) -> Path:
    """The result-file path of a run named `name`.

    The naming rule exists ONLY here. Each script used to assemble
    `config.RESULTS_DIR / f"{tag}.json"` itself, so nowhere could answer the
    question "which run produced this result" — the root of Error 3.
    """
    from tesseract_repro.core import io
    return io.result_path(f"{name}.json", settings)


def run_cached(dataset, cfg: RunConfig, *, force: bool = False,
               save: bool = True,
               settings: Settings | None = None) -> Results:
    """Load an earlier result if it is already on disk, otherwise run `cfg`.

    Merges the two `_run_or_load` copies that used to live separately in
    `fig07_algorithm1` and `fig10_11_delay` with two different naming schemes.
    """
    path = result_path(cfg.name, settings)
    if path.exists() and not force:
        log.info("[cache] %s", cfg.name)
        return Results.load(path)
    return run(dataset, cfg, save=save, settings=settings)


# --------------------------------------------------------------------------
def run_static(model_name: str, X_train, y_train, X_test, y_test, *,
               top_k: int | None | Unset = UNSET,
               model_overrides: dict | None = None,
               settings: Settings | None = None) -> dict[str, float]:
    """One static train/test pass (no rolling over time).

    Used for Table 1 and the spatial-bias figures, where the question is "what
    is the F1 under this layout" rather than "how does performance decay".

    Returns a flat dict: f1/precision/recall for the malware class, and
    f1_n/precision_n/recall_n for the goodware class.
    """
    from tesseract import metrics as tm

    from tesseract_repro.ml import features, models

    # Same rule as `run()`: UNSET -> §2.4 (10,000); None -> all features.
    # This function used to default to 10,000 while `run()` defaulted to None,
    # so one `--top-k` flag meant two things depending on the script. Now
    # there is one rule.
    if top_k is UNSET:
        top_k = resolve(settings).top_k_features
    if top_k:
        idx = features.fit_selector(X_train, y_train, top_k,
                                    settings=settings)
        X_train, X_test = X_train[:, idx], X_test[:, idx]

    clf = models.build(model_name, **(model_overrides or {}))
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    res = tm.calculate_metrics(np.asarray(y_test), np.asarray(y_pred))
    return {k: float(v[0]) for k, v in res.items()
            if isinstance(v, list) and v and isinstance(v[0], (int, float,
                                                               np.number))}
