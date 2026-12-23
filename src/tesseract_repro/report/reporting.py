"""Đối chiếu kết quả chạy được với số liệu P2 công bố.

Mục đích: mọi con số sinh ra đều được tự động so với bài báo, thay vì phải mắt
thường dò lại. Thiếu bước này thì "tái lập" chỉ là chạy cho ra một con số nào đó.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from tesseract_repro.paper import reference
from tesseract_repro.ml.experiment import Results

# Ngưỡng coi là khớp. Bài báo làm tròn 2 chữ số, và ta dùng Keras thay PyTorch
# cho DeepDrebin, nên đòi khớp chặt hơn là không thực tế.
TOL = 0.02


def table2(res: Results, model: str, metric: str = "f1") -> pd.DataFrame:
    """Dựng lại Bảng 2 của P2 (AUT theo cửa sổ quan sát τ) cho một mô hình."""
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
    """Một khối văn bản gọn: AUT tổng thể + mức khớp Bảng 2."""
    df = table2(res, model, metric)
    head = reference.PAPER_AUT_F1_48M.get(model)
    ours = res.aut(metric)

    lines = [
        f"AUT({metric.upper()},{res.n_test_periods}m) = {ours:.4f}"
        + (f"   | bài báo: {head:.2f}   | lệch {ours - head:+.3f}"
           if head is not None else ""),
    ]
    if not df.empty:
        n_ok = int(df["ok"].sum())
        lines += [
            f"Bảng 2: khớp {n_ok}/{len(df)} ô trong dung sai ±{TOL}",
            f"  sai số tuyệt đối trung bình: {df['diff'].abs().mean():.3f}"
            f"  |  lớn nhất: {df['diff'].abs().max():.3f}",
        ]
    return "\n".join(lines)


def per_period(res: Results, metrics=("f1", "precision", "recall")) -> pd.DataFrame:
    """Bảng chỉ số theo từng kỳ test, để vẽ đường suy giảm hiệu năng (Hình 6)."""
    data = {m: res.metrics[m] for m in metrics if m in res.metrics}
    df = pd.DataFrame(data)
    df.index = np.arange(1, len(df) + 1)
    df.index.name = "test_month"
    return df


# --------------------------------------------------------------------------
# Ước lượng tích luỹ (P2 §4.2) — dùng cho Hình 13.
#
# PHÁT HIỆN: `tesseract/metrics.py` TÍNH sẵn các số đếm tích luỹ
# (`tp_cumu`, `fp_cumu`, `tn_cumu`, `fn_cumu`) ở mỗi kỳ test, nhưng hàm biến
# chúng thành F1/Precision/Recall tích luỹ — tức chính Hình 13 — thì **bị
# comment toàn bộ** ở cuối file (dòng 452 trở đi). Dữ liệu có, code chết.
# Nên ta viết lại ở đây, cùng công thức với đoạn bị comment.
#
# Định nghĩa (§4.2): giá trị tại X_k tính trên toàn bộ khoảng [W, W + k∆),
# chứ không phải riêng [W + (k−1)∆, W + k∆) như ước lượng điểm.

CUMULATIVE_METRICS = ("f1", "precision", "recall",
                      "f1_n", "precision_n", "recall_n")


def aut_over(metrics: dict, metric: str, n: int) -> float:
    """AUT của `metric` tính trên n kỳ test ĐẦU TIÊN.

    Cần khi hai nhánh có số kỳ test khác nhau: cắt về cùng n rồi mới so, nếu
    không thì đang so hai diện tích trên hai trục hoành khác độ dài.
    """
    from tesseract import metrics as tm
    sub = {k: list(v)[:n] for k, v in metrics.items() if isinstance(v, list)}
    return float(tm.aut(sub, metric))


def cumulative(metrics: dict, metric: str) -> list[float]:
    """Ước lượng tích luỹ của `metric` qua từng kỳ test.

    Tính lại từ số đếm tích luỹ, KHÔNG phải trung bình cộng dồn của ước lượng
    điểm — hai thứ khác nhau khi các kỳ test có cỡ mẫu khác nhau, mà ở đây thì
    có (tháng 12/2018 chỉ có 907 mẫu so với 5.600 các tháng khác).
    """
    import numpy as np

    if metric not in CUMULATIVE_METRICS:
        raise ValueError(f"không hỗ trợ chỉ số {metric!r}")

    tp = np.asarray(metrics["tp_cumu"], dtype=float)
    fp = np.asarray(metrics["fp_cumu"], dtype=float)
    tn = np.asarray(metrics["tn_cumu"], dtype=float)
    fn = np.asarray(metrics["fn_cumu"], dtype=float)

    if metric.endswith("_n"):          # lớp goodware: đảo vai trò hai lớp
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
    """AUT tính trên ước lượng tích luỹ. P2 §4.2 yêu cầu ghi rõ là AUT_cml."""
    from tesseract import metrics as tm
    return float(tm.aut(cumulative(metrics, metric)))


# --------------------------------------------------------------------------
# Xuất bảng kết quả. Khuôn `to_csv` + `print(df.to_string())` + in đường dẫn
# đang được chép tay ở 11/12 script.
def emit(df: pd.DataFrame, name: str, *, keys: list[str] | None = None,
         show: bool = True) -> Path:
    """Ghi `results/<name>.csv` (gộp theo `keys` nếu có) và in ra màn hình.

    `keys` được chuyển thẳng cho `tesseract_repro.io.write_csv` — xem docstring ở đó để
    biết vì sao việc gộp là bắt buộc chứ không phải tiện nghi.
    """
    from tesseract_repro.core import io

    path = io.write_csv(df, io.result_path(f"{name}.csv"), keys=keys)
    if show:
        print(df.to_string(index=False))
    print(f"-> {path}")
    return path
