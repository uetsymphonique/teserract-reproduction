#!/usr/bin/env python
"""Figures 8a and 9a — the EMBER case study (P2 §5.1) on the FULL public set.

What this can and cannot claim
------------------------------
It is **not** a reproduction of P2's numbers, and says so in its own output.
P2 §5.1 reports 255,499 benign and 148,231 malicious for 2017-2018 and gives
no rule for arriving at them; `ember_prepare.py` shows the public data holds
700,000 / 800,000 after de-duplication, and that no union of EMBER's own
splits comes within 107,268 samples of the stated pair. So the sample
MEMBERSHIP cannot be matched.

Everything else can. The month grid is identical (24 months = 3 training +
21 test, which is exactly P2's `AUT(F1, 21m)`), and the two ratios P2 does
state in §5.1 — phi = 0.25 on the training set, and a dataset whose own
ratio stands in for sigma-hat — can be imposed on our larger set. That is
what arm B does, and it is the arm to compare against the published 0.80.

The three arms
--------------
  natural     everything, each month at whatever ratio it has (33%-66%).
              Answers: does the §5.1 trend exist in the full PE domain?
  paper-rate  training forced to phi = 0.25, every test period forced to
              sigma-hat = 0.3672. Answers: with class balance held at P2's
              own figures, how far is 0.80?
  tuned       Algorithm 1 on top of paper-rate: grid-search phi on January
              2017, validate on February and March, then re-run. Answers:
              does phi* = 0.5 reappear, and does AUT rise 0.80 -> 0.83?

The difference between `paper-rate` and the paper is then attributable to
sample membership alone, which is the quantity P2 did not publish.

    experiments/fig08_09_ember.sh                 # all three arms
    experiments/fig08_09_ember.sh --arms natural
"""
from __future__ import annotations

import logging
from datetime import datetime

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import experiment, sampling, tuning
from tesseract_repro.ml.datasets import ember
from tesseract_repro.paper import reference
from tesseract_repro.report import reporting

log = logging.getLogger("fig08_09")

MODEL = "ember-gbdt"
SELECTION = "p2-full"
ARMS = ("natural", "paper-rate", "tuned")

#: P2 §5.1: "data from the first three months". Named rather than derived, so
#: the log says which months were trained on even when the data changes.
#:
#: These must be `datetime.datetime`, NOT `np.datetime64`. `EmberData.t` is
#: an object array of datetimes (the contract `tesseract.temporal` needs), and
#: `object_array == np.datetime64(...)` is False at every position WITHOUT
#: raising. The first version of this constant used datetime64 and selected
#: zero rows in silence; `_tuning_block` now refuses an empty month so the
#: same mistake cannot be quiet twice.
TRAIN_MONTHS = tuple(datetime(2017, m, 1) for m in (1, 2, 3))

SIGMA_HAT = reference.PAPER_EMBER_MW_RATE      # 0.3672


def _config(arm: str, phi: float | None, seed: int) -> experiment.RunConfig:
    return experiment.RunConfig(
        name=f"fig08-ember-{arm}", model=MODEL,
        train_months=len(TRAIN_MONTHS), test_months=1, granularity="month",
        top_k_features=None,           # EMBER is 2,381 dense features already
        train_mw_rate=phi,
        test_mw_rate=None if arm == "natural" else SIGMA_HAT,
        seed=seed)


