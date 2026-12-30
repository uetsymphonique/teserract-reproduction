#!/usr/bin/env python
"""Figure 10 & Figure 11 — strategies for delaying time decay (P2 §6.1).

Figure 10 — Incremental retraining: each month appends that month's ENTIRE
test data (with true labels) to the training set and retrains from scratch.
P2 calls this the "ideal upper bound" and publishes AUT(F1,48m) = 0.79
(Drebin) / 0.82 (DeepDrebin). It is unrealistic because everything must be
labelled.

Figure 11 — Active learning: each month only the n% *most uncertain* samples
are labelled and added to training. Rates: 0%, 1%, 5%, 10%, 25%. P2 says even
1%/month gives a clear improvement, and 25% is the best of the levels tried.

Two internal checks, free, requiring no comparison with the paper:
  * Figure 11's 0% curve must MATCH the exp01 result exactly (no retraining);
  * Figure 10 must upper-bound every curve in Figure 11.
If either fails, the fault is in our pipeline, not in the paper.

    python experiments/fig10_11_delay.py --model drebin --part fig10 fig11
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import grids, reference
from tesseract_repro.core import cli, io, plotting
from tesseract_repro.ml import experiment
from tesseract_repro.ml.datasets import android

BASELINE = {"drebin": "exp01-drebin-top10000",
            "deepdrebin": "exp01-deepdrebin-top10000"}


def _run_or_load(ds, model: str, tag: str, strategy: str | None,
                 force: bool) -> experiment.Results:
    cfg = experiment.RunConfig(name=f"exp07-{model}-{tag}", model=model,
                               strategy=strategy)
    return experiment.run_cached(ds, cfg, force=force)


def _baseline(model: str) -> experiment.Results:
    return experiment.Results.load(
        io.result_path(f"{BASELINE[model]}.json"))


# ----------------------------------------------------------------- Figure 10
def fig10(ds, model: str, force: bool) -> dict:
    from tesseract import metrics as tm
    print(f"\n### Figure 10 — incremental retraining ({model})")
    res = _run_or_load(ds, model, "incremental", "full_retrain", force)
    base = _baseline(model)

    aut = float(tm.aut(res.metrics, "f1"))
    paper = reference.PAPER_AUT_INCREMENTAL[model]
    print(f"  AUT(F1,48m) = {aut:.4f}   paper {paper:.2f}   "
          f"delta {aut - paper:+.4f}")
    print(f"  against no retraining: {float(tm.aut(base.metrics, 'f1')):.4f}"
          f"  ->  +{aut - float(tm.aut(base.metrics, 'f1')):.4f}")
    print(f"  final training set: {res.metrics['train_tot'][-1]:,.0f} samples "
          f"(started at {res.metrics['train_tot'][0]:,.0f})")
    return {"res": res, "aut": aut, "paper": paper}


# ----------------------------------------------------------------- Figure 11
def fig11(ds, model: str, force: bool) -> pd.DataFrame:
    from tesseract import metrics as tm
    print(f"\n### Figure 11 — active learning by uncertainty sampling ({model})")

    rows, curves = [], {}
    for rate in grids.AL_RATES:
        if rate == "0%":
            res = _baseline(model)          # 0% IS Figure 6; do not re-run
            print(f"  {rate:>4}: reusing exp01 (no retraining)")
        else:
            res = _run_or_load(ds, model, f"al{rate.rstrip('%')}",
                               f"al:{rate}", force)
        curves[rate] = res.metrics
        row = {"rate": rate,
               **{m: round(float(tm.aut(res.metrics, m)), 4)
                  for m in ("f1", "precision", "recall")},
               "n_train_final": int(res.metrics["train_tot"][-1])}
        rows.append(row)
        print(f"  {rate:>4}: AUT F1={row['f1']:.4f}  Pr={row['precision']:.4f}"
              f"  Rec={row['recall']:.4f}   final train {row['n_train_final']:,}")

    df = pd.DataFrame(rows)
    io.write_csv(df, io.result_path(f"fig11-{model}.csv"), keys=["rate"])
    return df, curves


def _plot_fig11(model: str, curves: dict, fig10_res=None):
    """Three panels: F1, Precision, Recall; one curve per labelling rate.

    The rate is a QUANTITATIVE scale (0 -> 25%), so this uses a single-hue
    light-to-dark ramp rather than a categorical palette: the order of the
    curves carries meaning.
    """
    ramp = ["#cfe0f7", "#93bdf0", "#5799e8", "#257de0", "#154a86"]
    fig, axes = plotting.panel(3, width=4.5, height=3.5)
    for ax, (col, label) in zip(axes, plotting.METRICS):
        for colour, (rate, m) in zip(ramp, curves.items()):
            y = m[col]
            ax.plot(np.arange(1, len(y) + 1), y, color=colour, linewidth=2,
                    label=rate)
        if fig10_res is not None:
            y = fig10_res.metrics[col]
            ax.plot(np.arange(1, len(y) + 1), y, color="#f47230",
                    linewidth=2, linestyle=":", label="100% (Figure 10)")
        ax.set_title(label, fontsize=9.5)
        ax.set_xlabel("Test period (months)")
        ax.set_ylim(0, 1.02)
    axes[0].set_ylabel("Score (malware class)")
    # The legend's caption goes in the suptitle, not in the legend: inside the
    # legend it raises its height and covers the middle panel's x-axis label.
    return plotting.finish(
        fig, f"fig11-{model}", legend_from=axes[0], legend_y=-0.13,
        title=f"{model}: uncertainty-based active learning "
              f"(each curve = % of samples relabelled per month)")


def _plot_fig10(model: str, res, base):
    fig, (ax,) = plotting.panel(1, width=6.4, height=3.5, sharey=False)
    for m, colour, name in ((base.metrics, "#6f6f6f", "no retraining"),
                            (res.metrics, "#257de0", "monthly retraining")):
        for col, label in plotting.METRICS:
            style = "-" if col == "f1" else ("--" if col == "recall" else ":")
            y = m[col]
            ax.plot(np.arange(1, len(y) + 1), y, color=colour, linewidth=2,
                    linestyle=style, alpha=1.0 if col == "f1" else 0.6,
                    label=f"{label} — {name}" if col == "f1" else None)
    ax.set_xlabel("Test period (months)")
    ax.set_ylabel("Score (malware class)")
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=8, loc="lower left")
    fig.suptitle(f"{model}: incremental retraining "
                 f"(solid F1, dashed Recall, dotted Precision)",
                 fontsize=10)
    return plotting.save(fig, f"fig10-{model}")


# -------------------------------------------------------------------- main
def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, force=True, replot=True)
    ap.add_argument("--part", nargs="+", default=["fig10", "fig11"],
                    choices=["fig10", "fig11"])
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = None if args.replot else android.load()
    if ds is not None:
        print(ds.summary())

    f10 = fig10(ds, args.model, args.force) if "fig10" in args.part else None
    if f10:
        print(f"  -> {_plot_fig10(args.model, f10['res'], _baseline(args.model))}")

    if "fig11" in args.part:
        df, curves = fig11(ds, args.model, args.force)
        print(f"  -> {_plot_fig11(args.model, curves, f10['res'] if f10 else None)}")

        # --- internal checks -------------------------------------------
        print("\n  Internal checks:")
        from tesseract import metrics as tm
        # Compare the raw series, NOT the 4-decimal rounded column in df (an
        # old bug: 1e-9 against a rounded value -> always reported as wrong).
        b = _baseline(args.model).metrics["f1"]
        z = curves["0%"]["f1"]
        same = len(b) == len(z) and all(x == y for x, y in zip(b, z))
        print(f"    0% matches exp01? {'✔' if same else '✘'} "
              f"(AUT {float(tm.aut(z, 'f1')):.6f} vs {float(tm.aut(b, 'f1')):.6f}, "
              f"{len(z)} periods equal point by point)")
        mono = df[df.rate != "0%"]["f1"].is_monotonic_increasing
        print(f"    F1 monotonically increasing in the labelling rate? "
              f"{'✔' if mono else '✘ (P2 says 25% is best)'}")
        if f10:
            top = df["f1"].max()
            print(f"    Figure 10 upper-bounds Figure 11? "
                  f"{'✔' if f10['aut'] >= top else '✘'} "
                  f"({f10['aut']:.4f} vs {top:.4f})")


if __name__ == "__main__":
    main()
