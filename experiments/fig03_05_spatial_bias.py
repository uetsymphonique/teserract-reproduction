#!/usr/bin/env python
"""Figure 3 & Figure 5 — spatial bias in testing and in training.

Figure 3: the training set is fixed (2014, natural mw ratio) and the **test**
          %mw is swept. P2: raising %mw in test inflates Precision(mw)
          artificially, which inflates F1.

Figure 5: the **training** %mw is swept, measured under two test conditions
          (10% and 90% mw). P2: raising %mw in train raises Recall(mw) and
          lowers Precision(mw).

Both train on 2014 and test on 2015-2018 in the top-10k feature space (§2.4
says every subsequent experiment uses that reduced space).

    python experiments/fig03_05_spatial_bias.py --model drebin
"""
from __future__ import annotations
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import grids
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import experiment, sampling
from tesseract_repro.ml.datasets import android

TRAIN_YEARS = [2014]
TEST_YEARS = [2015, 2016, 2017, 2018]


def figure3(ds, model: str) -> pd.DataFrame:
    """Training set fixed; sweep %mw in the test set."""
    Xtr, ytr, ttr = sampling.slice_years(ds, TRAIN_YEARS)
    Xte, yte, tte = sampling.slice_years(ds, TEST_YEARS)
    print(f"  train: {sampling.describe(ytr)}")

    rows = []
    for rate in grids.MW_RATES:
        Xs, ys, _ = sampling.to_mw_rate(Xte, yte, tte, rate)
        m = experiment.run_static(model, Xtr, ytr, Xs, ys)
        rows.append({"mw_rate_test": rate, "n_test": len(ys), **m})
        print(f"    test %mw={rate:>4.0%} ({len(ys):>7,} samples) -> "
              f"F1(mw)={m['f1']:.3f}  P(mw)={m['precision']:.3f}  "
              f"R(mw)={m['recall']:.3f}  F1(gw)={m['f1_n']:.3f}")
    return pd.DataFrame(rows)


def figure5(ds, model: str) -> pd.DataFrame:
    """Sweep %mw in the training set; measure at test 10% and test 90%."""
    Xtr0, ytr0, ttr0 = sampling.slice_years(ds, TRAIN_YEARS)
    Xte0, yte0, tte0 = sampling.slice_years(ds, TEST_YEARS)

    tests = {}
    for ts in (0.10, 0.90):
        tests[ts] = sampling.to_mw_rate(Xte0, yte0, tte0, ts)

    rows = []
    for rate in grids.MW_RATES:
        Xtr, ytr, _ = sampling.to_mw_rate(Xtr0, ytr0, ttr0, rate)
        for ts, (Xte, yte, _) in tests.items():
            m = experiment.run_static(model, Xtr, ytr, Xte, yte)
            rows.append({"mw_rate_train": rate, "mw_rate_test": ts,
                         "n_train": len(ytr), **m})
            print(f"    train %mw={rate:>4.0%} ({len(ytr):>6,}) | "
                  f"test %mw={ts:>4.0%} -> F1(mw)={m['f1']:.3f}  "
                  f"P(mw)={m['precision']:.3f}  R(mw)={m['recall']:.3f}")
    return pd.DataFrame(rows)


