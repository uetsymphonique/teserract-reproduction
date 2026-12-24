#!/usr/bin/env python
"""Probe — does `enable_op_determinism()` make the GPU reproducible?

WHY THIS EXISTS. Finding 17 showed that pinning the device to the CPU, pinning
all three thread pools, the seed and the code hash is enough to reproduce a
result bit for bit. The obvious objection is that this amounts to "do not use
a GPU", which is not advice anyone can follow: the GPU is why these models are
trainable at all.

TensorFlow ships a switch for this, `tf.config.experimental.enable_op_
determinism()`. This project has recorded `op_determinism: false` on every GPU
result and never turned it on. So the switch is an untested claim sitting in
our own provenance field, and the project should either rely on it or say
plainly that it does not work.

THE DESIGN. Two arms, each run twice on the GPU at a fixed seed:

    off  = the status quo; the control, and expected to disagree with itself
    on   = the switch enabled before any model is built

    within(arm) = |run2 - run1|

`within(off) > 0` proves the probe can see the non-determinism at all -- without
it, `within(on) == 0` would mean nothing, since any pair of runs might agree by
luck on a quiet machine. Only the pair of numbers supports a conclusion.

The wall-clock ratio between the arms is recorded too, and is not a by-product:
"what does determinism cost" is the question a practitioner asks immediately
after "is it available".

Examples
--------
    python experiments/probe_gpu_determinism.py --top-k 10000
    python experiments/probe_gpu_determinism.py --repeats 3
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


def _worker(model: str, top_k: int | None, seed: int, determinism: bool) -> None:
    """One measurement. The switch must be flipped before any op is created."""
    if determinism:
        import tensorflow as tf
        tf.config.experimental.enable_op_determinism()

    from tesseract_repro.ml import experiment
    from tesseract_repro.ml.datasets import android

    ds = android.load()
    cfg = experiment.RunConfig(name="tmp-gpudetprobe", model=model,
                               top_k_features=top_k,
                               model_overrides={"seed": seed})
    res = experiment.run(ds, cfg, save=False)
    print("RESULT " + json.dumps({
        "aut_f1": round(res.aut("f1"), 6),
        "aut_precision": round(res.aut("precision"), 6),
        "aut_recall": round(res.aut("recall"), 6),
        "duration_s": res.duration_s,
        "device": res.environment.get("device", "?"),
        # Read back from TensorFlow, not from our own flag: the point is to
        # learn whether the switch took, not to repeat what we asked for.
        "op_determinism": res.environment.get("op_determinism", "?"),
    }))


def _measure(model: str, top_k: int | None, seed: int, determinism: bool) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k != "CUDA_VISIBLE_DEVICES"}      # let the GPU be seen
    cmd = [sys.executable, __file__, "--worker", "--model", model,
           "--seed", str(seed)] + (["--top-k", str(top_k)] if top_k else [])
    if determinism:
        cmd.append("--determinism")
    out = subprocess.run(cmd, capture_output=True, text=True, env=env)
    for line in out.stdout.splitlines():
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT "):])
    raise RuntimeError(
        f"the worker (determinism={determinism}) printed no result:\n"
        f"{out.stdout[-2000:]}\n{out.stderr[-2000:]}")


def _verdict(df: pd.DataFrame) -> str:
    def within(arm: str) -> float:
        a = df[df.arm == arm].aut_f1
        return float(a.max() - a.min())

    off, on = within("off"), within("on")
    lines = [f"within(off) = {off:.6f}   (the control: can we see the problem?)",
             f"within(on)  = {on:.6f}   (with enable_op_determinism)"]

    gpu = sorted(df[df.arm == "on"].device.unique())
    flag = sorted(df[df.arm == "on"].op_determinism.unique())
    lines.append(f"arm 'on' ran on {gpu}, TensorFlow reports "
                 f"op_determinism={flag}")

    if "gpu" not in gpu:
        lines.append("VERDICT: inconclusive -- the 'on' arm did not reach a "
                     "GPU, so this says nothing about GPU determinism.")
    elif off == 0:
        lines.append("VERDICT: inconclusive -- the control arm reproduced "
                     "itself, so the probe never saw the non-determinism it "
                     "was built to test. Repeat with more runs.")
    elif on == 0:
        lines.append("VERDICT: the switch WORKS. GPU results are reproducible "
                     "once enable_op_determinism() is called, so the finding "
                     "is not 'avoid the GPU' but 'record and set this flag'.")
    else:
        lines.append("VERDICT: the switch is NOT sufficient. GPU results still "
                     "disagree with themselves with determinism enabled.")

    d_off = df[df.arm == "off"].duration_s.mean()
    d_on = df[df.arm == "on"].duration_s.mean()
    if d_off > 0:
        lines.append(f"PRICE: {d_on:.0f}s vs {d_off:.0f}s, "
                     f"x{d_on / d_off:.2f} wall clock.")
    return "\n".join(lines)


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True,
                             top_k=True, top_k_default=None,
                             seed=True, seed_default=0)
    ap.add_argument("--repeats", type=int, default=2,
                    help="runs per arm; 2 is the minimum that gives a control")
    ap.add_argument("--determinism", action="store_true",
                    help=argparse.SUPPRESS)
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.worker:
        _worker(args.model, args.top_k, args.seed, args.determinism)
        return

    tesseract_repro.setup_logging()
    rows = []
    for arm, det in (("off", False), ("on", True)):
        for rep in range(1, args.repeats + 1):
            r = _measure(args.model, args.top_k, args.seed, det)
            rows.append({"model": args.model, "top_k": args.top_k or "all",
                         "seed": args.seed, "arm": arm, "repeat": rep, **r})
            print(f"  determinism {arm:<3} run {rep}: "
                  f"AUT(F1,48m) = {r['aut_f1']:.6f}  ({r['duration_s']:.0f}s, "
                  f"{r['device']})")

    df = pd.DataFrame(rows)
    path = io.result_path(f"probe-gpudet-{args.model}.csv")
    io.write_csv(df, path, keys=["model", "top_k", "seed", "arm", "repeat"])

    print("\n" + "=" * 62)
    print(df.to_string(index=False))
    print("=" * 62)
    print(_verdict(df))
    print(f"\n-> {path}")


if __name__ == "__main__":
    main()
