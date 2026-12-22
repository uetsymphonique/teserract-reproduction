"""Cấu hình tập trung: đường dẫn, siêu tham số, và số liệu tham chiếu từ bài báo.

Mọi hằng số dùng chung nằm ở đây — không hard-code đường dẫn trong script thực nghiệm.
"""
from __future__ import annotations

from pathlib import Path

# --- Đường dẫn -------------------------------------------------------------
ROOT        = Path(__file__).resolve().parents[2]      # .../codespace
DATA_DIR    = ROOT / "data"
ANDROID_DIR = DATA_DIR / "android-259k"
EMBER_DIR   = DATA_DIR / "ember"
CACHE_DIR   = ROOT / "cache"
RESULTS_DIR = ROOT / "results"

for _d in (CACHE_DIR, RESULTS_DIR):
    _d.mkdir(parents=True, exist_ok=True)

SEED = 0

# --- Giao thức thời gian của P2 (§2.3, §4.1) -------------------------------
# "training data from 2014 and testing from 2015 to 2018"  (P2, chú thích Hình 1)
TRAIN_MONTHS = 12
TEST_MONTHS  = 1
GRANULARITY  = "month"

TOP_K_FEATURES = 10_000     # §2.4 — chọn theo |w| lớn nhất của SVM
MALWARE_RATE   = 0.10       # σ̂ ≈ 10%, ràng buộc C3 (§4.1)

# --- Siêu tham số, lấy nguyên từ Phụ lục A.1 của P2 ------------------------
DREBIN_PARAMS = {"C": 1.0, "dual": "auto", "max_iter": 5000}

DEEPDREBIN_PARAMS = {
    "hidden_units": (200, 200),
    "dropout": 0.5,
    "epochs": 10,
    "batch_size": 64,
    "learning_rate": 0.05,
    "optimizer": "sgd",
}


# --- Thiên lệch không gian: các tỉ lệ malware được quét (Hình 3, 5) -------
MW_RATES = (0.10, 0.25, 0.50, 0.75, 0.90)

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




# --- §6.1 Chiến lược trì hoãn suy giảm (Hình 10, 11) ----------------------


# Hình 11: tỉ lệ gán nhãn lại hằng tháng trong học chủ động (đọc từ chú giải
# của hình). 0% trùng Hình 6; 100% trùng Hình 10.
AL_RATES = ("0%", "1%", "5%", "10%", "25%")


# ---------------------------------------------------------------------------
# Ranh giới của file này
#
# `config` chỉ giữ thứ điều khiển CÁCH CHẠY: đường dẫn, seed, cửa sổ thời
# gian, siêu tham số mô hình, lưới thực nghiệm. Hai nhóm từng nằm chung đã
# dọn ra:
#
#   p2.theme      — token trình bày (màu, mực, lưới, nền)
#   p2.reference  — mọi con số bài báo công bố (PAPER_*, EXPECTED_*)
#
# Đừng thêm hằng số của bài báo vào đây.
# ---------------------------------------------------------------------------
