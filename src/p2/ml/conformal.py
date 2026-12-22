"""Đánh giá bảo giác quy nạp (ICE) cho cơ chế từ chối — P2 §6.1, Hình 12.

Hiện thực lại `tesseract.transcendent` ở dạng vector hoá. Ngữ nghĩa giữ
NGUYÊN, đã kiểm chứng khớp từng giá trị với bản gốc (xem tests).

VÌ SAO PHẢI VIẾT LẠI — chi phí, không phải ngữ nghĩa
-----------------------------------------------------
Bản gốc dùng vòng lặp Python lồng nhau:

  * `get_svm_ncms` gọi `decision_function(single_x)` cho **từng dòng một**
    (~260.000 lời gọi sklearn trên ma trận thưa cho 48 tháng test);
  * `compute_single_cred_p_value` duyệt **toàn bộ** mảng NCM hiệu chuẩn cho
    **mỗi** điểm test → ~260.000 × 14.000 ≈ 3,6 tỉ phép so sánh.

Ở đây: một lời gọi `decision_function` cho cả tháng, và `np.searchsorted` trên
mảng NCM hiệu chuẩn đã sắp xếp theo lớp — O(n log n) thay vì O(n·m).

ĐỊNH NGHĨA (chép từ mã gốc)
---------------------------
NCM của điểm x với nhãn y (nhãn thật khi hiệu chuẩn, nhãn dự đoán khi test):

    ncm = −decision(x)  nếu y = 1 (malware)
    ncm = +decision(x)  nếu y = 0 (goodware)

tức điểm càng *thuận hợp* thì NCM càng nhỏ.

p-value độ tin cậy (credibility) của điểm test (ncm_t, y_t):

    p = |{i : y_cal[i] = y_t và ncm_cal[i] ≥ ncm_t}| / |{i : y_cal[i] = y_t}|

Lưu ý `≥` chứ không phải `>` — bản gốc dùng `>=`, nên một điểm test trùng NCM
với điểm hiệu chuẩn vẫn được tính. Khác biệt nhỏ nhưng làm lệch kết quả nếu
hiện thực sai.

NGƯỠNG: ta dùng PHÂN VỊ, không dùng tìm kiếm ngẫu nhiên
--------------------------------------------------------
P2 không nêu con số ngưỡng. Mã phát hành tìm ngưỡng bằng tìm kiếm ngẫu nhiên
(`find_random_search_thresholds_with_constraints`), và hàm đó gieo
`np.random.seed` từ **`os.urandom`** (transcendent.py:1127–1130) — không tái
lập được theo thiết kế. Nên ta dùng ngưỡng phân vị trên p-value của tập hiệu
chuẩn: tất định, một tham số duy nhất (tỉ lệ từ chối mục tiêu), và quét được.
"""
from __future__ import annotations

import numpy as np

__all__ = ["svm_ncm", "cred_p_values", "quantile_thresholds", "keep_mask"]


def svm_ncm(decision: np.ndarray, labels: np.ndarray) -> np.ndarray:
    """NCM từ khoảng cách tới siêu phẳng. Đảo dấu cho lớp malware."""
    decision = np.asarray(decision, dtype=float)
    labels = np.asarray(labels)
    if not np.isin(labels, (0, 1)).all():
        raise ValueError("chỉ hỗ trợ phân lớp nhị phân 0/1")
    return np.where(labels == 1, -decision, decision)


def cred_p_values(cal_ncms: np.ndarray, cal_y: np.ndarray,
                  test_ncms: np.ndarray, test_labels: np.ndarray
                  ) -> np.ndarray:
    """p-value độ tin cậy, tính theo lớp, vector hoá bằng searchsorted."""
    cal_ncms = np.asarray(cal_ncms, dtype=float)
    cal_y = np.asarray(cal_y)
    test_ncms = np.asarray(test_ncms, dtype=float)
    test_labels = np.asarray(test_labels)

    if set(np.unique(cal_y).tolist()) != {0, 1}:
        raise ValueError("tập hiệu chuẩn phải có đủ cả hai lớp")

    out = np.empty(len(test_ncms), dtype=float)
    for cls in (0, 1):
        pool = np.sort(cal_ncms[cal_y == cls])        # tăng dần
        sel = test_labels == cls
        if not sel.any():
            continue
        # số phần tử >= ncm_t  ==  len(pool) − vị trí chèn trái
        ge = len(pool) - np.searchsorted(pool, test_ncms[sel], side="left")
        out[sel] = ge / len(pool)
    return out


def quantile_thresholds(cal_p: np.ndarray, cal_labels: np.ndarray,
                        reject_rate: float) -> dict[str, float]:
    """Ngưỡng p-value theo từng lớp sao cho đúng `reject_rate` tập hiệu chuẩn bị loại.

    Trả về dict khoá 'mw'/'gw' như `transcendent.apply_threshold` mong đợi.
    """
    if not 0.0 <= reject_rate < 1.0:
        raise ValueError("reject_rate phải nằm trong [0, 1)")
    cal_p = np.asarray(cal_p, dtype=float)
    cal_labels = np.asarray(cal_labels)
    out = {}
    for cls, key in ((1, "mw"), (0, "gw")):
        pool = cal_p[cal_labels == cls]
        out[key] = float(np.quantile(pool, reject_rate)) if len(pool) else 0.0
    return out


def keep_mask(test_p: np.ndarray, test_labels: np.ndarray,
              thresholds: dict[str, float]) -> np.ndarray:
    """True = giữ lại. Điểm có p-value DƯỚI ngưỡng của lớp nó bị cách ly.

    Cùng quy ước với `transcendent.apply_threshold`: ngưỡng chọn theo **nhãn
    dự đoán**, không phải nhãn thật — lúc test ta chưa biết nhãn thật.
    """
    test_p = np.asarray(test_p, dtype=float)
    test_labels = np.asarray(test_labels)
    thr = np.where(test_labels == 1, thresholds["mw"], thresholds["gw"])
    return test_p >= thr
