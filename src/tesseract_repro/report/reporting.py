"""Comparing the results we obtain against the numbers P2 publishes.

The point: every number we produce is checked against the paper automatically,
rather than by eye. Without that step, "reproduction" is merely running
something until a number appears.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from tesseract_repro.paper import reference
from tesseract_repro.ml.experiment import Results

# The tolerance for calling a cell a match. The paper rounds to 2 decimals,
# and we use Keras rather than PyTorch for DeepDrebin, so demanding anything
# tighter would be unrealistic.
TOL = 0.02


def table2(res: Results, model: str, metric: str = "f1") -> pd.DataFrame:
    """Rebuild P2's Table 2 (AUT by observation window tau) for one model."""
    rows = []
    for tau, ref in sorted(reference.PAPER_TABLE2.items()):
        if model not in ref:
            continue
        try:
            ours = res.aut_windows(metric, tau)
        except ValueError:
            continue
        paper = ref[model]
        if len(ours) != len(paper):
            continue
        for i, (o, p) in enumerate(zip(ours, paper), start=1):
            rows.append({"tau": tau, "month": i * tau,
                         "ours": round(o, 3), "paper": p,
                         "diff": round(o - p, 3),
                         "ok": abs(o - p) <= TOL})
    return pd.DataFrame(rows)


def summarise(res: Results, model: str, metric: str = "f1") -> str:
    """A compact text block: the overall AUT plus how well Table 2 matches."""
    df = table2(res, model, metric)
    head = reference.PAPER_AUT_F1_48M.get(model)
    ours = res.aut(metric)

    lines = [
        f"AUT({metric.upper()},{res.n_test_periods}m) = {ours:.4f}"
        + (f"   | paper: {head:.2f}   | delta {ours - head:+.3f}"
           if head is not None else ""),
    ]
    if not df.empty:
        n_ok = int(df["ok"].sum())
        lines += [
            f"Table 2: {n_ok}/{len(df)} cells match within +/-{TOL}",
            f"  mean absolute error: {df['diff'].abs().mean():.3f}"
            f"  |  max: {df['diff'].abs().max():.3f}",
        ]
    return "\n".join(lines)


def per_period(res: Results, metrics=("f1", "precision", "recall")) -> pd.DataFrame:
    """Per-test-period metrics, for drawing the performance decay curve (Figure 6)."""
    data = {m: res.metrics[m] for m in metrics if m in res.metrics}
    df = pd.DataFrame(data)
    df.index = np.arange(1, len(df) + 1)
    df.index.name = "test_month"
    return df


# --------------------------------------------------------------------------
# Cumulative estimates (P2 §4.2) — used for Figure 13.
#
# FINDING: `tesseract/metrics.py` already COMPUTES the cumulative counts
# (`tp_cumu`, `fp_cumu`, `tn_cumu`, `fn_cumu`) at every test period, but the
# function that turns them into cumulative F1/Precision/Recall — that is,
# Figure 13 itself — is **entirely commented out** at the end of the file
# (from line 452). The data is there; the code is dead. So we rewrite it here,
# with the same formula as the commented-out block.
#
# Definition (§4.2): the value at X_k is computed over the whole interval
# [W, W + k*delta), not over [W + (k-1)*delta, W + k*delta) alone as the point
# estimate is.

CUMULATIVE_METRICS = ("f1", "precision", "recall",
                      "f1_n", "precision_n", "recall_n")


def aut_over(metrics: dict, metric: str, n: int) -> float:
    """The AUT of `metric` over the FIRST n test periods.

    Needed when two arms have different numbers of test periods: cut both to
    the same n before comparing, otherwise you are comparing two areas over
    x-axes of different length.
    """
    from tesseract import metrics as tm
    sub = {k: list(v)[:n] for k, v in metrics.items() if isinstance(v, list)}
    return float(tm.aut(sub, metric))


def cumulative(metrics: dict, metric: str) -> list[float]:
    """The cumulative estimate of `metric` across the test periods.

    Recomputed from the cumulative counts, NOT a running mean of the point
    estimates — the two differ when test periods have different sample sizes,
    and here they do (December 2018 has only 907 samples against ~5,600 for
    the other months).
    """
    import numpy as np

    if metric not in CUMULATIVE_METRICS:
        raise ValueError(f"unsupported metric {metric!r}")

    tp = np.asarray(metrics["tp_cumu"], dtype=float)
    fp = np.asarray(metrics["fp_cumu"], dtype=float)
    tn = np.asarray(metrics["tn_cumu"], dtype=float)
    fn = np.asarray(metrics["fn_cumu"], dtype=float)

    if metric.endswith("_n"):          # goodware class: swap the two roles
        tp, fp, tn, fn = tn, fn, tp, fp

    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0.0)
        recall = np.where(tp + fn > 0, tp / (tp + fn), 0.0)
        denom = precision + recall
        f1 = np.where(denom > 0, 2 * precision * recall / denom, 0.0)

    return [float(v) for v in
            {"precision": precision, "recall": recall, "f1": f1,
             "precision_n": precision, "recall_n": recall, "f1_n": f1}[metric]]


def aut_cml(metrics: dict, metric: str = "f1") -> float:
    """AUT computed over the cumulative estimate. P2 §4.2 requires calling it AUT_cml."""
    from tesseract import metrics as tm
    return float(tm.aut(cumulative(metrics, metric)))


# --------------------------------------------------------------------------
# Emitting a result table. The `to_csv` + `print(df.to_string())` + print the
# path pattern was copied by hand into 11 of 12 scripts.
def emit(df: pd.DataFrame, name: str, *, keys: list[str] | None = None,
         show: bool = True) -> Path:
    """Write `results/<name>.csv` (merging on `keys` if given) and print it.

    `keys` is passed straight to `tesseract_repro.core.io.write_csv` — see its
    docstring for why merging is mandatory rather than a convenience.
    """
    from tesseract_repro.core import io

    path = io.write_csv(df, io.result_path(f"{name}.csv"), keys=keys)
    if show:
        print(df.to_string(index=False))
    print(f"-> {path}")
    return path
