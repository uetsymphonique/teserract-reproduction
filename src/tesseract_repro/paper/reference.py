"""Chân lý của bài báo — mọi con số P2 **công bố**, tách khỏi `config`.

Đây là **dữ liệu**, không phải cấu hình. `config` trả lời "chạy thí nghiệm thế
nào"; file này trả lời "bài báo nói kết quả phải ra bao nhiêu". Trộn chung thì
mỗi bảng mới của mỗi bài mới lại đổ vào cùng một file với `SEED` và `DATA_DIR`.

Ranh giới ấy không phải chuyện thẩm mỹ. Hai bảng ở đây — `PAPER_TABLE1` và
`PAPER_TABLE4` — phải **render trang PDF thành ảnh** mới đọc được, vì
`pdftotext` làm mất màu ô và mất bố cục cột. Chúng là kết quả của một bước
trích xuất thủ công, có thể sai, và cần được soát lại độc lập với mã chạy.
`PAPER_TABLE4` bị bỏ sót hoàn toàn trong kiểm kê đầu tiên đúng vì nó không có
chỗ ở riêng để ai đó nhìn vào mà thấy thiếu.

Khi thêm P3, tạo `reference_p3.py` cạnh file này — không nối thêm vào đây.
"""
from __future__ import annotations

# --- Số liệu bài báo công bố, dùng để đối chiếu tự động --------------------
# Bảng 2: AUT(F1) theo cửa sổ quan sát τ. Mỗi list ứng với các mốc tháng kết thúc.
PAPER_TABLE2: dict[int, dict[str, list[float]]] = {
    3:  {"drebin":     [0.75, 0.74, 0.74, 0.62, 0.50, 0.53, 0.57, 0.41,
                        0.31, 0.33, 0.46, 0.44, 0.40, 0.43, 0.55, 0.14],
         "deepdrebin": [0.72, 0.70, 0.69, 0.67, 0.59, 0.56, 0.60, 0.41,
                        0.23, 0.26, 0.44, 0.44, 0.37, 0.41, 0.52, 0.13]},
    6:  {"drebin":     [0.75, 0.69, 0.51, 0.50, 0.32, 0.46, 0.40, 0.35],
         "deepdrebin": [0.71, 0.69, 0.57, 0.52, 0.24, 0.44, 0.38, 0.33]},
    12: {"drebin":     [0.72, 0.51, 0.39, 0.39],
         "deepdrebin": [0.69, 0.55, 0.35, 0.37]},
    24: {"drebin":     [0.61, 0.39],
         "deepdrebin": [0.62, 0.36]},
    48: {"drebin":     [0.50],
         "deepdrebin": [0.49]},
}

PAPER_AUT_F1_48M   = {"drebin": 0.50, "deepdrebin": 0.49}
PAPER_CV_F1_10FOLD = {"drebin": 0.85, "deepdrebin": 0.84}   # §4.4, k-fold thiên lệch

# Thành phần tập dữ liệu P2 công bố (§2.3) — dùng để assert khi nạp.
EXPECTED_N_SAMPLES = 259_230
EXPECTED_N_MALWARE = 26_387
EXPECTED_N_GOODWARE = 232_843



# F1 của lớp malware mà P2 công bố. Khoá: (setting, model, %mw test, %mw train)
PAPER_TABLE1: dict[tuple[str, str, int, int], float] = {}
for _setting, _vals in {
    "10fold":                  [0.85, 0.55, 0.84, 0.51, 0.91, 0.98, 0.88, 0.98],
    "temporally_inconsistent": [0.64, 0.48, 0.62, 0.38, 0.71, 0.49, 0.66, 0.92],
    "inconsistent_gw_mw":      [0.30, 0.42, 0.37, 0.42, 0.31, 0.77, 0.39, 0.78],
    "temporally_consistent":   [0.47, 0.39, 0.36, 0.39, 0.53, 0.80, 0.39, 0.84],
}.items():
    for _i, (_ts, _model, _tr) in enumerate([
            (10, "drebin", 10), (10, "drebin", 90),
            (10, "deepdrebin", 10), (10, "deepdrebin", 90),
            (90, "drebin", 10), (90, "drebin", 90),
            (90, "deepdrebin", 10), (90, "deepdrebin", 90)]):
        PAPER_TABLE1[(_setting, _model, _ts, _tr)] = _vals[_i]
del _setting, _vals, _i, _ts, _model, _tr



