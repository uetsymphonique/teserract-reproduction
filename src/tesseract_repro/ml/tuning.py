"""P2's Algorithm 1 (§4.3) — searching for the training malware ratio phi.

The optimisation problem (P2, equation 5):

    maximise_phi {P}   subject to   E <= E_max

where P is one of {F1, Precision, Recall} of the **malware class**, and each
objective has its own error definition (§4.3):

    P = F1        -> E = 1 - Accuracy      (penalises both FP and FN)
    P = Precision -> E = FNR               (the error is malware missed)
    P = Recall    -> E = FPR               (the error is goodware flagged)

`tesseract.metrics.error_rate` already implements those three definitions, so
we reuse it.

WHY NOT `tesseract.spatial.search_optimal_train_ratio`
-------------------------------------------------------
The released source has a function with the same purpose, but it implements
the **conference version (P1)**, not Algorithm 1 as P2 describes it. Five
divergences, compared line by line:

1.  **Search domain.** P2 §4.3 says explicitly: "we relax the constraint on
    line 6 from (sigma-hat <= phi <= 0.5) to a broader range of
    (mu <= phi <= 1.0)". But the released function defaults to
    `end_tr_rate=0.6`, and `tr_proportions = np.arange(start, end+step, step)`
    -> the grid stops at 0.60. **With its default arguments this function
    cannot find the phi*_Rec = 0.95 that P2's own Table 3 publishes.**

2.  **Prioritising uncertain points.** P2 §4.3: "we prioritize the most
    uncertain points (e.g., points close to the decision boundary of the SVM)"
    when downsampling goodware. But `downsample_to_rate(y, ...)` only receives
    the **label array** — no X, no classifier. It *cannot* prioritise by
    distance to the hyperplane. In practice it samples uniformly at random.

3.  **Feature space.** The released function trains on all ~2.66 million
    features, whereas §2.4 says every subsequent experiment uses top-10k.

4.  **Unseeded RNG.** It samples with Python's `random.sample`, and the line
    `random.seed(33)` is commented out at `spatial.py:257`. See
    `tesseract_repro.ml.sampling`.

5.  **Selection rule.** `find_optimal_train_ratio` sorts AUT descending and
    returns the first point meeting the error bound — it skips the
    phi* = sigma-hat initialisation on line 5 and the "replace only if
    *better*" condition on line 11 of Algorithm 1.

So this module transcribes Algorithm 1's pseudocode directly, with seeding and
with top-k. Point 2 (prioritising uncertain points) **we do not implement
either** — and we say so plainly, because the paper does not describe it in
enough detail to reproduce: it does not say which classifier the distances
come from, at which round it is trained, or what happens when a change in phi
moves the hyperplane. We sample uniformly, exactly as the released code does.

ONE GRID PASS, THREE ANSWERS
-----------------------------
The released code re-runs the whole grid for each objective (3 x 19 trainings).
That is unnecessary: for each phi, one training yields tp/fp/tn/fn, from which
all three AUTs and all three error rates follow. We train 19 times, not 57.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

import numpy as np

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)

__all__ = ["TARGETS", "EMAX", "GridPoint", "search_phi", "pick_phi"]

TARGETS = ("f1", "precision", "recall")

# P2 §4.4: "Emax = 5% for phi*_Rec, 10% for phi*_F1, 15% for phi*_Prec".
EMAX: dict[str, float] = {"f1": 0.10, "precision": 0.15, "recall": 0.05}


@dataclass
class GridPoint:
    """One point of the phi grid, with all three metrics and all three errors."""
    phi: float                      # the mw ratio asked for
    phi_actual: float               # the mw ratio actually achieved
    n_train: int
    n_mw: int
    n_gw: int
    aut: dict[str, float] = field(default_factory=dict)
    error: dict[str, float] = field(default_factory=dict)
    is_baseline: bool = False       # True for the phi = sigma-hat start point (line 5)

    def row(self) -> dict:
        return {"phi": self.phi, "phi_actual": round(self.phi_actual, 4),
                "n_train": self.n_train, "n_mw": self.n_mw, "n_gw": self.n_gw,
                "is_baseline": self.is_baseline,
                **{f"aut_{m}": round(self.aut[m], 4) for m in TARGETS},
                **{f"err_{m}": round(self.error[m], 4) for m in TARGETS}}


def _evaluate(model: str, X_tr, y_tr, t_tr, X_vals, y_vals, t_vals,
              model_overrides: dict | None = None) -> tuple[dict, dict]:
    """Train once; return (AUT, error) for all three objectives."""
    from tesseract import evaluation, metrics as tm

    from tesseract_repro.ml import models

    clf = models.build(model, **(model_overrides or {}))
    res = evaluation.fit_predict_update(
        clf, X_tr, list(X_vals), y_tr, list(y_vals), t_tr, list(t_vals))
    return ({m: float(tm.aut(res, m)) for m in TARGETS},
            {m: float(tm.error_rate(res, m)) for m in TARGETS})


def search_phi(X, y, t, *, model: str,
               proper_train_size: int = 8,
               validation_size: int = 1,
               granularity: str | None = None,
               mu: float = 0.05,
               phi_max: float = 1.0,
               top_k: int | None | Unset = UNSET,
               seed: int | None = None,
               model_overrides: dict | None = None,
               settings: Settings | None = None) -> list[GridPoint]:
    """Algorithm 1's initialisation and grid search (lines 1-10).

    `X, y, t` is the **entire training set** Tr (for example the 12 months of
    2014). The function splits it itself into ProperTr (the first
    `proper_train_size` months) and Val (the rest, cut into slices of
    `validation_size` months) — exactly lines 1-2.

    The 8 + 4 month default matches P2's Figure 7 caption: "the final four
    months of data in the training set are utilized as the validation set".

    Returns the list of grid points; the first element is the
    phi = sigma-hat start point (line 5).
    """
    from tesseract import temporal

    from tesseract_repro.ml import features, sampling

    st = resolve(settings)
    if granularity is None:
        granularity = st.granularity
    if seed is None:
        seed = st.seed
    if top_k is UNSET:
        top_k = st.top_k_features

    # --- lines 1-2: split ProperTr / Val along time ----------------------
    Xp, X_vals, yp, y_vals, tp, t_vals = temporal.time_aware_train_test_split(
        X, y, t, train_size=proper_train_size, test_size=validation_size,
        granularity=granularity)

    if not temporal.assert_train_test_temporal_consistency(tp, t_vals[0]):
        raise AssertionError("C1 violated between ProperTr and Val")

    # --- line 1: force delta = sigma-hat on Val (constraint C3) ----------
    # The natural rate is already ~10%, so this is usually a no-op, but
    # Algorithm 1 demands it explicitly, so we do it and log it if it bites.
    for i in range(len(y_vals)):
        before = len(y_vals[i])
        X_vals[i], y_vals[i], t_vals[i] = sampling.to_mw_rate(
            X_vals[i], y_vals[i], t_vals[i], st.malware_rate, seed=seed)
        if len(y_vals[i]) != before:
            log.info("  Val[%d]: %d -> %d samples to reach delta=sigma-hat", i, before,
                     len(y_vals[i]))

    log.info("ProperTr=%d samples (mw %.1f%%) | Val=%d slices, %d samples (mw %.1f%%)",
             len(yp), 100 * yp.mean(), len(y_vals),
             sum(len(v) for v in y_vals),
             100 * np.mean([v.mean() for v in y_vals]))

    # --- select features ONCE on ProperTr --------------------------------
    # Deliberate: re-selecting per phi would make phi change the feature space
    # and the class distribution at once, and its effect would no longer be
    # separable.
    if top_k:
        idx = features.fit_selector(Xp, yp, top_k)
        Xp = Xp[:, idx]
        X_vals = [v[:, idx] for v in X_vals]

    points: list[GridPoint] = []

    # --- lines 3-5: initialise with the natural ratio sigma-hat ----------
    aut, err = _evaluate(model, Xp, yp, tp, X_vals, y_vals, t_vals,
                         model_overrides)
    points.append(GridPoint(
        phi=float(yp.mean()), phi_actual=float(yp.mean()), n_train=len(yp),
        n_mw=int(yp.sum()), n_gw=int((yp == 0).sum()),
        aut=aut, error=err, is_baseline=True))
    log.info("  sigma-hat = %.3f -> AUT(F1)=%.4f  E(F1)=%.4f",
             yp.mean(), aut["f1"], err["f1"])

    # --- lines 6-10: grid search -----------------------------------------
    grid = np.arange(mu, phi_max, mu)
    for phi in grid:
        phi = round(float(phi), 10)
        Xg, yg, tg = sampling.to_mw_rate(Xp, yp, tp, phi, seed=seed)
        if int(yg.sum()) != int(yp.sum()):
            # Algorithm 1 line 7 downsamples *goodware* only. If mw is cut
            # too, phi has exceeded what the set can supply; log it rather
            # than stay silent.
            log.warning("  phi=%.2f: mw was cut %d -> %d (not gw alone)",
                        phi, int(yp.sum()), int(yg.sum()))
        aut, err = _evaluate(model, Xg, yg, tg, X_vals, y_vals, t_vals,
                             model_overrides)
        points.append(GridPoint(
            phi=phi, phi_actual=float(yg.mean()), n_train=len(yg),
            n_mw=int(yg.sum()), n_gw=int((yg == 0).sum()),
            aut=aut, error=err))
        log.info("  phi=%.2f (n=%6d, mw %.1f%%) -> AUT F1=%.4f Pr=%.4f Rec=%.4f"
                 " | E F1=%.4f Pr=%.4f Rec=%.4f", phi, len(yg),
                 100 * yg.mean(), aut["f1"], aut["precision"], aut["recall"],
                 err["f1"], err["precision"], err["recall"])
    return points


def pick_phi(points: list[GridPoint], target: str,
             emax: float | None = None) -> tuple[float, float, float]:
    """Lines 5 and 11-14 of Algorithm 1: choose phi* for one objective.

    Start from the sigma-hat point and replace it only when a grid point is
    **genuinely better** and meets the error bound. This is where we differ
    from the released `find_optimal_train_ratio`, which merely sorts AUT
    descending and takes the first admissible point.

    Returns (phi*, the AUT at phi*, the error at phi*).
    """
    if target not in TARGETS:
        raise ValueError(f"invalid objective: {target}")
    emax = EMAX[target] if emax is None else emax

    base = next(p for p in points if p.is_baseline)
    best_phi, best_p, best_e = base.phi, base.aut[target], base.error[target]

    for p in points:
        if p.is_baseline:
            continue
        if p.aut[target] > best_p and p.error[target] <= emax:
            best_phi, best_p, best_e = p.phi, p.aut[target], p.error[target]
    return best_phi, best_p, best_e
