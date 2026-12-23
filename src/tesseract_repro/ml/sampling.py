"""Manipulating the **spatial** distribution (malware ratio) and time windows.

Spatial bias (P2 §3.3) is a malware/goodware ratio in the training or test set
that does not reflect reality. This module provides the slices needed for
Figure 3, Figure 5 and Table 1.

The downsampling itself is delegated to the authors' own
`tesseract.spatial.downsample_to_rate`.

A REPRODUCIBILITY WARNING
-------------------------
That function draws its sample with Python's **standard library**
`random.sample` (spatial.py lines 332/336), not numpy, and it takes **no seed
argument**. In the source the authors released, the line `random.seed(33)` is
**commented out** (line 257). So every number in P2's Figure 3, Figure 5 and
Table 1 rests on one unseeded draw, and re-running produces different numbers.

Measured: for one and the same Table 1 cell, three runs gave
F1 = 0.9541 / 0.9501 / 0.9487. The sample *sizes* are fixed (they follow from
arithmetic), but the sample *identities* are not.

Here we seed **both** RNGs before each call, so our results repeat. Use
`seed=` to measure that sensitivity on purpose.
"""
from __future__ import annotations

import random

import numpy as np

from tesseract_repro.settings import Settings, resolve

__all__ = ["years_mask", "class_year_mask", "slice_years", "to_mw_rate",
           "describe"]


def years_mask(t: np.ndarray, years) -> np.ndarray:
    """Mask of the samples whose timestamp falls inside `years`."""
    wanted = set(years)
    return np.fromiter((d.year in wanted for d in t), dtype=bool, count=len(t))


def slice_years(ds, years) -> tuple:
    """Slice a dataset's `(X, y, t)` triple by a list of years.

    These three lines used to be duplicated in `fig03_05_spatial_bias` and
    `fig07_algorithm1` under two different names (`_slice`, `_slice_year`).
    """
    m = years_mask(ds.t, years)
    return ds.X[m], ds.y[m], ds.t[m]


def class_year_mask(y: np.ndarray, t: np.ndarray,
                    gw_years, mw_years) -> np.ndarray:
    """A mask that lets goodware and malware come from **different years**.

    This is row 3 of Table 1: the gw and mw time windows do not overlap, which
    lets the classifier learn to tell *eras* apart instead of telling benign
    from malicious.
    """
    return ((y == 0) & years_mask(t, gw_years)) | \
           ((y == 1) & years_mask(t, mw_years))


def to_mw_rate(X, y: np.ndarray, t: np.ndarray, rate: float,
               seed: int | None = None, *,
               settings: Settings | None = None):
    """Downsample so that the malware ratio is exactly `rate`.

    Returns the trimmed (X, y, t). If the current ratio already equals `rate`,
    nothing is removed.
    """
    from tesseract import spatial

    if seed is None:
        seed = resolve(settings).seed

    # BOTH must be seeded: the function uses random.sample (to draw) and
    # np.random.normal (for noise). Seeding only one leaves it non-deterministic.
    random.seed(seed)
    np.random.seed(seed)
    idx = spatial.downsample_to_rate(y, rate)
    idx = np.asarray(idx)
    idx.sort()                      # keep chronological order
    return X[idx], y[idx], t[idx]


def describe(y: np.ndarray, label: str = "") -> str:
    n, m = len(y), int((y == 1).sum())
    return f"{label}n={n:,} mw={m:,} ({m / n:.1%})" if n else f"{label}empty"