# --- Bảng 3: AUT sau khi áp dụng Thuật toán 1 (§4.4) ----------------------
# Khoá: (model, nhãn φ) -> số liệu P2 công bố.
# fp/fn là tổng tuyệt đối; aut_* là AUT của lớp malware.
PAPER_TABLE3: dict[tuple[str, str], dict[str, float]] = {
    ("drebin", "sigma"):     {"phi": 0.10, "fp48": 3_201,  "fn48": 13_251,
                              "f1_48": 0.50, "pr_48": 0.75, "rec_48": 0.39,
                              "fp24": 596,    "fn24": 3_716,
                              "f1_24": 0.61, "pr_24": 0.85, "rec_24": 0.49},
    ("drebin", "phi_f1"):    {"phi": 0.55, "fp48": 12_053, "fn48": 10_409,
                              "f1_48": 0.51, "pr_48": 0.49, "rec_48": 0.54,
                              "fp24": 2_970,  "fn24": 2_113,
                              "f1_24": 0.64, "pr_24": 0.61, "rec_24": 0.69},
    ("drebin", "phi_pr"):    {"phi": 0.05, "fp48": 2_616,  "fn48": 15_637,
                              "f1_48": 0.39, "pr_48": 0.72, "rec_48": 0.28,
                              "fp24": 421,    "fn24": 4_025,
                              "f1_24": 0.58, "pr_24": 0.87, "rec_24": 0.45},
    ("drebin", "phi_rec"):   {"phi": 0.95, "fp48": 48_891, "fn48": 5_878,
                              "f1_48": 0.37, "pr_48": 0.25, "rec_48": 0.75,
                              "fp24": 13_978, "fn24": 466,
                              "f1_24": 0.46, "pr_24": 0.31, "rec_24": 0.91},
    ("deepdrebin", "sigma"):  {"phi": 0.10, "fp48": 4_711,  "fn48": 13_180,
                               "f1_48": 0.49, "pr_48": 0.65, "rec_48": 0.40,
                               "fp24": 989,    "fn24": 3_292,
                               "f1_24": 0.64, "pr_24": 0.80, "rec_24": 0.54},
    ("deepdrebin", "phi_f1"): {"phi": 0.20, "fp48": 6_381,  "fn48": 11_509,
                               "f1_48": 0.53, "pr_48": 0.62, "rec_48": 0.48,
                               "fp24": 1_494,  "fn24": 2_605,
                               "f1_24": 0.68, "pr_24": 0.74, "rec_24": 0.63},
    ("deepdrebin", "phi_pr"): {"phi": 0.05, "fp48": 2_069,  "fn48": 16_961,
                               "f1_48": 0.32, "pr_48": 0.69, "rec_48": 0.22,
                               "fp24": 302,    "fn24": 4_792,
                               "f1_24": 0.47, "pr_24": 0.89, "rec_24": 0.33},
    ("deepdrebin", "phi_rec"):{"phi": 0.95, "fp48": 86_487, "fn48": 1_844,
                               "f1_48": 0.30, "pr_48": 0.18, "rec_48": 0.91,
                               "fp24": 28_364, "fn24": 165,
                               "f1_24": 0.32, "pr_24": 0.19, "rec_24": 0.95},
}

# φ* mà P2 báo cáo, theo kịch bản Hình 7 (chú thích các panel a–f).
PAPER_PHI_STAR: dict[str, dict[int, float]] = {
    "drebin":     {2014: 0.55, 2015: 0.35, 2016: 0.35},
    "deepdrebin": {2014: 0.20, 2015: 0.35, 2016: 0.35},
}




# Hình 10: huấn luyện lại tăng dần — P2 gọi đây là "cận trên lý tưởng".
PAPER_AUT_INCREMENTAL = {"drebin": 0.79, "deepdrebin": 0.82}