def _tuning_block(ds, seed: int):
    """January-March 2017, with February and March already at sigma-hat.

    `tuning.search_phi` splits what it is given into ProperTr and Val by
    month and sweeps phi over ProperTr only. It has no notion of a test
    ratio, so C3 has to be imposed on the validation months here, before
    they go in — otherwise phi* would be chosen against months sitting at
    45% and 33% malware while the real test months sit at 36.72%.
    """
    Xs, ys, ts = [], [], []
    for i, month in enumerate(TRAIN_MONTHS):
        sel = ds.t == month
        if not sel.any():
            raise ValueError(
                f"no sample has timestamp {month!r} — the dataset holds "
                f"{type(ds.t[0]).__name__}, so check the comparison types "
                f"before the data")
        X, y, t = np.asarray(ds.X[sel]), ds.y[sel], ds.t[sel]
        if i > 0:                       # month 0 is ProperTr; the rest are Val
            X, y, t = sampling.to_mw_rate(X, y, t, SIGMA_HAT, seed=seed)
        log.info("  %s: n=%d, mw %.2f%%%s", month, len(y), 100 * y.mean(),
                 "  (ProperTr)" if i == 0 else "  (Val, forced to sigma-hat)")
        Xs.append(X), ys.append(y), ts.append(t)
    return np.concatenate(Xs), np.concatenate(ys), np.concatenate(ts)


def _tune(ds, seed: int, force: bool) -> float:
    """Algorithm 1 on EMBER. Returns phi*_F1 and writes the whole grid."""
    out = io.result_path("fig09-ember-grid.csv")
    if out.exists() and not force:
        grid = pd.read_csv(out, float_precision="round_trip")
        phi_star = float(grid.loc[grid["aut_f1"].idxmax(), "phi"])
        log.info("[cache] phi*_F1 = %.2f from %s", phi_star, out.name)
        return phi_star

    log.info("--- Algorithm 1: ProperTr = %s, Val = the other two ---",
             TRAIN_MONTHS[0])
    X, y, t = _tuning_block(ds, seed)
    points = tuning.search_phi(X, y, t, model=MODEL, proper_train_size=1,
                               validation_size=1, granularity="month",
                               mu=0.05, phi_max=1.0, top_k=None, seed=seed)
    grid = pd.DataFrame([p.row() for p in points])
    reporting.emit(grid, "fig09-ember-grid", keys=["phi"])

    phi_star, aut_at, err_at = tuning.pick_phi(points, "f1")
    log.info("phi*_F1 = %.2f (AUT(F1)=%.4f, E=%.4f) — P2 §5.1 reports 0.50",
             phi_star, aut_at, err_at)
    return phi_star


def _periods(res: experiment.Results, arm: str, phi) -> list[dict]:
    m = res.metrics
    return [{"arm": arm, "period": i + 1, "phi": phi,
             "f1": round(m["f1"][i], 6),
             "precision": round(m["precision"][i], 6),
             "recall": round(m["recall"][i], 6),
             "f1_gw": round(m["f1_n"][i], 6)}
            for i in range(len(m["f1"]))]


def main() -> None:
    ap = cli.standard_parser(__doc__, seed=True, force=True)
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=list(ARMS))
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    ds = ember.load_selection(SELECTION)
    log.info("EMBER %s: %d samples, %d months, %.2f%% malware",
             SELECTION, len(ds.y), len(np.unique(ds.t)), 100 * ds.y.mean())

    # Tuning is the expensive half (one fit per grid point), so it is done
    # lazily, immediately before the arm that needs it. Running it up front
    # would hold back the two cheap arms for the better part of an hour.
    phi_of = {"natural": None, "paper-rate": reference.PAPER_EMBER["phi"]}

    rows, summary, results = [], [], {}
    for arm in sorted(args.arms, key=list(ARMS).index):
        if arm == "tuned":
            phi_of["tuned"] = _tune(ds, args.seed, args.force)
        res = experiment.run_cached(ds, _config(arm, phi_of[arm], args.seed),
                                    force=args.force)
        results[arm] = res
        rows += _periods(res, arm, phi_of[arm])
        summary.append({
            "arm": arm, "phi": phi_of[arm],
            "test_mw_rate": None if arm == "natural" else SIGMA_HAT,
            "n_train": res.n_train,
            "train_mw_rate": round(res.train_malware_rate, 6),
            "periods": res.n_test_periods,
            "aut_f1": round(float(tm.aut(res.metrics, "f1")), 6),
            "aut_precision": round(float(tm.aut(res.metrics, "precision")), 6),
            "aut_recall": round(float(tm.aut(res.metrics, "recall")), 6),
            "duration_s": res.duration_s,
        })

    reporting.emit(pd.DataFrame(rows), "fig08-ember", keys=["arm", "period"])
    sm = pd.DataFrame(summary)
    reporting.emit(sm, "fig08-ember-summary", keys=["arm"])

    _plot_decay(results, args.arms)
    _plot_tuning(results)
    _report(sm)


