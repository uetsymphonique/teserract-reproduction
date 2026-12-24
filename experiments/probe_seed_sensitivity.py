#!/usr/bin/env python
"""Probe — how much does the random seed alone move the number?

WHY THIS EXISTS. The project's central table ranks the sources of numerical
disagreement: re-running (0), thread count (0.0120), device (0.0260). The row
everyone looks for first -- the seed -- was missing, and the reason is a flaw
in the only measurement available.

`exp01-deepdrebin-top10000-seed{0..3}` were run on 2026-12-19, before the
provenance patch, so they do not record a device; they were GPU runs. Their
spread is 0.0317, but a GPU re-run at a FIXED seed already moves the number by
0.0043, so that 0.0317 is seed variance and device noise added together and no
longer separable. Finding 2 had to be partly retracted for exactly this reason.

THE DESIGN. Repeat the measurement on the CPU with every thread pool pinned --
the one configuration `probe_thread_sensitivity.py` showed to be bit-exact
(`within = 0` at all five counts it tried). Whatever spread survives there is
the seed and nothing else.

THE BUILT-IN CONTROL. This probe deliberately includes seed 0, whose value is
already known from the thread probe at the same 16 threads: 0.470842. If seed 0
comes back as anything else, the two probes disagree and neither can be trusted
-- so the control costs one extra run and guards the whole result. That is why
`--repeats` defaults to 1 here and 2 in the thread probe: the control comes from
the other probe instead of from a repeat.

Examples
--------
    python experiments/probe_seed_sensitivity.py --model deepdrebin --top-k 10000
    python experiments/probe_seed_sensitivity.py --seeds 0 1 2 3 4 --repeats 2
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io

#: Every pool, pinned to the same width -- see `probe_thread_sensitivity.py`.
_POOL_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS")

#: The thread count the control value was measured at. Changing this without
#: re-measuring the control would silently void it.
CONTROL_THREADS = 16
CONTROL_SEED = 0
CONTROL_AUT_F1 = 0.470842   # probe-threads-deepdrebin.csv, 16 threads


def _worker(model: str, top_k: int | None, seed: int) -> None:
    from tesseract_repro.ml import experiment
    from tesseract_repro.ml.datasets import android

    ds = android.load()
    cfg = experiment.RunConfig(name="tmp-seedprobe", model=model,
                               top_k_features=top_k,
                               model_overrides={"seed": seed})
    res = experiment.run(ds, cfg, save=False)   # a probe leaves no artifact
    print("RESULT " + json.dumps({
        "aut_f1": round(res.aut("f1"), 6),
        "aut_precision": round(res.aut("precision"), 6),
        "aut_recall": round(res.aut("recall"), 6),
        "duration_s": res.duration_s,
        "device": res.environment.get("device", "?"),
    }))


def _measure(model: str, top_k: int | None, seed: int, threads: int) -> dict:
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="",
               **{v: str(threads) for v in _POOL_VARS})
    out = subprocess.run(
        [sys.executable, __file__, "--worker", "--model", model,
         "--seed", str(seed)] + (["--top-k", str(top_k)] if top_k else []),
        capture_output=True, text=True, env=env)
    for line in out.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT "):])
    raise RuntimeError(f"the worker at seed {seed} printed no result:\n"
                       f"{out.stdout[-2000:]}\n{out.stderr[-2000:]}")


def _verdict(df: pd.DataFrame, threads: int) -> str:
    across = float(df[df.repeat == 1].aut_f1.max()
                   - df[df.repeat == 1].aut_f1.min())
    lines = [f"spread of AUT(F1,48m) across seeds = {across:.6f}"]

    ctrl = df[(df.seed == CONTROL_SEED) & (df.repeat == 1)]
    if threads != CONTROL_THREADS or ctrl.empty:
        lines.append(f"CONTROL: not checked (needs seed {CONTROL_SEED} at "
                     f"{CONTROL_THREADS} threads)")
    else:
        got = float(ctrl.aut_f1.iloc[0])
        gap = abs(got - CONTROL_AUT_F1)
        lines.append(
            f"CONTROL: seed {CONTROL_SEED} = {got:.6f} vs {CONTROL_AUT_F1:.6f} "
            f"from the thread probe, |gap| = {gap:.6f} -> "
            + ("agrees, both probes stand."
               if gap == 0 else
               "DISAGREE. The two probes contradict each other; neither "
               "result may be used until this is explained."))
    return "\n".join(lines)


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, top_k=True, top_k_default=None,
                             seed=True, seed_default=0)
    ap.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2, 3])
    ap.add_argument("--threads", type=int, default=CONTROL_THREADS)
    ap.add_argument("--repeats", type=int, default=1)
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.worker:
        _worker(args.model, args.top_k, args.seed)
        return

    tesseract_repro.setup_logging()
    rows = []
    for seed in args.seeds:
        for rep in range(1, args.repeats + 1):
            r = _measure(args.model, args.top_k, seed, args.threads)
            rows.append({"model": args.model, "top_k": args.top_k or "all",
                         "threads": args.threads, "seed": seed,
                         "repeat": rep, **r})
            print(f"  seed {seed}, run {rep}: "
                  f"AUT(F1,48m) = {r['aut_f1']:.6f}  ({r['duration_s']:.0f}s)")

    df = pd.DataFrame(rows)
    path = io.result_path(f"probe-seeds-{args.model}.csv")
    io.write_csv(df, path, keys=["model", "top_k", "threads", "seed", "repeat"])

    print("\n" + "=" * 62)
    print(df.to_string(index=False))
    print("=" * 62)
    print(_verdict(df, args.threads))
    print(f"\n-> {path}")


if __name__ == "__main__":
    main()
