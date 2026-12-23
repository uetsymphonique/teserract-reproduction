"""Tham số dòng lệnh dùng chung cho các script thực nghiệm.

Chỉ gom những cờ thực sự LẶP LẠI: trong 36 lần `add_argument` của
`experiments/`, đúng 18 lần là bốn cờ dưới đây. Phần còn lại là tham số riêng
của từng thực nghiệm (`--mu`, `--phi-max`, `--reject-rate`, `--folds`…) —
chúng KHÔNG phải boilerplate và không được kéo vào đây.
"""
from __future__ import annotations

import argparse

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

MODELS = ["drebin", "deepdrebin"]


def standard_parser(doc: str | None = None, *, model: bool | list[str] = False,
                    seed: bool = False, top_k: bool = False,
                    force: bool = False,
                    seed_default: int | None | Unset = UNSET,
                    top_k_default: int | None | Unset = UNSET,
                    settings: Settings | None = None
                    ) -> argparse.ArgumentParser:
    """Dựng parser với các cờ chuẩn được bật theo yêu cầu.

    `model=True` cho cả hai mô hình; truyền danh sách để hạn chế
    (ví dụ `model=["drebin"]` khi thực nghiệm chỉ chạy được Drebin).

    Mặc định của `--seed` và `--top-k` đọc từ `Settings` **lúc gọi hàm này**,
    nên một script có thể dựng parser dưới một cấu hình khác mà không phải
    sửa biến toàn cục.

    `seed_default` / `top_k_default` theo đúng quy ước UNSET của dự án: để
    nguyên UNSET là "lấy từ Settings", truyền `None` là "mặc định thật sự
    bằng None". `fig06_decay_and_tau` cần `None`, vì ở đó `--seed`/`--top-k`
    quyết định TÊN FILE kết quả (`exp01-drebin-top10000` so với
    `…-seed0`), nên một mặc định 0/10000 sẽ đổi tên của chính đường cơ sở
    mà bốn script khác nạp lại.
    """
    st = resolve(settings)
    ap = argparse.ArgumentParser(
        description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    if model:
        choices = MODELS if model is True else list(model)
        ap.add_argument("--model", default=choices[0], choices=choices)
    if seed:
        ap.add_argument("--seed", type=int,
                        default=st.seed if seed_default is UNSET else seed_default)
    if top_k:
        ap.add_argument("--top-k", type=int,
                        default=(st.top_k_features if top_k_default is UNSET
                                 else top_k_default),
                        help="giảm còn k đặc trưng theo |w| (P2 dùng 10000)")
    if force:
        ap.add_argument("--force", action="store_true",
                        help="chạy lại kể cả khi đã có kết quả trên đĩa")
    return ap
