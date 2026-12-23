#!/usr/bin/env python
"""Table 1 — spatial bias (columns) x temporal bias (rows).

Four experimental layouts, each measured at 4 combinations of (%mw train,
%mw test). The time-window layout is read off the black/grey cells of the
original table (see `grids.TABLE1_SETTINGS`); `pdftotext` drops the colour, so
the page had to be rendered as an image.

The reported value is the **malware-class F1**.

    python experiments/tab01_bias_settings.py --model drebin
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

import tesseract_repro
from tesseract_repro.paper import grids, reference
from tesseract_repro.core import cli, io
from tesseract_repro.ml import experiment, sampling
from tesseract_repro.ml.datasets import android
from tesseract_repro.settings import defaults

RATES = (10, 90)


def _cell_static(ds, spec, model, tr, ts) -> float:
    tr_mask = sampling.class_year_mask(ds.y, ds.t,
                                       spec["train_gw"], spec["train_mw"])
    te_mask = sampling.class_year_mask(ds.y, ds.t,
                                       spec["test_gw"], spec["test_mw"])
    Xtr, ytr, ttr = ds.X[tr_mask], ds.y[tr_mask], ds.t[tr_mask]
    Xte, yte, tte = ds.X[te_mask], ds.y[te_mask], ds.t[te_mask]
    Xtr, ytr, _ = sampling.to_mw_rate(Xtr, ytr, ttr, tr / 100)
    Xte, yte, _ = sampling.to_mw_rate(Xte, yte, tte, ts / 100)
    return experiment.run_static(model, Xtr, ytr, Xte, yte)["f1"]


def _cell_kfold(ds, model, tr, ts, n_splits=10) -> float:
    """10-fold CV, downsampling train/test to the requested ratios inside each fold."""
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True,
                          random_state=defaults().seed)
    scores = []
    for k, (i_tr, i_te) in enumerate(skf.split(np.zeros(len(ds.y)), ds.y), 1):
        Xtr, ytr, _ = sampling.to_mw_rate(
            ds.X[i_tr], ds.y[i_tr], ds.t[i_tr], tr / 100)
        Xte, yte, _ = sampling.to_mw_rate(
            ds.X[i_te], ds.y[i_te], ds.t[i_te], ts / 100)
        f1 = experiment.run_static(model, Xtr, ytr, Xte, yte)["f1"]
        scores.append(f1)
        print(f"      fold {k:>2}/{n_splits}: F1={f1:.3f}", flush=True)
    return float(np.mean(scores))


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True)
    ap.add_argument("--settings", nargs="*", default=None,
                    help="run only some rows; by default all of them")
    ap.add_argument("--folds", type=int, default=10)
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = android.load()
    print(ds.summary(), end="\n\n")

    settings = args.settings or list(grids.TABLE1_SETTINGS)
    rows = []
    for name in settings:
        spec = grids.TABLE1_SETTINGS[name]
        print(f"--- {grids.TABLE1_ROW_LABELS[name]} ---", flush=True)
        for ts, tr in itertools.product(RATES, RATES):
            print(f"  Ts={ts}% Tr={tr}%", flush=True)
            f1 = (_cell_kfold(ds, args.model, tr, ts, args.folds)
                  if spec is None else _cell_static(ds, spec, args.model, tr, ts))
            paper = reference.PAPER_TABLE1[(name, args.model, ts, tr)]
            rows.append({"setting": name, "ts": ts, "tr": tr,
                         "ours": round(f1, 3), "paper": paper,
                         "diff": round(f1 - paper, 3),
                         "ok": abs(f1 - paper) <= 0.05})
            print(f"    -> F1={f1:.3f}  (paper {paper:.2f}, "
                  f"delta {f1 - paper:+.3f})", flush=True)

    df = pd.DataFrame(rows)
    out = io.result_path(f"table1-{args.model}.csv")

    # MERGE, never overwrite. The old bug: running `--settings 10fold` wiped
    # the results of the other three settings because they share a file name.
    # Twelve cells worth hours of compute were lost — exactly the kind of data
    # management failure this project is criticising.
    n_new = len(df)
    df = io.merge_rows(df, out, keys=["setting", "ts", "tr"])
    if len(df) > n_new:
        print(f"  (kept {len(df) - n_new} cells from an earlier run)")
    order = {k: i for i, k in enumerate(grids.TABLE1_SETTINGS)}
    df = df.sort_values(["setting", "ts", "tr"],
                        key=lambda c: c.map(order) if c.name == "setting" else c)
    io.write_csv(df, out)

    print("\n" + "=" * 70)
    print(f"TABLE 1 — {args.model}  (malware-class F1)")
    piv = df.pivot_table(index="setting", columns=["ts", "tr"],
                         values=["ours", "paper"])
    print(piv.to_string())
    print(f"\ncells matching within +/-0.05: {int(df['ok'].sum())}/{len(df)}")
    print(f"mean absolute error        : {df['diff'].abs().mean():.3f}"
          f"  |  max: {df['diff'].abs().max():.3f}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
