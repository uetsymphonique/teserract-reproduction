"""The common interface of every time-aware dataset.

Why this file exists. `android.Dataset` and `ember.EmberData` used to be two
**unrelated** classes that both happened to carry an `(X, y, t)` triple.
`experiment.run()` accepted both only through duck typing — nothing guaranteed
that would still hold after an edit, and nowhere was it written down that this
was a contract.

A measurable consequence: in exp10 I had to write `dataclasses.replace(ds,
t=…)` and a subset helper inside the experiment script itself. Both worked
**only with `Dataset`**. Those two operations (`subset`, `with_timestamps`)
are primitives of any time-ordered dataset, so they belong here.

`TimeAwareDataset` is a `Protocol`, not a base class: datasets should not be
forced to inherit, only to satisfy the contract. That lets `ember.EmberData`
satisfy it without touching its class hierarchy, and lets a P3 dataset
(MaMaDroid, MalScan, RAMDA) work with `experiment.run` as soon as it has the
four attributes.
"""
from __future__ import annotations

import dataclasses
from typing import Protocol, TypeVar, runtime_checkable

import numpy as np

__all__ = ["TimeAwareDataset", "subset", "with_timestamps", "time_order"]


@runtime_checkable
class TimeAwareDataset(Protocol):
    """The minimum contract for `experiment.run` to work on a dataset.

    `X` the feature matrix (sparse or dense), `y` binary labels, `t`
    timestamps the same length as `y`. `name` is used only for logging and for
    naming result files — it is part of the contract because every provenance
    artifact needs to know where the data came from.
    """

    X: object
    y: np.ndarray
    t: np.ndarray
    name: str

    def __len__(self) -> int: ...


D = TypeVar("D")


def _rename(ds, changes: dict, suffix: str | None) -> None:
    """Rename `name`, but only when it is a real dataclass field.

    `ember.EmberData` exposes `name` as a property (derived from `release`),
    so `dataclasses.replace` would raise if given it. Silently skipping is
    correct here: a derived name follows its source field by itself.
    """
    if not suffix:
        return
    fields = {f.name for f in dataclasses.fields(ds)}
    if "name" in fields:
        changes["name"] = f"{ds.name}/{suffix}"


def subset(ds: D, idx, *, suffix: str | None = None) -> D:
    """Slice by ROW, returning the same type as `ds`.

    `idx` is a boolean mask or an index array. Feature names are **kept**:
    slicing rows does not touch columns, so dropping them would be wrong (and
    would cost a re-read of 2.66 million strings if anyone asked for them
    later).
    """
    if not dataclasses.is_dataclass(ds):
        raise TypeError(f"subset needs a dataclass, got {type(ds).__name__}")
    idx = np.asarray(idx)
    changes = {"X": ds.X[idx], "y": ds.y[idx], "t": ds.t[idx]}
    _rename(ds, changes, suffix)
    return dataclasses.replace(ds, **changes)


def with_timestamps(ds: D, t: np.ndarray, *, suffix: str | None = None) -> D:
    """Swap the time axis, keeping X and y as they are.

    This is the central operation of exp10: the same set of samples, two
    different timestamp columns (`dex_date` and `vt_scan_date`), both of which
    satisfy C1.
    """
    if not dataclasses.is_dataclass(ds):
        raise TypeError(f"with_timestamps needs a dataclass, got {type(ds).__name__}")
    t = np.asarray(t)
    if len(t) != len(ds.y):
        raise ValueError(f"t has length {len(t)} but y has length {len(ds.y)}")
    changes = {"t": t}
    _rename(ds, changes, suffix)
    return dataclasses.replace(ds, **changes)


def time_order(ds: TimeAwareDataset) -> np.ndarray:
    """Indices that order the samples by ascending time (stable sort)."""
    return np.argsort(ds.t, kind="stable")
