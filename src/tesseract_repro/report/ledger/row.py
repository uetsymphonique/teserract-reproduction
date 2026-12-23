"""The ledger's unit: one row, plus a few shared result-reading helpers.

Kept apart from `collectors.py` because the two change for different reasons:
`Row` changes when we change *how we record* (a new column, a new tolerance),
while a collector changes when we read one more artifact of the paper.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from tesseract_repro.core import io

__all__ = ["Row", "TOL_AUT", "_res", "_load_json", "_load_csv", "_aut",
           "_missing"]

TOL_AUT = 0.05          # the same tolerance already used for Table 1


@dataclass
class Row:
    artifact: str
    model: str
    quantity: str
    ours: float | str | None
    paper: float | str | None
    source: str
    command: str
    delta: float | None = None
    status: str = ""
    note: str = ""

    def finish(self) -> "Row":
        if self.status:
            return self
        if self.paper is None:
            self.status = "no_number"
        elif isinstance(self.ours, (int, float)) and isinstance(
                self.paper, (int, float)):
            self.delta = round(float(self.ours) - float(self.paper), 4)
            self.status = "match" if abs(self.delta) <= TOL_AUT else "mismatch"
        return self


def _res(name: str) -> Path:
    return io.result_path(name)


def _load_json(name: str):
    p = _res(name)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _load_csv(name: str):
    p = _res(name)
    return pd.read_csv(p) if p.exists() else None


def _aut(metrics: dict, metric: str = "f1") -> float:
    from tesseract import metrics as tm
    return float(tm.aut(metrics, metric))


def _missing(artifact, model, quantity, source, command) -> Row:
    return Row(artifact, model, quantity, None, None, source, command,
               status="missing", note="not run yet")

