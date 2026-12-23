"""Cấu hình dưới dạng **đối tượng truyền được**, thay cho biến toàn cục.

LÝ DO TỒN TẠI
-------------
Trước file này, `tesseract_repro.config` là một module hằng số mà 11/19 module khác import,
và ở **12 chỗ** giá trị của nó bị đóng băng vào tham số mặc định ngay tại
`def` / `dataclass`:

    def fit_selector(X, y, k: int = config.TOP_K_FEATURES)     # features.py
    def to_mw_rate(..., seed: int = config.SEED)                # sampling.py
    train_months: int = config.TRAIN_MONTHS                     # experiment.py

Python định trị tham số mặc định **một lần, lúc định nghĩa hàm**. Nên:

1.  Gán `config.TOP_K_FEATURES = 5000` sau khi import không có tác dụng gì —
    hàm vẫn dùng 10000. Cấu hình trông như sửa được nhưng không sửa được.
2.  Không chạy được hai cấu hình trong một tiến trình.
3.  Test muốn đổi một tham số thì phải vá module toàn cục, và phép vá ấy rò
    sang test khác theo thứ tự chạy.
4.  Hệ quả cụ thể đã xảy ra: `--top-k` mang **hai nghĩa** trong dự án này.
    `experiment.run` mặc định `None` (toàn bộ đặc trưng), còn
    `experiment.run_static` và `cli.standard_parser` mặc định 10000. Hai bộ
    chạy song song, mỗi bộ tự chọn mặc định riêng, rồi trôi lệch nhau.

`Settings` là dataclass **đông cứng** (frozen): định trị lúc *gọi*, không phải
lúc *định nghĩa*; truyền xuống được; thay đổi cục bộ bằng `.evolve()` mà không
đụng tới ai khác.

CÁCH DÙNG
---------
    from tesseract_repro.settings import Settings, defaults

    st = defaults()                      # cấu hình chuẩn của P2
    st2 = st.evolve(top_k_features=None, seed=7)   # một nhánh riêng, st không đổi

Hàm thư viện nhận `settings: Settings | None = None` và tự phân giải bằng
`resolve(settings)`. Mặc định vẫn hoạt động như cũ, nhưng giờ nó được đọc
**tại thời điểm gọi**, nên vá được và truyền được.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping

__all__ = ["Settings", "defaults", "resolve", "set_defaults", "UNSET", "Unset"]


class Unset:
    """Giá trị \"chưa nói gì\" — khác hẳn với `None`.

    Cần thiết vì trong dự án này `None` đã mang một nghĩa thật: với
    `top_k_features`, `None` = **dùng toàn bộ đặc trưng** (nhánh "all features"
    của Hình 2). Nếu `None` vừa là "không chọn đặc trưng" vừa là "tôi không
    truyền gì cả" thì không thể phân biệt hai ý định, và đó chính là cách
    `--top-k` mọc ra hai nghĩa.

    Nên: `UNSET` -> lấy từ `Settings` (mặc định 10.000, đúng §2.4);
    `None` -> không chọn đặc trưng, do người gọi cố ý.
    """

    _inst = None

    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst

    def __repr__(self) -> str:
        return "UNSET"

    def __bool__(self) -> bool:
        raise TypeError(
            "UNSET không có giá trị chân lý — hãy so sánh `x is UNSET`. "
            "Viết `if top_k:` lên một giá trị chưa phân giải là lỗi.")


UNSET = Unset()

_ROOT = Path(__file__).resolve().parents[2]          # .../codespace


def _frozen(d: Mapping[str, Any]) -> Mapping[str, Any]:
    """Khoá một dict lại để `Settings` thật sự bất biến.

    Không có bước này thì `st.drebin_params["C"] = 99` vẫn sửa được, và hai
    `Settings` chia sẻ cùng một dict sẽ ảnh hưởng lẫn nhau — đúng cái bệnh
    toàn cục mà file này sinh ra để chữa.
    """
    return MappingProxyType(dict(d))


@dataclass(frozen=True)
class Settings:
    """Mọi thứ điều khiển CÁCH CHẠY một thực nghiệm.

    Không chứa số liệu bài báo công bố (xem `tesseract_repro.reference`) và không chứa
    lưới quét của từng hình (xem `tesseract_repro.grids`).
    """

    # --- đường dẫn --------------------------------------------------------
    root: Path = _ROOT
    data_dir: Path = _ROOT / "data"
    cache_dir: Path = _ROOT / "cache"
    results_dir: Path = _ROOT / "results"

    # --- giao thức thời gian của P2 (§2.3, §4.1) --------------------------
    train_months: int = 12
    test_months: int = 1
    granularity: str = "month"

    # --- không gian đặc trưng và tỉ lệ lớp --------------------------------
    top_k_features: int | None = 10_000   # §2.4, chọn theo |w| lớn nhất
    malware_rate: float = 0.10            # σ̂ ≈ 10%, ràng buộc C3 (§4.1)

    seed: int = 0

    # --- siêu tham số mô hình, nguyên văn Phụ lục A.1 ---------------------
    drebin_params: Mapping[str, Any] = field(
        default_factory=lambda: _frozen({"C": 1.0, "dual": "auto",
                                         "max_iter": 5000}))
    deepdrebin_params: Mapping[str, Any] = field(
        default_factory=lambda: _frozen({
            "hidden_units": (200, 200), "dropout": 0.5, "epochs": 10,
            "batch_size": 64, "learning_rate": 0.05, "optimizer": "sgd"}))

    # --- đường dẫn dẫn xuất ----------------------------------------------
    @property
    def android_dir(self) -> Path:
        return self.data_dir / "android-259k"

    @property
    def ember_dir(self) -> Path:
        return self.data_dir / "ember"

    def evolve(self, **changes) -> "Settings":
        """Bản sao có sửa đổi. Bản gốc không đổi.

        Dùng cho nhánh cấu hình cục bộ: `st.evolve(seed=1)` trong một vòng lặp
        quét seed, thay vì gán vào biến toàn cục rồi quên trả lại.
        """
        for k in changes:
            if k.endswith("_params") and changes[k] is not None:
                changes[k] = _frozen(changes[k])
        return dataclasses.replace(self, **changes)

    def ensure_dirs(self) -> "Settings":
        """Tạo `cache/` và `results/` nếu chưa có.

        Tách khỏi lúc import **có chủ ý**: `tesseract_repro.config` cũ gọi `mkdir()` ngay ở
        cấp module, nghĩa là chỉ `import tesseract_repro.config` thôi đã tạo thư mục trên
        đĩa. Một thư viện không nên có tác dụng phụ khi được import — nó khiến
        `--help`, việc thu thập test, và cả pyflakes cũng chạm vào hệ tệp.
        """
        for d in (self.cache_dir, self.results_dir):
            d.mkdir(parents=True, exist_ok=True)
        return self


_DEFAULTS = Settings()


def defaults() -> Settings:
    """Cấu hình chuẩn hiện hành của dự án."""
    return _DEFAULTS


def set_defaults(st: Settings) -> Settings:
    """Đổi cấu hình chuẩn. Trả về cái cũ, để khôi phục được.

    Chỉ dành cho điểm vào của script và cho test. Mã thư viện phải **truyền**
    `Settings` xuống chứ không gọi hàm này.
    """
    global _DEFAULTS
    old, _DEFAULTS = _DEFAULTS, st
    return old


def resolve(st: Settings | None) -> Settings:
    """`st` nếu được truyền, không thì cấu hình chuẩn — đọc lúc GỌI."""
    return _DEFAULTS if st is None else st