def _plot_decay(results: dict, arms) -> None:
    """Figure 8a: the three metrics over the 21 test periods, one panel each."""
    have = [a for a in arms if a in results]
    fig, axes = plotting.panel(len(have))
    for ax, arm in zip(axes, have):
        m = results[arm].metrics
        x = np.arange(1, len(m["f1"]) + 1)
        for col, label in plotting.METRICS:
            ax.plot(x, m[col], color=theme.SERIES_COLORS[col], linewidth=2,
                    label=f"{label} (mw)")
        ax.set_title(f"EMBER — {arm}", fontsize=9.5)
        ax.set_xlabel("Testing period (month)")
        ax.set_ylim(0, 1.02)
    axes[0].set_ylabel("Score")
    out = plotting.finish(
        fig, "fig08-ember", legend_from=axes[0],
        title="Figure 8a — EMBER time decay on the FULL public dataset "
              "(P2's subset is not reconstructible)")
    print(f"-> {out}")


def _plot_tuning(results: dict) -> None:
    """Figure 9a: mw and gw F1, before and after Algorithm 1."""
    if not {"paper-rate", "tuned"} <= results.keys():
        return
    fig, axes = plotting.panel(1)
    ax = axes[0]
    styles = {"paper-rate": ("-", "σ̂"), "tuned": ("--", "φ*")}
    for arm, (ls, tag) in styles.items():
        m = results[arm].metrics
        x = np.arange(1, len(m["f1"]) + 1)
        ax.plot(x, m["f1"], color=theme.SERIES_COLORS["f1"], linestyle=ls,
                linewidth=2, label=f"F1 (mw, {tag})")
        ax.plot(x, m["f1_n"], color=theme.SERIES_COLORS["precision"],
                linestyle=ls, linewidth=2, alpha=0.8, label=f"F1 (gw, {tag})")
    ax.set_xlabel("Testing period (month)")
    ax.set_ylabel("F1")
    ax.set_ylim(0, 1.02)
    out = plotting.finish(
        fig, "fig09-ember", legend_from=ax,
        title="Figure 9a — EMBER before and after Algorithm 1")
    print(f"-> {out}")


def _report(sm: pd.DataFrame) -> None:
    p = reference.PAPER_EMBER
    print("\n=== EMBER §5.1 — ours against the paper ===")
    print(sm.to_string(index=False))
    base = sm[sm.arm == "paper-rate"]
    tuned = sm[sm.arm == "tuned"]
    if len(base):
        a = float(base.aut_f1.iloc[0])
        print(f"\n  AUT(F1,21m) at P2's own ratios : {a:.4f}"
              f"   paper {p['aut_f1_21m']:.2f}   delta {a - p['aut_f1_21m']:+.4f}")
    if len(tuned) and len(base):
        b = float(tuned.aut_f1.iloc[0])
        print(f"  after Algorithm 1              : {b:.4f}"
              f"   paper {p['aut_f1_21m_tuned']:.2f}   delta "
              f"{b - p['aut_f1_21m_tuned']:+.4f}")
        print(f"  the gain Algorithm 1 buys      : {b - a:+.4f}"
              f"   paper {p['aut_f1_21m_tuned'] - p['aut_f1_21m']:+.2f}")
        print(f"  phi* found                     : {tuned.phi.iloc[0]}"
              f"   paper {p['phi_star']}")
    print("\n  Sample membership is NOT matched and cannot be: see §5.1's "
          "255,499/148,231 against results/tables/ember-selection.csv.")


if __name__ == "__main__":
    main()
