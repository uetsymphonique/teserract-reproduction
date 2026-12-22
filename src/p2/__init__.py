"""Tái lập thực nghiệm của TESSERACT (Extended Version) — arXiv:2402.01359v2.

Bố cục
------
    p2.config       đường dẫn, siêu tham số, số liệu tham chiếu từ bài báo
    p2.datasets     nạp dữ liệu có cache (android-259k, ember)
    p2.models       Drebin SVM, DeepDrebin
    p2.features     chọn đặc trưng top-10k (§2.4)
    p2.experiment   bộ chạy nhận biết thời gian + lưu kết quả
    p2.reporting    đối chiếu tự động với bài báo

Thư viện gốc của nhóm tác giả nằm ở `src/tesseract`, `src/transcend`, `src/ember`
— chép nguyên trạng, xem `src/VENDOR.md`. Gói `p2` này **không sửa** hành vi của
chúng; nó chỉ cung cấp cấu hình, cache và tầng đối chiếu ở trên.
"""
from __future__ import annotations

import logging

__version__ = "0.1.0"


def setup_logging(level: int = logging.INFO) -> None:
    """Bật log gọn cho script thực nghiệm."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-7s %(name)-18s %(message)s",
        datefmt="%H:%M:%S",
    )
    logging.getLogger("tensorflow").setLevel(logging.ERROR)