# ---------------------------------------------------------------------------
# Bảng 4 — "Performance-cost comparison of delay methods" (P2 tr.21)
#
# Bảng này BỊ BỎ SÓT trong kiểm kê đầu tiên (đếm 3 bảng thay vì 4). Nó quan
# trọng vì nó công bố đúng những con số mà trước đó tôi ghi là "bài không
# công bố" cho Hình 11: AUT của từng tỉ lệ học chủ động, cho cả hai mô hình,
# ở cả hai cửa sổ quan sát, cộng chi phí gán nhãn Lc và chi phí cách ly Qc.
#
# Khoá: tên phương pháp. Giá trị: dict các ô đã công bố.
#   lc / qc            — chi phí, đếm theo số mẫu, trên 48 tháng
#   (model, tau, phi)  — AUT(F1, tau tháng) với phi ∈ {"sigma", "phistar"}
# "—" trong bài (ô không áp dụng) được bỏ trống, không đưa vào dict.
PAPER_TABLE4: dict[str, dict] = {
    "No update": {
        "lc": {"drebin": 0, "deepdrebin": 0},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.496, ("deepdrebin", 48, "sigma"): 0.489,
                ("drebin", 48, "phistar"): 0.505, ("deepdrebin", 48, "phistar"): 0.534,
                ("drebin", 24, "sigma"): 0.609, ("deepdrebin", 24, "sigma"): 0.636,
                ("drebin", 24, "phistar"): 0.645, ("deepdrebin", 24, "phistar"): 0.667},
    },
    "AL: 1%": {
        "lc": {"drebin": 1_993, "deepdrebin": 1_993},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.632, ("deepdrebin", 48, "sigma"): 0.651,
                ("drebin", 48, "phistar"): 0.655, ("deepdrebin", 48, "phistar"): 0.657,
                ("drebin", 24, "sigma"): 0.723, ("deepdrebin", 24, "sigma"): 0.660,
                ("drebin", 24, "phistar"): 0.740, ("deepdrebin", 24, "phistar"): 0.686},
    },
    "AL: 5%": {
        "lc": {"drebin": 10_052, "deepdrebin": 10_052},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.698, ("deepdrebin", 48, "sigma"): 0.713,
                ("drebin", 48, "phistar"): 0.722, ("deepdrebin", 48, "phistar"): 0.735,
                ("drebin", 24, "sigma"): 0.778, ("deepdrebin", 24, "sigma"): 0.709,
                ("drebin", 24, "phistar"): 0.800, ("deepdrebin", 24, "phistar"): 0.735},
    },
    "AL: 10%": {
        "lc": {"drebin": 20_127, "deepdrebin": 20_127},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.705, ("deepdrebin", 48, "sigma"): 0.753,
                ("drebin", 48, "phistar"): 0.738, ("deepdrebin", 48, "phistar"): 0.764,
                ("drebin", 24, "sigma"): 0.808, ("deepdrebin", 24, "sigma"): 0.757,
                ("drebin", 24, "phistar"): 0.815, ("deepdrebin", 24, "phistar"): 0.761},
    },
    "AL: 25%": {
        "lc": {"drebin": 50_355, "deepdrebin": 50_355},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.763, ("deepdrebin", 48, "sigma"): 0.793,
                ("drebin", 48, "phistar"): 0.789, ("deepdrebin", 48, "phistar"): 0.801,
                ("drebin", 24, "sigma"): 0.809, ("deepdrebin", 24, "sigma"): 0.775,
                ("drebin", 24, "phistar"): 0.814, ("deepdrebin", 24, "phistar"): 0.791},
    },
    "Inc. retrain": {
        "lc": {"drebin": 201_490, "deepdrebin": 201_490},
        "qc": {"drebin": 0, "deepdrebin": 0},
        "aut": {("drebin", 48, "sigma"): 0.794, ("deepdrebin", 48, "sigma"): 0.819,
                ("drebin", 48, "phistar"): 0.802, ("deepdrebin", 48, "phistar"): 0.838,
                ("drebin", 24, "sigma"): 0.808, ("deepdrebin", 24, "sigma"): 0.812,
                ("drebin", 24, "phistar"): 0.810, ("deepdrebin", 24, "phistar"): 0.834},
    },
    "Rejection (sigma)": {
        "lc": {"drebin": 0, "deepdrebin": 0},
        "qc": {"drebin": 29_391, "deepdrebin": 35_127},
        "aut": {("drebin", 48, "sigma"): 0.537, ("deepdrebin", 48, "sigma"): 0.613,
                ("drebin", 24, "sigma"): 0.658, ("deepdrebin", 24, "sigma"): 0.779},
    },
    "Rejection (phistar)": {
        "lc": {"drebin": 0, "deepdrebin": 0},
        "qc": {"drebin": 10_891, "deepdrebin": 19_695},
        "aut": {("drebin", 48, "phistar"): 0.558, ("deepdrebin", 48, "phistar"): 0.635,
                ("drebin", 24, "phistar"): 0.717, ("deepdrebin", 24, "phistar"): 0.804},
    },
}

# Tổng số mẫu test trên 48 kỳ — bằng 259.230 − 57.740. Bài dùng chính con số
# này làm Lc của "Inc. retrain", nên nó là mốc để kiểm Phát hiện 11.
N_TEST_TOTAL_48M = 201_490
