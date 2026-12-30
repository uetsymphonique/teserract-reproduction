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
  sigma       C3 enforced on the test side only; training keeps its own
              ratio. This is Algorithm 1's TRUE baseline: "what you get
              without tuning phi".
  paper-rate  training forced to phi = 0.25, every test period forced to
              sigma-hat = 0.3672. Answers: with class balance held at P2's
              own figures, how far is 0.80?
  tuned       Algorithm 1 on top of `sigma`: grid-search phi on January
              2017, validate on February and March, then re-run. Answers:
              does phi* = 0.5 reappear, and does AUT rise by P2's +0.03?

Why `sigma` and `paper-rate` are both here. P2's "before" and our "before"
are not the same run. P2's training set happened to hold 25% malware, so
its sigma-hat IS 0.25 and its two numbers (0.80 before, 0.83 after) are
"sigma-hat" and "phi*". Our training block holds 49.1%, so pinning phi to
0.25 is NOT our sigma-hat — it is an imitation of P2's starting point.
Measuring Algorithm 1's gain against it would be measuring the gain of a
tuning step that had already been applied.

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
ARMS = ("natural", "sigma", "paper-rate", "tuned")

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


def _phi_star(grid: pd.DataFrame, target: str = "f1") -> float:
    """Algorithm 1 lines 11-14, read off the stored grid.

    It exists so the cached path and the fresh path cannot disagree. The
    first version took a plain `idxmax` when reading from cache and the
    error bound only when running fresh — two definitions of phi* inside
    one function. `_tune` asserts this agrees with `tuning.pick_phi`, which
    stays the project's canonical implementation.
    """
    emax = tuning.EMAX[target]
    base = grid[grid["is_baseline"]].iloc[0]
    ok = grid[(~grid["is_baseline"])
              & (grid[f"aut_{target}"] > base[f"aut_{target}"])
              & (grid[f"err_{target}"] <= emax)]
    if not len(ok):
        return float(base["phi"])
    return float(ok.loc[ok[f"aut_{target}"].idxmax(), "phi"])


def _tune(ds, seed: int, force: bool) -> float:
    """Algorithm 1 on EMBER. Returns phi*_F1 and writes the whole grid."""
    out = io.result_path("fig09-ember-grid.csv")
    if out.exists() and not force:
        grid = pd.read_csv(out, float_precision="round_trip")
        phi_star = _phi_star(grid)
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
    if abs(_phi_star(grid) - phi_star) > 1e-9:
        raise AssertionError(
            f"phi* disagrees: pick_phi says {phi_star}, the stored grid "
            f"says {_phi_star(grid)}")
    log.info("phi*_F1 = %.2f (AUT(F1)=%.4f, E=%.4f) — P2 §5.1 reports 0.50",
             phi_star, aut_at, err_at)
    return phi_star


def _periods(res: experiment.Results, arm: str, phi) -> list[dict]:
    """One row per test period, carrying all SIX series of Figure 8a.

    The goodware half was computed by `experiment.run` all along and stored
    under the `_n` (negative class) keys; the first version of this function
    simply forgot to read three of them, so the figure showed 3 of the
    paper's 7 series while the numbers sat finished in the run JSONs. Nothing
    is recomputed here.
    """
    m = res.metrics
    return [{"arm": arm, "period": i + 1, "phi": phi,
             "f1": round(m["f1"][i], 6),
             "precision": round(m["precision"][i], 6),
             "recall": round(m["recall"][i], 6),
             "f1_gw": round(m["f1_n"][i], 6),
             "precision_gw": round(m["precision_n"][i], 6),
             "recall_gw": round(m["recall_n"][i], 6)}
            for i in range(len(m["f1"]))]


def main() -> None:
    ap = cli.standard_parser(__doc__, seed=True, force=True, replot=True)
    ap.add_argument("--arms", nargs="+", default=list(ARMS), choices=list(ARMS))
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    ds = None if args.replot else ember.load_selection(SELECTION)
    if ds is not None:
        log.info("EMBER %s: %d samples, %d months, %.2f%% malware",
                 SELECTION, len(ds.y), len(np.unique(ds.t)),
                 100 * ds.y.mean())

    # Tuning is the expensive half (one fit per grid point), so it is done
    # lazily, immediately before the arm that needs it. Running it up front
    # would hold back the two cheap arms for the better part of an hour.
    phi_of = {"natural": None, "sigma": None,
              "paper-rate": reference.PAPER_EMBER["phi"]}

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
            "aut_f1_gw": round(float(tm.aut(res.metrics, "f1_n")), 6),
            "aut_precision_gw": round(float(tm.aut(res.metrics,
                                                   "precision_n")), 6),
            "aut_recall_gw": round(float(tm.aut(res.metrics, "recall_n")), 6),
            "duration_s": res.duration_s,
        })

    reporting.emit(pd.DataFrame(rows), "fig08-ember", keys=["arm", "period"])
    sm = pd.DataFrame(summary)
    reporting.emit(sm, "fig08-ember-summary", keys=["arm"])

    _plot_decay(results, args.arms)
    _plot_tuning(results)
    _report(sm)


def _integer_months(ax) -> None:
    """A test period is the 1st month, the 2nd — never the 2.5th."""
    from matplotlib.ticker import MaxNLocator
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))


