#!/usr/bin/env python
"""Figure 12 — classification with REJECTION via TRANSCENDENT/ICE (P2 §6.1).

Instead of being forced to decide on every sample, the classifier sends its
"low confidence" predictions to a quarantine for human review. The confidence
threshold is set by conformal evaluation theory: the inductive conformal
evaluator (ICE).

The series in P2's Figure 12:
  * F1 (no rejection) — nothing is rejected
  * F1 (keep)         — F1 over the KEPT portion
  * F1 (rejection)    — F1 over the REJECTED portion
  * Rate of drifting malware / goodware — the share of each class quarantined
  * (background) number of samples quarantined per month

TWO DELIBERATE DEPARTURES FROM THE PAPER
-----------------------------------------
1. **Quantile thresholds, not a random search.** P2 publishes no threshold
   value. The released code finds thresholds by a random search seeded from
   `os.urandom` (transcendent.py:1127) — irreproducible *by construction*. We
   use a quantile over the calibration p-values: a single parameter, the
   target rejection rate, deterministic and sweepable. `--sweep` tries
   several levels.

2. **The baseline comes from the SAME ICE model.** ICE has to carve a
   calibration set out of the training data, so its model is weaker than
   Figure 6's (which uses all 12 months). Comparing "with rejection" against
   Figure 6 compares two different models. We print both so the gap is
   visible.

    python experiments/fig12_rejection.py --model drebin --sweep 0.05 0.1 0.2 0.3
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import conformal, experiment, features, models
from tesseract_repro.ml.datasets import android
from tesseract_repro.settings import defaults

TRAIN_YEAR, PROPER_MONTHS = 2014, 8        # 8 months train + 4 months calibration


def _f1(y_true, y_pred) -> float:
    from sklearn.metrics import f1_score
    if len(y_true) == 0:
        return float("nan")
    return float(f1_score(y_true, y_pred, pos_label=1, zero_division=0))


def build_ice(ds, model: str, top_k: int | None):
    """Make the ICE split, fit, and return the model plus calibration scores."""
    from tesseract import temporal

    X_tr, X_tests, y_tr, y_tests, t_tr, t_tests = \
        temporal.time_aware_train_test_split(
            ds.X, ds.y, ds.t, train_size=defaults().train_months,
            test_size=defaults().test_months, granularity=defaults().granularity)

    if top_k:
        idx = features.fit_selector(X_tr, y_tr, top_k)
        X_tr = X_tr[:, idx]
        X_tests = [x[:, idx] for x in X_tests]

    # split ProperTr / Cal by TIME (preserving C1), not at random
    Xp, Xc, yp, yc, tp, tc = temporal.time_aware_train_test_split(
        X_tr, y_tr, t_tr, train_size=PROPER_MONTHS,
        test_size=defaults().train_months - PROPER_MONTHS,
        granularity=defaults().granularity)
    Xc, yc, tc = Xc[0], yc[0], tc[0]
    print(f"  ICE: ProperTr={len(yp):,} samples (mw {100*yp.mean():.1f}%) | "
          f"Cal={len(yc):,} samples (mw {100*yc.mean():.1f}%)")

    clf = models.build(model)
    clf.fit(Xp, yp)

    # Calibration: the NCM uses TRUE labels; calibration p-values are against itself
    cal_ncms = conformal.svm_ncm(clf.decision_function(Xc), yc)
    cal_p = conformal.cred_p_values(cal_ncms, yc, cal_ncms, yc)
    return clf, (cal_ncms, yc, cal_p), (X_tests, y_tests, t_tests)


def run_rejection(clf, cal, tests, reject_rate: float) -> pd.DataFrame:
    cal_ncms, cal_y, cal_p = cal
    X_tests, y_tests, _ = tests
    thr = conformal.quantile_thresholds(cal_p, cal_y, reject_rate)

    rows = []
    for i, (Xt, yt) in enumerate(zip(X_tests, y_tests), start=1):
        y_pred = clf.predict(Xt)
        # at test time the NCM uses the PREDICTED label — the truth is unknown
        ncms = conformal.svm_ncm(clf.decision_function(Xt), y_pred)
        p = conformal.cred_p_values(cal_ncms, cal_y, ncms, y_pred)
        keep = conformal.keep_mask(p, y_pred, thr)

        n_rej = int((~keep).sum())
        mw, gw = yt == 1, yt == 0
        rows.append({
            "period": i, "n": len(yt),
            "f1_norej": _f1(yt, y_pred),
            "f1_keep": _f1(yt[keep], y_pred[keep]),
            "f1_rej": _f1(yt[~keep], y_pred[~keep]),
            "n_rejected": n_rej,
            "reject_frac": n_rej / len(yt),
            # "drift rate": the share of each (true-label) class quarantined
            "drift_mw": float((~keep)[mw].mean()) if mw.any() else np.nan,
            "drift_gw": float((~keep)[gw].mean()) if gw.any() else np.nan,
        })
    return pd.DataFrame(rows)


def _plot(df: pd.DataFrame, model: str, reject_rate: float):
    fig, (ax,) = plotting.panel(1, width=8.2, height=3.8, sharey=False)
    # background: samples quarantined per month (right axis — a COUNT, not a
    # rate, so it does not break the "one axis" rule: this is a background
    # histogram, not a series on the same scale as the rate curves)
    bg = ax.twinx()
    bg.bar(df.period, df.n_rejected, color=theme.GRID, width=0.85, zorder=0)
    bg.set_ylabel("Samples quarantined / month", color="#8a8a8a", fontsize=8.5)
    bg.tick_params(colors="#8a8a8a", labelsize=8)
    bg.grid(False)
    bg.set_zorder(0)
    ax.set_zorder(1)
    ax.patch.set_visible(False)

    ax.plot(df.period, df.f1_norej, color="#6f6f6f", lw=2,
            label="F1 — no rejection")
    ax.plot(df.period, df.f1_keep, color="#257de0", lw=2,
            label="F1 — kept portion")
    ax.plot(df.period, df.f1_rej, color="#00b894", lw=1.6, ls="--",
            label="F1 — rejected portion")
    ax.plot(df.period, df.drift_mw, color="#f47230", lw=0, marker="x",
            ms=5, label="mw quarantine rate")
    ax.plot(df.period, df.drift_gw, color="#f47230", lw=0, marker="o",
            ms=4, mfc="none", label="gw quarantine rate")
    ax.set_xlabel("Test period (months)")
    ax.set_ylabel("Score / rate")
    ax.set_ylim(0, 1.02)
    ax.legend(ncols=3, fontsize=7.5, loc="upper center")
    fig.suptitle(f"Figure 12 — {model}: rejection via ICE "
                 f"({reject_rate:.0%} quantile threshold on the calibration set)",
                 x=0.01, ha="left", fontsize=10.5)
    return plotting.save(fig, f"fig12-{model}")


def main() -> None:
    # DeepDrebin needs a SoftMax-based NCM, not implemented -> Drebin only.
    ap = cli.standard_parser(__doc__, model=["drebin"], top_k=True)
    ap.add_argument("--reject-rate", type=float, default=0.10,
                    help="target rejection rate, set on the CALIBRATION set")
    ap.add_argument("--sweep", nargs="*", type=float,
                    default=[0.05, 0.10, 0.20, 0.30])
    ap.add_argument("--replot", action="store_true",
                    help="redraw the figure from the saved CSV, without "
                         "refitting the ICE model")
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    # Same reasoning as fig03_05: the per-period CSV holds every number the
    # figure draws, so a cosmetic fix must not trigger a refit.
    if args.replot:
        df = pd.read_csv(io.result_path(f"fig12-{args.model}.csv"),
                         float_precision="round_trip")
        print(f"  -> {_plot(df, args.model, args.reject_rate)}")
        return

    ds = android.load()
    print(ds.summary())
    print(f"\n### Figure 12 — conformal rejection ({args.model})")

    clf, cal, tests = build_ice(ds, args.model, args.top_k)

    main_df = run_rejection(clf, cal, tests, args.reject_rate)
    io.write_csv(main_df, io.result_path(f"fig12-{args.model}.csv"),
                 keys=["period"])
    print(f"  -> {_plot(main_df, args.model, args.reject_rate)}")

    # --- sweep the rejection rate: performance vs quarantine cost --------
    print(f"\n  {'reject':>9} {'AUT F1 kept':>16} {'AUT F1 base':>12} "
          f"{'% actual':>12} {'mw rejected':>11} {'gw rejected':>11}")
    rows = []
    for q in sorted(set(args.sweep) | {args.reject_rate}):
        d = main_df if q == args.reject_rate else run_rejection(clf, cal, tests, q)
        aut_keep = float(tm.aut(list(d.f1_keep.fillna(0)), "f1"))
        aut_base = float(tm.aut(list(d.f1_norej), "f1"))
        rows.append({"reject_rate": q, "aut_f1_keep": round(aut_keep, 4),
                     "aut_f1_norej": round(aut_base, 4),
                     "actual_reject": round(float(d.reject_frac.mean()), 4),
                     "drift_mw": round(float(d.drift_mw.mean()), 4),
                     "drift_gw": round(float(d.drift_gw.mean()), 4)})
        r = rows[-1]
        print(f"  {q:>8.0%} {aut_keep:>16.4f} {aut_base:>12.4f} "
              f"{r['actual_reject']:>11.1%} {r['drift_mw']:>10.1%} "
              f"{r['drift_gw']:>10.1%}")
    io.write_csv(pd.DataFrame(rows),
                 io.result_path(f"fig12-{args.model}-sweep.csv"),
                 keys=["reject_rate"])

    # --- against Figure 6 (a model using ALL 12 months, no calibration cut) ---
    ref = experiment.Results.load(
        io.result_path("exp01-drebin-top10000.json"))
    print("\n  Baselines:")
    print(f"    ICE model (8 months train):  AUT(F1,48m) = "
          f"{float(tm.aut(list(main_df.f1_norej), 'f1')):.4f}")
    print(f"    Figure 6 (12 months train):  AUT(F1,48m) = "
          f"{ref.aut('f1'):.4f}")
    print("    (the gap is the PRICE of carving out a calibration set, "
          "not an effect of rejection)")


if __name__ == "__main__":
    main()
