#!/usr/bin/env python
"""Figure 13 — the CUMULATIVE estimate of time decay (P2 Appendix A.3).

The cumulative version of Figure 6: the value at period k is computed over the
whole interval [W, W+k*delta) instead of [W+(k-1)*delta, W+k*delta) alone. P2
§4.2 states plainly that point estimates are always to be preferred, and that
cumulative ones "can be misleading if reported on their own".

This script trains NOTHING — it re-reads the stored exp01 results, because the
cumulative counts (`tp_cumu`, …) are already written by `tesseract.metrics` at
every period.

    python experiments/fig13_cumulative.py
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import experiment
from tesseract_repro.report import reporting

SOURCES = {"drebin": "exp01-drebin-top10000",
           "deepdrebin": "exp01-deepdrebin-top10000"}


def main() -> None:
    ap = cli.standard_parser(__doc__)
    ap.add_argument("--models", nargs="+", default=list(SOURCES),
                    choices=list(SOURCES))
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    fig, axes = plotting.panel(len(args.models))
    rows = []

    for ax, model in zip(axes, args.models):
        path = io.result_path(f"{SOURCES[model]}.json")
        if not path.exists():
            raise SystemExit(f"{path} is missing; run exp01 for {model} first")
        m = experiment.Results.load(path).metrics
        n = len(m["f1"])
        x = np.arange(1, n + 1)

        for col, label in plotting.METRICS:
            cml = reporting.cumulative(m, col)
            ax.plot(x, cml, color=theme.SERIES_COLORS[col], linewidth=2,
                    label=f"{label} (mw)")
            ax.plot(x, reporting.cumulative(m, f"{col}_n"),
                    color=theme.SERIES_COLORS[col], linewidth=2,
                    linestyle="--", alpha=0.75, label=f"{label} (gw)")
            rows.append({"model": model, "metric": col,
                         "aut_pnt": round(float(tm.aut(m, col)), 4),
                         "aut_cml": round(reporting.aut_cml(m, col), 4),
                         "last_pnt": round(float(m[col][-1]), 4),
                         "last_cml": round(cml[-1], 4)})

        ax.set_title(f"{model} — Tr 2014, Ts 2015-2018", fontsize=9.5)
        ax.set_xlabel("Test period (months)")
        ax.set_ylim(0, 1.02)

    axes[0].set_ylabel("Cumulative estimate")
    out = plotting.finish(
        fig, "fig13-cumulative", legend_from=axes[0],
        title="Figure 13 — cumulative estimate (Figure 6 is the point estimate)")

    df = pd.DataFrame(rows)
    reporting.emit(df, "fig13-cumulative", keys=["model", "metric"])
    print(f"-> {out}")

    print("\n=== Why P2 warns against reporting cumulative estimates alone ===")
    for model in args.models:
        s = df[df.model == model]
        f1 = s[s.metric == "f1"].iloc[0]
        print(f"  {model:<11} AUT={f1['aut_pnt']:.4f}  AUT_cml={f1['aut_cml']:.4f}"
              f"  (+{f1['aut_cml'] - f1['aut_pnt']:.4f})"
              f" | final-period F1: point {f1['last_pnt']:.4f} vs cumulative"
              f" {f1['last_cml']:.4f}")


if __name__ == "__main__":
    main()
