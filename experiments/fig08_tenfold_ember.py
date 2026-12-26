#!/usr/bin/env python
"""Figure 8a's seventh series: the `F1 (10-fold CV)` reference line, on EMBER.

WHAT THIS LINE IS FOR. Figure 8a draws six curves that move with time and one
straight line that does not. The line is the number you would publish if you
ignored time altogether: shuffle every sample from the whole two years into
ten folds, train on nine, test on one, average. It is the headline figure of
a paper that has no C1, and the gap between it and the curves is the whole
argument of TESSERACT. Leaving it out left Figure 8a with the evidence but
without the thing the evidence is evidence *against*.

WHY IT COSTS SO MUCH MORE THAN THE CURVES. The time-aware arms train once on
three months -- about 148,000 samples. Each of these folds trains on nine
tenths of the entire selection, nine times more data, and there are ten of
them. The arms took 13-18 minutes each; this is measured in hours. Run it
with `--probe` first: that fits a single fold at a reduced iteration count
and prints what the full run will cost, instead of guessing.

TWO RATIOS, AND WHY THE DEFAULT IS WHAT IT IS. P2's EMBER subset sits at
36.72% malware, which is both its natural ratio and the sigma-hat the
time-aware arms enforce on every test period. Our public superset sits at
53.33%. So "the dataset as it comes" means two different things for them and
for us, and the two give different lines:

  --ratio natural  the full 1,500,000 samples at 53.33% malware. The honest
                   answer to "what would a naive 10-fold report on the public
                   data", and the line that belongs with the `natural` arm.
  --ratio sigma    downsampled to 36.72% malware, which is the distribution
                   the `sigma`, `paper-rate` and `tuned` arms are tested at,
                   and the one P2's own dataset had. Smaller, so cheaper.

Both are legitimate; they answer different questions, and a single line drawn
without saying which one it is would be the kind of unlabelled number this
project exists to complain about. Each is written to its own CSV.

    python experiments/fig08_tenfold_ember.py --probe
    python experiments/fig08_tenfold_ember.py --ratio natural
"""
from __future__ import annotations

import gc
import logging
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

import tesseract_repro
from tesseract_repro.core import cli
from tesseract_repro.ml import experiment, sampling
from tesseract_repro.ml.datasets import ember
from tesseract_repro.paper import reference
from tesseract_repro.report import reporting
from tesseract_repro.settings import defaults

log = logging.getLogger(__name__)

MODEL = "ember-gbdt"
SELECTION = "p2-full"
FOLDS = 10
#: Iterations used by `--probe`. The full configuration is 1000; timing at a
#: twentieth and multiplying is accurate to a few percent for LightGBM, whose
#: per-iteration cost is flat once the histograms are built.
PROBE_ITERS = 50


def _subset(ds, ratio: str, seed: int):
    """The sample set this run scores, and a one-line description of it."""
    if ratio == "natural":
        return ds.X, ds.y, f"{len(ds.y):,} samples at {100 * ds.y.mean():.2f}% malware (as collected)"
    target = reference.PAPER_EMBER_MW_RATE
    X, y, _ = sampling.to_mw_rate(ds.X, ds.y, ds.t, target, seed=seed)
    return X, y, f"{len(y):,} samples at {100 * y.mean():.2f}% malware (forced to sigma-hat)"


def _params(iters: int | None) -> dict | None:
    """Full parameter dict with `num_iterations` replaced, or None for stock.

    `EmberGBDT.params` REPLACES `Settings.ember_params` rather than merging
    into it, so a probe cannot pass `{"num_iterations": 50}` alone without
    silently discarding num_leaves, max_depth and determinism along with it.
    """
    if iters is None:
        return None
    p = dict(defaults().ember_params)
    p["num_iterations"] = iters
    return p


def _fold(X, y, i_tr, i_te, iters: int | None, seed: int) -> tuple[dict, float]:
    t0 = time.time()
    # Fancy indexing on a memmap materialises a real array; it is released
    # at the end of this frame, so peak memory is one fold, not ten.
    res = experiment.run_static(
        MODEL, X[i_tr], y[i_tr], X[i_te], y[i_te],
        top_k=None,
        model_overrides={"params": _params(iters), "seed": seed})
    return res, time.time() - t0


def main() -> None:
    ap = cli.standard_parser(__doc__, seed=True, force=True)
    ap.add_argument("--ratio", default="natural", choices=["natural", "sigma"])
    ap.add_argument("--folds", type=int, default=FOLDS)
    ap.add_argument("--probe", action="store_true",
                    help=f"one fold at {PROBE_ITERS} iterations, then estimate")
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = ember.load_selection(SELECTION)
    X, y, what = _subset(ds, args.ratio, args.seed)
    print(f"10-fold CV on EMBER, ratio={args.ratio}: {what}")

    skf = StratifiedKFold(n_splits=args.folds, shuffle=True,
                          random_state=args.seed)
    splits = list(skf.split(np.zeros(len(y)), y))

    if args.probe:
        i_tr, i_te = splits[0]
        print(f"  probe: 1 fold, {PROBE_ITERS} iterations, "
              f"train {len(i_tr):,} / test {len(i_te):,}")
        res, secs = _fold(X, y, i_tr, i_te, PROBE_ITERS, args.seed)
        full = int(defaults().ember_params["num_iterations"])
        per_fold = secs * full / PROBE_ITERS
        print(f"  {secs:.1f}s at {PROBE_ITERS} iterations (F1={res['f1']:.4f})")
        print(f"  => ~{per_fold / 60:.1f} min per fold at {full} iterations")
        print(f"  => ~{per_fold * args.folds / 3600:.1f} h for {args.folds} folds")
        return

    rows = []
    for k, (i_tr, i_te) in enumerate(splits, start=1):
        res, secs = _fold(X, y, i_tr, i_te, None, args.seed)
        rows.append({"fold": k, "n_train": len(i_tr), "n_test": len(i_te),
                     "f1": round(res["f1"], 6),
                     "precision": round(res["precision"], 6),
                     "recall": round(res["recall"], 6),
                     "f1_gw": round(res["f1_n"], 6),
                     "duration_s": round(secs, 1)})
        print(f"  fold {k:>2}/{args.folds}: F1={res['f1']:.4f} "
              f"F1_gw={res['f1_n']:.4f} ({secs / 60:.1f} min)", flush=True)
        gc.collect()

    df = pd.DataFrame(rows)
    name = f"fig08-ember-tenfold-{args.ratio}"
    reporting.emit(df, name, keys=["fold"], show=False)

    mean = {c: float(df[c].mean()) for c in ("f1", "precision", "recall", "f1_gw")}
    print(f"\n  mean over {args.folds} folds: "
          + "  ".join(f"{k}={v:.4f}" for k, v in mean.items()))
    print(f"  std of F1 across folds: {df.f1.std():.4f}")
    reporting.emit(
        pd.DataFrame([{"ratio": args.ratio, "folds": args.folds,
                       **{k: round(v, 6) for k, v in mean.items()},
                       "f1_std": round(float(df.f1.std()), 6)}]),
        f"{name}-mean", keys=["ratio"], show=False)


if __name__ == "__main__":
    main()
