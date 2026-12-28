"""The traceability matrix's unit: one row, plus a few shared result-reading helpers.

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
    #: Tolerance for THIS row. `None` means TOL_AUT, which is calibrated for
    #: AUT *levels* (0-1) and is far too loose for a quantity that is itself
    #: a difference. P2's Algorithm 1 claims a gain of +0.03 on EMBER; we
    #: measure -0.0088. Under TOL_AUT = 0.05 that scored `match`, i.e. the
    #: traceability matrix reported a claim as reproduced while our number had the
    #: opposite SIGN. A row that compares two deltas must say so.
    tol: float | None = None

    def finish(self) -> "Row":
        if self.status:
            return self
        if self.paper is None:
            self.status = "no_number"
        elif isinstance(self.ours, (int, float)) and isinstance(
                self.paper, (int, float)):
            self.delta = round(float(self.ours) - float(self.paper), 4)
            tol = TOL_AUT if self.tol is None else self.tol
            self.status = "match" if abs(self.delta) <= tol else "mismatch"
        return self

    def sign_flips(self) -> bool:
        """True when ours and the paper's value point opposite ways.

        Only meaningful for a row whose quantity can be negative — a gain,
        a difference, a trend. It is never a pass/fail by itself; it is the
        thing a reader should be told about regardless of tolerance.
        """
        if not (isinstance(self.ours, (int, float))
                and isinstance(self.paper, (int, float))):
            return False
        return float(self.ours) * float(self.paper) < 0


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

