"""Lớp tương thích — các tên hằng số cũ, nay dẫn xuất từ `tesseract_repro.settings`.

Nguồn sự thật đã chuyển sang `tesseract_repro.settings.Settings`, một dataclass đông cứng
truyền xuống được. Module này còn tồn tại để mã cũ `config.SEED`,
`config.RESULTS_DIR` … không gãy, và vì đường dẫn thì thật sự là hằng số của
máy đang chạy nên đọc qua đây vẫn hợp lý.

**Đừng thêm gì mới vào đây.** Tham số chạy → `tesseract_repro.settings`; lưới quét của một
hình → `tesseract_repro.grids`; số liệu bài báo công bố → `tesseract_repro.reference`.

Khác biệt với bản cũ: file này **không còn `mkdir()` lúc import**. Gọi
`settings.defaults().ensure_dirs()` ở điểm vào, hoặc để `tesseract_repro.io` tự tạo thư
mục cha khi ghi.
"""
from __future__ import annotations

from tesseract_repro.paper import grids as _grids
from tesseract_repro.settings import defaults as _defaults

_ST = _defaults()

# --- Đường dẫn -------------------------------------------------------------
ROOT        = _ST.root
DATA_DIR    = _ST.data_dir
ANDROID_DIR = _ST.android_dir
EMBER_DIR   = _ST.ember_dir
CACHE_DIR   = _ST.cache_dir
RESULTS_DIR = _ST.results_dir

SEED = _ST.seed

# --- Giao thức thời gian của P2 (§2.3, §4.1) -------------------------------
TRAIN_MONTHS = _ST.train_months
TEST_MONTHS  = _ST.test_months
GRANULARITY  = _ST.granularity

TOP_K_FEATURES = _ST.top_k_features     # §2.4 — chọn theo |w| lớn nhất của SVM
MALWARE_RATE   = _ST.malware_rate       # σ̂ ≈ 10%, ràng buộc C3 (§4.1)

# --- Siêu tham số, lấy nguyên từ Phụ lục A.1 của P2 ------------------------
DREBIN_PARAMS     = dict(_ST.drebin_params)
DEEPDREBIN_PARAMS = dict(_ST.deepdrebin_params)

# --- Lưới quét: đã chuyển sang tesseract_repro.grids, giữ bí danh cho mã cũ ------------
MW_RATES          = _grids.MW_RATES
AL_RATES          = _grids.AL_RATES
TABLE1_SETTINGS   = _grids.TABLE1_SETTINGS
TABLE1_ROW_LABELS = _grids.TABLE1_ROW_LABELS