def _tenfold_f1() -> float | None:
    """Figure 8a's seventh series, if `fig08_tenfold_ember.py` has been run.

    P2 draws `F1 (10-fold CV)` as a flat line across the whole x-axis: a
    10-fold CV has no notion of a test period, so the one number it produces
    is the same at every month. The gap between that line and the decaying
    mw-F1 curve IS the paper's argument, which is why it is worth the five
    hours the run costs.

    Returns None when the CSV is absent, so the figure still builds with six
    series instead of failing. Reading it here rather than recomputing keeps
    the expensive run and the cheap plot in separate scripts.
    """
    path = io.result_path("fig08-ember-tenfold-sigma-mean.csv")
    if not path.exists():
        log.info("no 10-fold CSV at %s — plotting 6 of Figure 8a's 7 series",
                 path.name)
        return None
    return float(pd.read_csv(path, float_precision="round_trip").f1.iloc[0])


def _plot_decay(results: dict, arms) -> None:
    """Figure 8a: the three metrics over the 21 test periods, one panel each."""
    have = [a for a in arms if a in results]
    tenfold = _tenfold_f1()
    fig, axes = plotting.panel(len(have))
    for ax, arm in zip(axes, have):
        m = results[arm].metrics
        x = np.arange(1, len(m["f1"]) + 1)
        for col, label in plotting.METRICS:
            ax.plot(x, m[col], color=theme.SERIES_COLORS[col], linewidth=2,
                    label=f"{label} (mw)")
        # The goodware half of Figure 8a's legend, dotted in the same hue so
        # a reader pairs each gw line with its mw line. On a near-balanced
        # dataset (EMBER is 53% malware) the gw lines do NOT sit flat near
        # 1.0 the way they do on the 10%-malware Android set -- they fall
        # into the same band as the mw lines and drop at the same January
        # 2018 cliff. The drift is in the data, not in one class's priors.
        for col, label in plotting.METRICS:
            ax.plot(x, m[f"{col}_n"], color=theme.SERIES_COLORS[col],
                    linewidth=1.5, linestyle=":", alpha=0.75,
                    label=f"{label} (gw)")
        if tenfold is not None:
            # Grey, not a fourth hue: this is a baseline that recedes, which
            # is the documented purpose of TUNING_COLORS["baseline"]. Drawing
            # it in a series colour would claim it is a peer measurement, and
            # it is not -- it is what the same classifier scores when the
            # time axis is shuffled away.
            ax.axhline(tenfold, color=theme.TUNING_COLORS["baseline"],
                       linewidth=1.5, linestyle="--",
                       label=f"F1 (10-fold CV) = {tenfold:.4f}")
        ax.set_title(f"EMBER — {arm}", fontsize=9.5)
        ax.set_xlabel("Testing period (month)")
        ax.set_ylim(0, 1.02)
        _integer_months(ax)
    axes[0].set_ylabel("Score")
    # Seven entries, so seven columns: at the default six the legend wrapped
    # to a second row and sat on top of "Testing period (month)" in three of
    # the four panels. `legend_y` then has to drop to clear the x-label --
    # exactly the adjustment `plotting.finish`'s docstring warns about.
    out = plotting.finish(
        fig, "fig08-ember", legend_from=axes[0],
        legend_cols=7, legend_y=-0.15,
        title="EMBER time decay on the FULL public dataset "
              "(P2's subset is not reconstructible)")
    print(f"-> {out}")


def _plot_tuning(results: dict) -> None:
    """Figure 9a: mw and gw F1, before and after Algorithm 1."""
    if not {"sigma", "tuned"} <= results.keys():
        return
    fig, axes = plotting.panel(1)
    ax = axes[0]
    styles = {"sigma": ("-", "σ̂"), "tuned": ("--", "φ*")}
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
    _integer_months(ax)
    out = plotting.finish(
        fig, "fig09-ember", legend_from=ax,
        title="EMBER before and after Algorithm 1")
    print(f"-> {out}")


def _report(sm: pd.DataFrame) -> None:
    p = reference.PAPER_EMBER
    print("\n=== EMBER §5.1 — ours against the paper ===")
    print(sm.to_string(index=False))
    def _aut_of(arm):
        row = sm[sm.arm == arm]
        return float(row.aut_f1.iloc[0]) if len(row) else None

    pr, sig, tu = _aut_of("paper-rate"), _aut_of("sigma"), _aut_of("tuned")
    if pr is not None:
        print(f"\n  at P2's own ratios (phi=0.25)  : {pr:.4f}"
              f"   paper {p['aut_f1_21m']:.2f}   delta {pr - p['aut_f1_21m']:+.4f}")
    if sig is not None:
        print(f"  before Algorithm 1 (sigma-hat) : {sig:.4f}")
    if tu is not None:
        print(f"  after Algorithm 1              : {tu:.4f}"
              f"   paper {p['aut_f1_21m_tuned']:.2f}   delta "
              f"{tu - p['aut_f1_21m_tuned']:+.4f}")
    if tu is not None and sig is not None:
        print(f"  the gain Algorithm 1 buys      : {tu - sig:+.4f}"
              f"   paper {p['aut_f1_21m_tuned'] - p['aut_f1_21m']:+.2f}")
        print(f"  phi* found                     : "
              f"{sm[sm.arm == 'tuned'].phi.iloc[0]}   paper {p['phi_star']}"
              f"   (our sigma-hat is "
              f"{sm[sm.arm == 'sigma'].train_mw_rate.iloc[0]:.3f}, "
              f"P2's was 0.25)")
    print("\n  Sample membership is NOT matched and cannot be: see §5.1's "
          "255,499/148,231 against results/tables/ember-selection.csv.")


if __name__ == "__main__":
    main()
