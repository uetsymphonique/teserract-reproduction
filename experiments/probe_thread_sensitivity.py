#!/usr/bin/env python
"""Probe — does the CPU thread count change the numbers?

WHY THIS EXISTS. Figure 2c was re-run and did not reproduce: AUT(F1,48m) went
0.419376 -> 0.413583, with only 2 of 48 test periods identical. The stored run
had used 16 CPU threads (NOTES.md records it); the re-run used the machine
default. Thread count fixes the order in which floating-point reductions are
summed, so this is a sufficient explanation — but a plausible mechanism is not
a measurement, and the project has already been burned once today by treating
a recollection as evidence.

THE DESIGN. Each thread count is run TWICE. The repeat is the control, and it
is the whole point: without it a difference between 16 and 32 threads cannot
be told apart from a difference between any two runs. So the probe reports two
quantities side by side:

    within  = |run2 - run1| at a FIXED thread count   -> is it reproducible?
    across  = spread of run 1 over thread counts      -> does the count matter?

Only `across > within` licenses the claim that thread count moves the number.

Each measurement runs in its own process, because the thread pools are sized
from environment variables read when numpy, OpenBLAS and TensorFlow are first
imported — setting them inside a running process is too late.

Examples
--------
    python experiments/probe_thread_sensitivity.py --model drebin --top-k 10000
    python experiments/probe_thread_sensitivity.py --threads 1 8 16 --repeats 3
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

#: Set every pool we can name. OpenBLAS, MKL and OpenMP each read their own
#: variable, and TensorFlow reads two more; leaving one unset would let that
#: library pick its own width and quietly spoil the comparison.
_POOL_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "TF_NUM_INTRAOP_THREADS", "TF_NUM_INTEROP_THREADS")


def _worker(model: str, top_k: int | None) -> None:
    """One measurement, in a process whose thread pools are already sized."""
    from tesseract_repro.ml import experiment
    from tesseract_repro.ml.datasets import android

    ds = android.load()
    cfg = experiment.RunConfig(name="tmp-threadprobe", model=model,
                               top_k_features=top_k)
    # `save=False`: a probe must not leave a run file in `results/runs/`
    # pretending to be one of the paper's artifacts.
    res = experiment.run(ds, cfg, save=False)
    print("RESULT " + json.dumps({
        "aut_f1": round(res.aut("f1"), 6),
        "aut_precision": round(res.aut("precision"), 6),
        "aut_recall": round(res.aut("recall"), 6),
        "duration_s": res.duration_s,
        "device": res.environment.get("device", "?"),
    }))


def _measure(model: str, top_k: int | None, threads: int) -> dict:
    env = dict(os.environ, CUDA_VISIBLE_DEVICES="",      # CPU only: the GPU is
               **{v: str(threads) for v in _POOL_VARS})  # non-deterministic
    out = subprocess.run(
        [sys.executable, __file__, "--worker", "--model", model]
        + (["--top-k", str(top_k)] if top_k else []),
        capture_output=True, text=True, env=env)
    for line in out.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT "):])
    raise RuntimeError(f"the worker at {threads} threads printed no result:\n"
                       f"{out.stdout[-2000:]}\n{out.stderr[-2000:]}")


def _verdict(df: pd.DataFrame) -> str:
    """Compare run-to-run noise against the spread over thread counts."""
    within = (df.groupby("threads").aut_f1.max()
              - df.groupby("threads").aut_f1.min()).max()
    first = df[df.repeat == 1].aut_f1
    across = float(first.max() - first.min())
    lines = [f"within a thread count, worst |run2-run1| = {within:.6f}",
             f"across thread counts,  spread of run 1   = {across:.6f}"]
    if within == 0 and across == 0:
        lines.append("VERDICT: thread count does not move the number, and each "
                     "count is reproducible. The result is device-stable.")
    elif within == 0:
        lines.append("VERDICT: each thread count is reproducible ON ITS OWN, but "
                     "different counts disagree. The thread count is part of the "
                     "experiment's configuration and must be recorded.")
    else:
        lines.append("VERDICT: the number is not reproducible even at a FIXED "
                     "thread count, so thread count is not the whole story.")
    return "\n".join(lines)


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, top_k=True, top_k_default=None)
    ap.add_argument("--threads", nargs="+", type=int, default=[1, 8, 16, 32, 64])
    ap.add_argument("--repeats", type=int, default=2,
                    help="runs per thread count; 2 is the minimum that gives "
                         "a control")
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.worker:
        _worker(args.model, args.top_k)
        return

    tesseract_repro.setup_logging()
    rows = []
    for threads in args.threads:
        for rep in range(1, args.repeats + 1):
            r = _measure(args.model, args.top_k, threads)
            rows.append({"model": args.model, "top_k": args.top_k or "all",
                         "threads": threads, "repeat": rep, **r})
            print(f"  {threads:>3} threads, run {rep}: "
                  f"AUT(F1,48m) = {r['aut_f1']:.6f}  ({r['duration_s']:.0f}s)")

    df = pd.DataFrame(rows)
    path = io.result_path(f"probe-threads-{args.model}.csv")
    io.write_csv(df, path, keys=["model", "top_k", "threads", "repeat"])

    print("\n" + "=" * 62)
    print(df.to_string(index=False))
    print("=" * 62)
    print(_verdict(df))
    print(f"\n-> {path}")


if __name__ == "__main__":
    main()
