"""Tập EMBER (Windows PE) — nghiên cứu trường hợp §5.1 của P2.

Bọc thư viện `ember` của Elastic, bổ sung ba thứ mà bản gốc không có nhưng P2 cần:

1. **Dấu thời gian.** `read_vectorized_features` chỉ trả X, y — không có ngày.
   Đánh giá nhận biết thời gian thì bắt buộc phải có, nên ta ghép thêm cột
   `appeared` từ `metadata.csv`.
2. **Gộp hai bản phát hành.** P2 dùng chung EMBER 2017 v2 + 2018.
3. **Lọc theo nhãn.** EMBER có nhãn −1 (chưa gán nhãn, 500K mẫu); đánh giá có
   giám sát phải bỏ đi.

CẢNH BÁO TÁI LẬP
----------------
P2 §5.1 nói dùng "255,499 benign và 148,231 malicious" sau khi giới hạn vào
2017–2018, nhưng **không nêu công thức lọc**. Kiểm đếm thực tế trên dữ liệu công
khai cho thấy khoảng đó có **725,652 benign / 800,000 malicious** — tức P2 chỉ
dùng ~26%, và tỉ lệ của họ (63/37) khác hẳn tỉ lệ cân bằng 50/50 của EMBER.
Không có cách nào suy ra tập con đó từ dữ liệu công khai. Vì vậy Hình 8a/9a chỉ
tái lập được **xu hướng**, không khớp được **con số**. Xem NOTES.md.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from tesseract_repro.core import config

log = logging.getLogger(__name__)

RELEASES = {"2017v2": config.EMBER_DIR / "2017v2",
            "2018":   config.EMBER_DIR / "2018"}

FEATURE_VERSION = 2
FEATURE_DIM = 2381


@dataclass(frozen=True)
class EmberData:
    X: np.ndarray        # (n, 2381) float32
    y: np.ndarray        # (n,) int8
    t: np.ndarray        # (n,) datetime64[M] — cột `appeared`
    release: str

    def __len__(self) -> int:
        return self.X.shape[0]

    @property
    def name(self) -> str:
        """Thoả `datasets.base.TimeAwareDataset`; dẫn xuất từ `release`."""
        return f"ember-{self.release}"

    def summary(self) -> str:
        return (f"EMBER {self.release}: {len(self):,} mẫu × {self.X.shape[1]} "
                f"đặc trưng | malware={int((self.y == 1).sum()):,} "
                f"| {self.t.min()} → {self.t.max()}")


def ensure_vectorized(release: str) -> Path:
    """Chạy bước vector hoá của EMBER nếu chưa có (tốn thời gian, làm một lần).

    Sinh ra `X_train.dat` / `y_train.dat` / `X_test.dat` / `y_test.dat` và
    `metadata.csv` ngay trong thư mục của bản phát hành.
    """
    import ember

    d = RELEASES[release]
    if not (d / "X_train.dat").exists():
        log.info("vector hoá EMBER %s (một lần, khá lâu) …", release)
        ember.create_vectorized_features(str(d), feature_version=FEATURE_VERSION)
    if not (d / "metadata.csv").exists():
        log.info("sinh metadata EMBER %s …", release)
        ember.create_metadata(str(d))
    return d


def load(release: str, *, labelled_only: bool = True) -> EmberData:
    """Nạp một bản phát hành EMBER kèm dấu thời gian."""
    import ember

    d = ensure_vectorized(release)
    X_train, y_train, X_test, y_test = ember.read_vectorized_features(
        str(d), feature_version=FEATURE_VERSION)

    meta = ember.read_metadata(str(d))
    X = np.concatenate([X_train, X_test])
    y = np.concatenate([y_train, y_test]).astype(np.int8)
    # metadata.csv giữ đúng thứ tự train-rồi-test như các file .dat
    t = pd.to_datetime(meta["appeared"]).to_numpy().astype("datetime64[M]")

    if not (len(X) == len(y) == len(t)):
        raise ValueError(f"lệch số dòng: X={len(X)} y={len(y)} t={len(t)}")

    if labelled_only:
        keep = y != -1
        X, y, t = X[keep], y[keep], t[keep]

    return EmberData(X=X, y=y, t=t, release=release)


def load_combined(*, years: tuple[int, ...] = (2017, 2018)) -> EmberData:
    """Gộp hai bản phát hành rồi lọc theo năm, như P2 §5.1 mô tả.

    Xem CẢNH BÁO TÁI LẬP ở đầu module: hàm này cho tập **lớn hơn** tập P2 dùng,
    vì công thức hạ mẫu của họ không được công bố.
    """
    parts = [load(r) for r in RELEASES]
    X = np.concatenate([p.X for p in parts])
    y = np.concatenate([p.y for p in parts])
    t = np.concatenate([p.t for p in parts])

    keep = np.isin(t.astype("datetime64[Y]").astype(int) + 1970, years)
    return EmberData(X=X[keep], y=y[keep], t=t[keep],
                     release="+".join(RELEASES))