def _plot(df, xcol, title, name, panels=None):
    groups = [(None, df)] if panels is None else list(df.groupby(panels))
    fig, axes = plotting.panel(len(groups), width=5.2, height=3.6)
    for ax, (key, sub) in zip(axes, groups):
        sub = sub.sort_values(xcol)
        x = sub[xcol] * 100
        for col, label in plotting.METRICS:
            ax.plot(x, sub[col], color=theme.SERIES_COLORS[col],
                    linewidth=2, marker="o", markersize=5,
                    label=f"{label} (mw)")
            ax.plot(x, sub[f"{col}_n"], color=theme.SERIES_COLORS[col],
                    linewidth=2, linestyle="--", marker="s", markersize=4,
                    alpha=0.75, label=f"{label} (gw)")
        ax.set_xticks([r * 100 for r in grids.MW_RATES])
        ax.set_xlabel(f"%mw ({'test' if 'test' in xcol else 'train'})")
        ax.set_ylim(0, 1.02)
        if key is not None:
            ax.set_title(f"test %mw = {key:.0%}", fontsize=9.5)
    axes[0].set_ylabel("Score")
    axes[0].legend(ncols=3, fontsize=7.5, loc="lower left")
    return plotting.finish(fig, name, title=title)


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True)
    ap.add_argument("--replot", action="store_true",
                    help="redraw both figures from the saved CSVs, without "
                         "refitting anything")
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    # The sweep costs hours; the CSVs it writes hold every number the figures
    # show. Redrawing from them is how a label or a colour gets fixed without
    # putting a second set of numbers into `results/`.
    if args.replot:
        f3 = pd.read_csv(io.result_path(f"fig3-{args.model}.csv"),
                         float_precision="round_trip")
        f5 = pd.read_csv(io.result_path(f"fig5-{args.model}.csv"),
                         float_precision="round_trip")
    else:
        ds = android.load()
        print(ds.summary(), end="\n\n")

        print("Figure 3 — spatial bias in TESTING")
        f3 = figure3(ds, args.model)
        io.write_csv(f3, io.result_path(f"fig3-{args.model}.csv"),
                     keys=["mw_rate_test"])

        print("Figure 5 — spatial bias in TRAINING")
        f5 = figure5(ds, args.model)
        io.write_csv(f5, io.result_path(f"fig5-{args.model}.csv"),
                     keys=["mw_rate_train", "mw_rate_test"])

    p = _plot(f3, "mw_rate_test",
              f"Figure 3 — {args.model}: sweeping %mw in the test set",
              f"fig3-{args.model}")
    print(f"  -> {p}")
    p = _plot(f5, "mw_rate_train",
              f"Figure 5 — {args.model}: sweeping %mw in the training set",
              f"fig5-{args.model}", panels="mw_rate_test")
    print(f"  -> {p}")

    # --- check the trends P2 asserts ---
    print("\n=== Checking the trends P2 claims ===")
    a = f3.sort_values("mw_rate_test")
    print(f"Figure 3: %mw test 10%->90%  Precision(mw) {a['precision'].iloc[0]:.3f}"
          f" -> {a['precision'].iloc[-1]:.3f}  "
          f"{'RISES ✔' if a['precision'].iloc[-1] > a['precision'].iloc[0] else 'does NOT rise ✘'}")
    print(f"        F1(mw) {a['f1'].iloc[0]:.3f} -> {a['f1'].iloc[-1]:.3f}  "
          f"{'inflates ✔' if a['f1'].iloc[-1] > a['f1'].iloc[0] else 'NO ✘'}")
    print(f"        Precision(gw) {a['precision_n'].iloc[0]:.3f} -> "
          f"{a['precision_n'].iloc[-1]:.3f}  "
          f"{'FALLS ✔' if a['precision_n'].iloc[-1] < a['precision_n'].iloc[0] else 'NO ✘'}")
    for ts, sub in f5.groupby("mw_rate_test"):
        sub = sub.sort_values("mw_rate_train")
        print(f"Figure 5 (test {ts:.0%}): %mw train 10%->90%  "
              f"Recall(mw) {sub['recall'].iloc[0]:.3f}->{sub['recall'].iloc[-1]:.3f} "
              f"{'RISES ✔' if sub['recall'].iloc[-1] > sub['recall'].iloc[0] else '✘'}"
              f" | Precision(mw) {sub['precision'].iloc[0]:.3f}->"
              f"{sub['precision'].iloc[-1]:.3f} "
              f"{'FALLS ✔' if sub['precision'].iloc[-1] < sub['precision'].iloc[0] else '✘'}")


if __name__ == "__main__":
    main()
