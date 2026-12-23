"""Lưới quét của từng hình/bảng trong P2 — *cái gì được quét*, không phải *chạy thế nào*.

Tách khỏi `tesseract_repro.settings` vì hai thứ này đổi vì lý do khác nhau. `Settings` đổi
khi ta muốn chạy khác đi (seed khác, ít đặc trưng hơn, đường dẫn khác). Những
hằng số dưới đây đổi **chỉ khi bài báo đổi** — chúng là mô tả bố cục thực
nghiệm mà P2 đã công bố, đọc ra từ chú thích hình và từ các ô của bảng.

Trước đây chúng nằm trong `config.py`, ngay dưới dòng chú thích tự nhận rằng
file đó "chỉ giữ thứ điều khiển CÁCH CHẠY". Chúng vi phạm chính ranh giới ấy.
"""
from __future__ import annotations

__all__ = ["MW_RATES", "AL_RATES", "TABLE1_SETTINGS", "TABLE1_ROW_LABELS"]

# --- Thiên lệch không gian: các tỉ lệ malware được quét (Hình 3, Hình 5) ---
MW_RATES = (0.10, 0.25, 0.50, 0.75, 0.90)

# --- Hình 11 (§6.1): tỉ lệ gán nhãn lại hằng tháng trong học chủ động ------
# Đọc từ chú giải của hình. 0% trùng Hình 6; 100% trùng Hình 10.
AL_RATES = ("0%", "1%", "5%", "10%", "25%")

# --- Bảng 1: bố trí khung thời gian của từng dòng -------------------------
# Đọc từ các ô đen/xám trong bảng (pdftotext làm mất màu nên phải render ảnh).
# Năm ứng với 5 ô: 2014 … 2018.
TABLE1_SETTINGS: dict[str, dict | None] = {
    "10fold": None,                       # 10-fold CV trên toàn tập
    "temporally_inconsistent": {
        "train_gw": [2016], "train_mw": [2016],
        "test_gw": [2014, 2015, 2017, 2018],
        "test_mw": [2014, 2015, 2017, 2018]},
    "inconsistent_gw_mw": {
        "train_gw": [2015], "train_mw": [2014],
        "test_gw": [2018],  "test_mw": [2016]},
    "temporally_consistent": {
        "train_gw": [2014], "train_mw": [2014],
        "test_gw": [2015, 2016, 2017, 2018],
        "test_mw": [2015, 2016, 2017, 2018]},
}

TABLE1_ROW_LABELS = {
    "10fold": "10-fold CV",
    "temporally_inconsistent": "Temporally inconsistent",
    "inconsistent_gw_mw": "Temporally inconsistent gw/mw windows",
    "temporally_consistent": "Temporally consistent (realistic)",
}
