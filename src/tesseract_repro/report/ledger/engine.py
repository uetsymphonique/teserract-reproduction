"""Bộ máy sổ cái: gom các collector, kiểm độ phủ, kết xuất Markdown.

Không biết gì về nội dung P2 — kiến thức ấy nằm ở `collectors.py` và
`inventory.py`. Nhờ vậy đổi cách chấm điểm hay cách in bảng không phải mở
file 500 dòng chứa số liệu bài báo.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from tesseract_repro.report.ledger.collectors import COLLECTORS
from tesseract_repro.report.ledger.inventory import EXTRA_ARTIFACTS, INVENTORY
from tesseract_repro.report.ledger.row import Row

__all__ = ["collect", "to_markdown", "check_coverage", "coverage_summary",
           "_artifact_key", "INVENTORY", "EXTRA_ARTIFACTS"]

COLUMNS = ["artifact", "model", "quantity", "ours", "paper", "delta",
           "status", "source", "command", "note"]

def _artifact_key(name: str) -> str:
    """'Hình 2c' -> 'Hình 2'. Panel con thuộc về hiện vật mẹ."""
    import re
    m = re.match(r"(Hình|Bảng)\s*(\d+)", name)
    return f"{m.group(1)} {m.group(2)}" if m else name


def check_coverage(df: pd.DataFrame) -> None:
    """Khẳng định mỗi hiện vật trong kiểm kê đều có ít nhất một dòng.

    Ném `AssertionError` chứ không in cảnh báo: một sổ cái thiếu hiện vật mà
    vẫn sinh ra được thì chính nó trở thành nguồn của con số sai.
    """
    seen = {_artifact_key(a) for a in df.artifact}
    known = set(INVENTORY) | set(EXTRA_ARTIFACTS)
    missing = sorted(set(INVENTORY) - seen)
    unknown = sorted(seen - known)
    problems = []
    if missing:
        problems.append(f"hiện vật trong kiểm kê nhưng KHÔNG có collector: {missing}")
    if unknown:
        problems.append(f"có dòng nhưng không nằm trong kiểm kê: {unknown}")
    if problems:
        raise AssertionError("sổ cái không phủ hết kiểm kê — " + " | ".join(problems))


def coverage_summary(df: pd.DataFrame) -> tuple[int, int, list[str]]:
    """(số hiện vật đã có con số, tổng kiểm kê, danh sách chưa có).

    "Đã có con số" = có ít nhất một dòng khác `thieu`. Một hiện vật mà mọi
    dòng đều `thieu` thì chưa tái lập được, dù nó đã xuất hiện trong sổ cái.
    """
    done = {_artifact_key(a) for a in df[df.status != "thieu"].artifact}
    have = [k for k in INVENTORY if k in done]
    return len(have), len(INVENTORY), [k for k in INVENTORY if k not in done]




def collect() -> pd.DataFrame:
    """Chạy mọi collector đã khai báo, theo đúng thứ tự khai báo."""
    rows: list[Row] = []
    for fn in COLLECTORS.values():
        rows += fn()
    df = pd.DataFrame([vars(r.finish()) for r in rows])[COLUMNS]
    check_coverage(df)
    return df


def to_markdown(df: pd.DataFrame) -> str:
    import platform
    from datetime import datetime

    counts = df.status.value_counts().to_dict()
    out = ["# Sổ cái kết quả tái lập — P2 (TESSERACT Extended)", "",
           f"Sinh lúc {datetime.now().isoformat(timespec='seconds')} · "
           f"Python {platform.python_version()} · numpy {np.__version__} · "
           f"pandas {pd.__version__}", "",
           "Mỗi dòng: con số của ta, con số bài báo công bố (nếu có), và "
           "**lệnh sinh ra nó**. `khong_so` nghĩa là bài báo không công bố "
           "giá trị tương ứng — không phải ta thất bại.", "",
           "| trạng thái | số dòng |", "|---|---|"]
    for k in ("khop", "lech", "khong_so", "thieu"):
        out.append(f"| {k} | {counts.get(k, 0)} |")
    out += ["", "## Chi tiết", "",
            "| hiện vật | mô hình | đại lượng | ta | bài báo | lệch | tt | nguồn | ghi chú |",
            "|---|---|---|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        f = lambda v: "" if v is None or (isinstance(v, float) and np.isnan(v)) else v
        out.append("| " + " | ".join(str(f(r[c])) for c in
                   ("artifact", "model", "quantity", "ours", "paper", "delta",
                    "status", "source", "note")) + " |")
    out += ["", "## Lệnh tái sinh", ""]
    for cmd in sorted(set(df.command) - {"— (không chạy được)"}):
        out.append(f"- `{cmd}`")
    return "\n".join(out) + "\n"
