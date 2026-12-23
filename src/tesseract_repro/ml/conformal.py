"""Inductive conformal evaluation (ICE) for the rejection mechanism — P2 §6.1, Figure 12.

A vectorised re-implementation of `tesseract.transcendent`. The semantics are
UNCHANGED, and verified to match the original value for value (see tests).

WHY IT WAS REWRITTEN — cost, not semantics
-------------------------------------------
The original uses nested Python loops:

  * `get_svm_ncms` calls `decision_function(single_x)` **one row at a time**
    (~260,000 sklearn calls on a sparse matrix for the 48 test months);
  * `compute_single_cred_p_value` scans the **whole** calibration NCM array
    for **every** test point -> ~260,000 x 14,000 ~ 3.6 billion comparisons.

Here: one `decision_function` call per month, and `np.searchsorted` over the
per-class sorted calibration NCM array — O(n log n) instead of O(n*m).

DEFINITIONS (copied from the original code)
-------------------------------------------
The NCM of a point x with label y (the true label when calibrating, the
predicted label at test time):

    ncm = -decision(x)  if y = 1 (malware)
    ncm = +decision(x)  if y = 0 (goodware)

so the more *conforming* a point is, the smaller its NCM.

The credibility p-value of a test point (ncm_t, y_t):

    p = |{i : y_cal[i] = y_t and ncm_cal[i] >= ncm_t}| / |{i : y_cal[i] = y_t}|

Note the `>=`, not `>` — the original uses `>=`, so a test point whose NCM
ties a calibration point still counts. A small difference, but it shifts the
result if implemented wrongly.

THRESHOLDS: we use QUANTILES, not a random search
--------------------------------------------------
P2 states no threshold value. The released code finds thresholds by random
search (`find_random_search_thresholds_with_constraints`), and that function
seeds `np.random.seed` from **`os.urandom`** (transcendent.py:1127-1130) —
irreproducible by construction. So we use a quantile threshold on the
calibration p-values: deterministic, a single parameter (the target rejection
rate), and sweepable.
"""
from __future__ import annotations

import numpy as np

__all__ = ["svm_ncm", "cred_p_values", "quantile_thresholds", "keep_mask"]


def svm_ncm(decision: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """NCM from the distance to the hyperplane. Sign flipped for malware."""
    decision = np.asarray(decision, dtype=float)
    labels = np.asarray(labels)
    if not np.isin(labels, (0, 1)).all():
        raise ValueError("only binary 0/1 classification is supported")
    return np.where(labels == 1, -decision, decision)


def cred_p_values(cal_ncms: np.ndarray, cal_y: np.ndarray,
                  test_ncms: np.ndarray, test_labels: np.ndarray
                  ) -> np.ndarray:
    """Credibility p-values, computed per class, vectorised with searchsorted."""
    cal_ncms = np.asarray(cal_ncms, dtype=float)
    cal_y = np.asarray(cal_y)
    test_ncms = np.asarray(test_ncms, dtype=float)
    test_labels = np.asarray(test_labels)

    if set(np.unique(cal_y).tolist()) != {0, 1}:
        raise ValueError("the calibration set must contain both classes")

    out = np.empty(len(test_ncms), dtype=float)
    for cls in (0, 1):
        pool = np.sort(cal_ncms[cal_y == cls])        # ascending
        sel = test_labels == cls
        if not sel.any():
            continue
        # count of elements >= ncm_t  ==  len(pool) - left insertion point
        ge = len(pool) - np.searchsorted(pool, test_ncms[sel], side="left")
        out[sel] = ge / len(pool)
    return out


def quantile_thresholds(cal_p: np.ndarray, cal_labels: np.ndarray,
                        reject_rate: float) -> dict[str, float]:
    """Per-class p-value thresholds that reject exactly `reject_rate` of calibration.

    Returns a dict keyed 'mw'/'gw', as `transcendent.apply_threshold` expects.
    """
    if not 0.0 <= reject_rate < 1.0:
        raise ValueError("reject_rate must lie in [0, 1)")
    cal_p = np.asarray(cal_p, dtype=float)
    cal_labels = np.asarray(cal_labels)
    out = {}
    for cls, key in ((1, "mw"), (0, "gw")):
        pool = cal_p[cal_labels == cls]
        out[key] = float(np.quantile(pool, reject_rate)) if len(pool) else 0.0
    return out


def keep_mask(test_p: np.ndarray, test_labels: np.ndarray,
              thresholds: dict[str, float]) -> np.ndarray:
    """True = keep. A point whose p-value is BELOW its class threshold is quarantined.

    Same convention as `transcendent.apply_threshold`: the threshold is chosen
    by the **predicted** label, not the true one — at test time the true label
    is not known.
    """
    test_p = np.asarray(test_p, dtype=float)
    test_labels = np.asarray(test_labels)
    thr = np.where(test_labels == 1, thresholds["mw"], thresholds["gw"])
    return test_p >= thr
