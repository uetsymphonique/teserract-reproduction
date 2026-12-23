"""Compatibility shim — the old constant names, now derived from `settings`.

The source of truth moved to `tesseract_repro.settings.Settings`, a frozen
dataclass that can be passed down the stack. This module survives so that old
code saying `config.SEED`, `config.RESULTS_DIR` … does not break, and because
paths really are constants of the machine we run on, so reading them through
here is still reasonable.

**Do not add anything new here.** Run parameters -> `tesseract_repro.settings`;
the sweep grid of a figure -> `tesseract_repro.paper.grids`; numbers the paper
publishes -> `tesseract_repro.paper.reference`.

Difference from the old version: this file no longer calls `mkdir()` at import
time. Call `settings.defaults().ensure_dirs()` at the entry point, or let
`tesseract_repro.core.io` create the parent directory when it writes.

Caveat worth knowing: the snapshot below is taken **at import time**, so
`settings.set_defaults(...)` has no effect on anything that reads these names.
That is why `experiments/` no longer uses this module at all — see
`tests/test_script_conventions.py`.
"""
from __future__ import annotations

from tesseract_repro.paper import grids as _grids
from tesseract_repro.settings import defaults as _defaults

_ST = _defaults()

# --- Paths -----------------------------------------------------------------
ROOT        = _ST.root
DATA_DIR    = _ST.data_dir
ANDROID_DIR = _ST.android_dir
EMBER_DIR   = _ST.ember_dir
CACHE_DIR   = _ST.cache_dir
RESULTS_DIR = _ST.results_dir

SEED = _ST.seed

# --- P2's time protocol (§2.3, §4.1) ---------------------------------------
TRAIN_MONTHS = _ST.train_months
TEST_MONTHS  = _ST.test_months
GRANULARITY  = _ST.granularity

TOP_K_FEATURES = _ST.top_k_features     # §2.4 — selected by largest SVM |w|
MALWARE_RATE   = _ST.malware_rate       # sigma-hat ~ 10%, constraint C3 (§4.1)

# --- Hyper-parameters, verbatim from P2 Appendix A.1 -----------------------
DREBIN_PARAMS     = dict(_ST.drebin_params)
DEEPDREBIN_PARAMS = dict(_ST.deepdrebin_params)

# --- Sweep grids: moved to tesseract_repro.paper.grids, aliased for old code
MW_RATES          = _grids.MW_RATES
AL_RATES          = _grids.AL_RATES
TABLE1_SETTINGS   = _grids.TABLE1_SETTINGS
TABLE1_ROW_LABELS = _grids.TABLE1_ROW_LABELS
