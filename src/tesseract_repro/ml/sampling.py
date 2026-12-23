"""Thao tác phân bố **không gian** (tỉ lệ malware) và chọn theo khung thời gian.

Thiên lệch không gian (P2 §3.3) là việc tỉ lệ malware/goodware trong tập train
hoặc test không phản ánh thực tế. Module này cung cấp các phép cắt cần cho
Hình 3, Hình 5 và Bảng 1.

Phần hạ mẫu uỷ quyền cho `tesseract.spatial.downsample_to_rate` của chính nhóm
tác giả.

CẢNH BÁO VỀ TÍNH TÁI LẬP
------------------------
Hàm đó chọn mẫu bằng `random.sample` của **thư viện chuẩn Python** (spatial.py
dòng 332/336), không phải numpy, và **không nhận tham số seed**. Trong mã nguồn
tác giả phát hành, dòng `random.seed(33)` bị **comment lại** (dòng 257). Nghĩa là
mọi con số của Hình 3, Hình 5 và Bảng 1 trong P2 đều dựa trên một lần rút mẫu
không gieo hạt, và chạy lại sẽ ra số khác.

Đo được: cùng một ô của Bảng 1, ba lần chạy cho F1 = 0,9541 / 0,9501 / 0,9487.
Số *lượng* mẫu thì cố định (do số học), nhưng *danh tính* mẫu thì không.

Ở đây ta gieo hạt **cả hai** RNG trước mỗi lần gọi, nên kết quả của ta lặp lại
được. Dùng `seed=` để đo chính độ nhạy này.
"""
from __future__ import annotations

import random

import numpy as np

from tesseract_repro.settings import Settings, resolve

__all__ = ["years_mask", "class_year_mask", "slice_years", "to_mw_rate",
           "describe"]


def years_mask(t: np.ndarray, years) -> np.ndarray:
    """Mặt nạ các mẫu có dấu thời gian rơi vào `years`."""
    wanted = set(years)
    return np.fromiter((d.year in wanted for d in t), dtype=bool, count=len(t))


def slice_years(ds, years) -> tuple:
    """Cắt bộ ba `(X, y, t)` của một dataset theo danh sách năm.

    Ba dòng này trước đây nằm trùng trong `fig03_05_spatial_bias` và
    `fig07_algorithm1` dưới hai cái tên khác nhau (`_slice`, `_slice_year`).
    """
    m = years_mask(ds.t, years)
    return ds.X[m], ds.y[m], ds.t[m]


def class_year_mask(y: np.ndarray, t: np.ndarray,
                    gw_years, mw_years) -> np.ndarray:
    """Mặt nạ cho phép goodware và malware đến từ **những năm khác nhau**.

    Đây chính là dòng 3 của Bảng 1: cửa sổ thời gian của gw và mw không chồng
    lấn, khiến bộ phân lớp có thể học cách phân biệt *thời kỳ* thay vì phân biệt
    lành tính / độc hại.
    """
    return ((y == 0) & years_mask(t, gw_years)) | \
           ((y == 1) & years_mask(t, mw_years))


def to_mw_rate(X, y: np.ndarray, t: np.ndarray, rate: float,
               seed: int | None = None, *,
               settings: Settings | None = None):
    """Hạ mẫu để tỉ lệ malware đúng bằng `rate`.

    Trả về (X, y, t) đã cắt. Nếu tỉ lệ hiện tại đã bằng `rate` thì giữ nguyên.
    """
    from tesseract import spatial

    if seed is None:
        seed = resolve(settings).seed

    # Phải gieo CẢ HAI: hàm dùng random.sample (chọn mẫu) và np.random.normal
    # (nhiễu). Gieo thiếu một cái là kết quả hết tất định.
    random.seed(seed)
    np.random.seed(seed)
    idx = spatial.downsample_to_rate(y, rate)
    idx = np.asarray(idx)
    idx.sort()                      # giữ thứ tự thời gian
    return X[idx], y[idx], t[idx]


def describe(y: np.ndarray, label: str = "") -> str:
    n, m = len(y), int((y == 1).sum())
    return f"{label}n={n:,} mw={m:,} ({m / n:.1%})" if n else f"{label}rỗng"
