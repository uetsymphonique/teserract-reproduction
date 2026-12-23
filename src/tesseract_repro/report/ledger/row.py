"""Đơn vị của sổ cái: một dòng, và vài hàm đọc kết quả dùng chung.

Tách khỏi `collectors.py` vì hai lý do đổi khác nhau: `Row` đổi khi ta đổi
*cách ghi chép* (thêm cột, đổi dung sai), còn collector đổi khi ta đọc thêm
một hiện vật của bài báo.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from tesseract_repro.core import config

__all__ = ["Row", "TOL_AUT", "_res", "_load_json", "_load_csv", "_aut",
           "_missing"]

TOL_AUT = 0.05          # cùng ngưỡng đã dùng cho Bảng 1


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
            self.status = "khong_so"
        elif isinstance(self.ours, (int, float)) and isinstance(
                self.paper, (int, float)):
            self.delta = round(float(self.ours) - float(self.paper), 4)
            self.status = "khop" if abs(self.delta) <= TOL_AUT else "lech"
        return self


def _res(name: str) -> Path:
    return config.RESULTS_DIR / name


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
               status="thieu", note="chưa chạy")

