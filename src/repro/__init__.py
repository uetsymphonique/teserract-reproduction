"""Tái lập thực nghiệm của TESSERACT (Extended Version) — arXiv:2402.01359v2.

Bố cục — bốn tầng, chỉ phụ thuộc xuống dưới
-------------------------------------------
    repro.settings     tầng 0  Settings: cấu hình TRUYỀN ĐƯỢC, phân giải lúc gọi
    repro.paper        tầng 0  reference (số bài báo công bố), grids (lưới quét)
    repro.core         tầng 1  config, io, cli, theme, plotting
    repro.ml           tầng 2  models, features, sampling, experiment, tuning,
                            conformal, datasets/
    repro.report       tầng 3  reporting, ledger/

`tests/test_layering.py` đọc AST từng file và đổ nếu có phụ thuộc đi ngược
lên tầng trên. Thư mục chỉ là gợi ý; test mới là ràng buộc.

Thư viện gốc của nhóm tác giả nằm ở `src/vendor/` (tesseract, transcend, ember)
— chép nguyên trạng, xem `src/vendor/VENDOR.md`. Gói `repro` này **không sửa** hành vi của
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
