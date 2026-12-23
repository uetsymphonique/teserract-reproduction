#!/usr/bin/env python
"""Experiment 1 — time decay and the observation window tau.

Reproduces P2's Figure 6 and Table 2: train on 2014 data, test month by month
through 2015-2018 (48 periods), then compute AUT(F1) at the windows
tau in {3, 6, 12, 24, 48}.

The paper's target numbers: AUT(F1,48m) = 0.50 (Drebin) and 0.49 (DeepDrebin).

Examples
--------
    python experiments/fig06_decay_and_tau.py                   # Drebin, all features
    python experiments/fig06_decay_and_tau.py --top-k 10000     # after selection (§2.4)
    python experiments/fig06_decay_and_tau.py --model deepdrebin
"""
from __future__ import annotations
import tesseract_repro
from tesseract_repro.core import cli
from tesseract_repro.ml import experiment
from tesseract_repro.report import reporting
from tesseract_repro.ml.datasets import android


def main() -> None:
    # `--seed`/`--top-k` default to None rather than taking the Settings
    # value: here those two flags decide the result file name, and
    # `exp01-<model>-top10000.json` is the baseline four other scripts load.
    ap = cli.standard_parser(__doc__, model=True, seed=True, seed_default=None,
                             top_k=True, top_k_default=None)
    ap.add_argument("--name", default=None, help="result file name")
    ap.add_argument("--rebuild-cache", action="store_true")
    args = ap.parse_args()

    tesseract_repro.setup_logging()

    ds = android.load(force_rebuild=args.rebuild_cache)
    print(ds.summary(), end="\n\n")

    name = args.name or (
        f"exp01-{args.model}" + (f"-top{args.top_k}" if args.top_k else "-full")
        + (f"-seed{args.seed}" if args.seed is not None else ""))
    cfg = experiment.RunConfig(
        name=name, model=args.model, top_k_features=args.top_k,
        model_overrides={} if args.seed is None else {"seed": args.seed})
    res = experiment.run(ds, cfg)

    print("\n" + "=" * 62)
    print(reporting.summarise(res, args.model))
    print("=" * 62)

    df = reporting.table2(res, args.model)
    if not df.empty:
        print("\nTable 2 — AUT(F1) by observation window tau")
        print(df.to_string(index=False))

    print("\nFigure 6 — F1 per test month")
    print(reporting.per_period(res).round(3).to_string())


if __name__ == "__main__":
    main()
