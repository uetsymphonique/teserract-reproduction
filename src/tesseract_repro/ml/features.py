"""Chọn lọc đặc trưng (P2 §2.4).

P2 giảm không gian đặc trưng Drebin xuống **top-10,000** theo trị tuyệt đối lớn
nhất của vector trọng số w từ SVM tuyến tính, và cho thấy việc này gần như không
ảnh hưởng hiệu năng trong khi giảm mạnh chi phí tính toán.

Điểm cần cẩn thận về phương pháp: SVM vòng một **chỉ được huấn luyện trên tập
train**. Nếu fit trên toàn bộ dữ liệu rồi mới chia thì đã rò rỉ thông tin tương
lai vào bước chọn đặc trưng — đúng loại thiên lệch mà cả bài báo đang chống lại.
"""
from __future__ import annotations

import logging

import numpy as np

from tesseract_repro.ml import models
from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)


def top_k_indices(clf, k: int) -> np.ndarray:
    """Chỉ số của k đặc trưng có |w| lớn nhất."""
    if not hasattr(clf, "coef_"):
        raise TypeError(f"{type(clf).__name__} không có coef_")
    w = np.abs(np.asarray(clf.coef_).ravel())
    if k >= w.size:
        return np.arange(w.size)
    return np.argpartition(w, -k)[-k:]


def fit_selector(X_train, y_train, k: int | Unset = UNSET, *,
                 settings: Settings | None = None) -> np.ndarray:
    """Huấn luyện SVM vòng một trên *chỉ tập train*, trả về chỉ số top-k.

    `k` để trống -> lấy từ `Settings` (10.000, §2.4). Phân giải ở đây là
    **lúc gọi**; bản cũ ghi `k = config.TOP_K_FEATURES` ngay trên dòng `def`,
    nghĩa là giá trị bị đóng băng lúc import và sửa `config` sau đó vô tác dụng.
    """
    if k is UNSET:
        k = resolve(settings).top_k_features
    log.info("chọn đặc trưng: fit SVM vòng một trên %d mẫu …", X_train.shape[0])
    probe = models.drebin_svm(settings=settings).fit(X_train, y_train)
    idx = np.sort(top_k_indices(probe, k))
    log.info("  giữ %d / %d đặc trưng", idx.size, X_train.shape[1])
    return idx
