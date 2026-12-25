"""Configuration as a **value you can pass around**, instead of globals.

WHY THIS FILE EXISTS
--------------------
Before it, `tesseract_repro.config` was a module of constants imported by
11 of 19 other modules, and in **12 places** its values were frozen into
default arguments right at the `def` / `dataclass`:

    def fit_selector(X, y, k: int = config.TOP_K_FEATURES)     # features.py
    def to_mw_rate(..., seed: int = config.SEED)               # sampling.py
    train_months: int = config.TRAIN_MONTHS                    # experiment.py

Python evaluates default arguments **once, when the function is defined**. So:

1.  Assigning `config.TOP_K_FEATURES = 5000` after import does nothing — the
    function still uses 10000. Configuration looks editable but is not.
2.  You cannot run two configurations in one process.
3.  A test that wants to change one parameter has to patch the global module,
    and that patch leaks into other tests depending on run order.
4.  A concrete consequence that actually happened here: `--top-k` carried
    **two meanings** in this project. `experiment.run` defaulted to `None`
    (all features) while `experiment.run_static` and `cli.standard_parser`
    defaulted to 10000. Two runners side by side, each picking its own
    default, drifting apart.

`Settings` is a **frozen** dataclass: evaluated at *call* time, not at
*definition* time; passable down the stack; branched locally with `.evolve()`
without disturbing anyone else.

USAGE
-----
    from tesseract_repro.settings import Settings, defaults

    st = defaults()                                # P2's standard configuration
    st2 = st.evolve(top_k_features=None, seed=7)   # a private branch; st unchanged

Library functions take `settings: Settings | None = None` and resolve it with
`resolve(settings)`. The defaults behave exactly as before, except they are now
read **at the moment of the call**, so they can be patched and passed.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["Settings", "defaults", "resolve", "set_defaults", "UNSET", "Unset"]


class Unset:
    """The value "nothing was said" — deliberately distinct from `None`.

    Needed because in this project `None` already carries a real meaning: for
    `top_k_features`, `None` = **use every feature** (the "all features" arm of
    Figure 2). If `None` meant both "no feature selection" and "I passed
    nothing", the two intents would be indistinguishable — which is exactly how
    `--top-k` grew two meanings.

    So: `UNSET` -> take it from `Settings` (10,000 by default, per §2.4);
    `None` -> no feature selection, chosen deliberately by the caller.
    """

    _inst = None

    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst

    def __repr__(self) -> str:
        return "UNSET"

    def __bool__(self) -> bool:
        raise TypeError(
            "UNSET has no truth value — compare with `x is UNSET`. "
            "Writing `if top_k:` on an unresolved value is a bug.")


UNSET = Unset()

_ROOT = Path(__file__).resolve().parents[2]          # .../codespace


def _frozen(d: Mapping[str, Any]) -> Mapping[str, Any]:
    """Lock a dict so `Settings` is genuinely immutable.

    Without this, `st.drebin_params["C"] = 99` would still work, and two
    `Settings` sharing one dict would affect each other — the very global-state
    disease this file exists to cure.
    """
    return MappingProxyType(dict(d))


@dataclass(frozen=True)
class Settings:
    """Everything that controls HOW an experiment is run.

    It holds no numbers published by the paper (see `tesseract_repro.paper.
    reference`) and no per-figure sweep layouts (see
    `tesseract_repro.paper.grids`).
    """

    # --- paths ------------------------------------------------------------
    root: Path = _ROOT
    data_dir: Path = _ROOT / "data"
    cache_dir: Path = _ROOT / "cache"
    results_dir: Path = _ROOT / "results"

    # --- P2's time protocol (§2.3, §4.1) ----------------------------------
    train_months: int = 12
    test_months: int = 1
    granularity: str = "month"

    # --- feature space and class ratio ------------------------------------
    top_k_features: int | None = 10_000   # §2.4, selected by largest |w|
    malware_rate: float = 0.10            # sigma-hat ~ 10%, constraint C3 (§4.1)

    seed: int = 0

    # --- model hyper-parameters, verbatim from Appendix A.1 ---------------
    drebin_params: Mapping[str, Any] = field(
        default_factory=lambda: _frozen({"C": 1.0, "dual": "auto",
                                         "max_iter": 5000}))
    deepdrebin_params: Mapping[str, Any] = field(
        default_factory=lambda: _frozen({
            "hidden_units": (200, 200), "dropout": 0.5, "epochs": 10,
            "batch_size": 64, "learning_rate": 0.05, "optimizer": "sgd"}))

    # LightGBM for the EMBER case study (P2 §5.1 uses GBDT "in line with the
    # EMBER study's methods"). These are not retyped from any paper: they
    # were read out of the parameter block that `ember_model_2018.txt` — the
    # model EMBER actually published — carries inside it.
    #
    # One correction to that block. It records `num_iterations: 100`, but the
    # file holds 1000 trees: `lgb.train`'s `num_boost_round` argument never
    # reaches the dumped parameters, so the tree count is the evidence and
    # the recorded value is the stale default.
    #
    # `deterministic` and `force_row_wise` are OURS, not EMBER's. Without
    # them LightGBM's histogram reductions depend on the thread count, which
    # this project has already measured as a real source of disagreement
    # (the thread probes). Fixing them costs some speed and buys a number
    # that does not move when the machine is busy.
    ember_params: Mapping[str, Any] = field(
        default_factory=lambda: _frozen({
            "boosting": "gbdt", "objective": "binary",
            "num_iterations": 1000, "learning_rate": 0.05,
            "num_leaves": 2048, "max_depth": 15,
            "min_data_in_leaf": 50, "feature_fraction": 0.5,
            "bagging_fraction": 1.0,
            "deterministic": True, "force_row_wise": True,
            "num_threads": 16, "verbosity": -1}))

    # --- derived paths ----------------------------------------------------
    @property
    def android_dir(self) -> Path:
        return self.data_dir / "android-259k"

    @property
    def ember_dir(self) -> Path:
        return self.data_dir / "ember"

    def evolve(self, **changes) -> "Settings":
        """A modified copy. The original is untouched.

        For a local configuration branch: `st.evolve(seed=1)` inside a seed
        sweep, instead of assigning to a global and forgetting to put it back.
        """
        for k in changes:
            if k.endswith("_params") and changes[k] is not None:
                changes[k] = _frozen(changes[k])
        return dataclasses.replace(self, **changes)

    def ensure_dirs(self) -> "Settings":
        """Create `cache/` and `results/` if they do not exist.

        Kept out of import time **on purpose**: the old `tesseract_repro.config`
        called `mkdir()` at module level, which meant that merely running
        `import tesseract_repro.core.config` created directories on disk. A
        library should have no side effects when imported — it makes `--help`,
        test collection, and even pyflakes touch the filesystem.
        """
        for d in (self.cache_dir, self.results_dir):
            d.mkdir(parents=True, exist_ok=True)
        return self


_DEFAULTS = Settings()


def defaults() -> Settings:
    """The project's current standard configuration."""
    return _DEFAULTS


def set_defaults(st: Settings) -> Settings:
    """Replace the standard configuration. Returns the old one, so it can be restored.

    For script entry points and tests only. Library code must **pass**
    `Settings` down rather than call this.
    """
    global _DEFAULTS
    old, _DEFAULTS = _DEFAULTS, st
    return old


def resolve(st: Settings | None) -> Settings:
    """`st` if one was passed, otherwise the standard configuration — read at CALL time."""
    return _DEFAULTS if st is None else st
