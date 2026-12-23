"""Đọc/ghi kết quả thực nghiệm — một chỗ duy nhất, có bảo vệ.

LÝ DO TỒN TẠI. Ba lần trong dự án này, một script đã **xoá trắng kết quả của
chính nó**:

  1. `tab01_bias_settings.py` chạy DeepDrebin đè mất 12 ô Drebin của Bảng 1.
  2. `fig07_algorithm1.py` chạy mặc định (1 seed) đè mất lưới 3 seed —
     60 dòng còn 20, và đó chính là dữ liệu của phát hiện "φ* bất ổn".
  3. (cùng cơ chế, phát hiện khi rà lại) mọi `df.to_csv(path)` khác trong
     `experiments/` đều có thể gây ra điều tương tự.

Nguyên nhân chung: mỗi kết quả là một **phần** của một bảng, nhưng `to_csv`
ghi như thể nó là **toàn bộ** bảng. Sửa bằng cách bắt người gọi nói rõ khoá
định danh một dòng; có khoá thì gộp, không có khoá thì mới được ghi đè.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from tesseract_repro.settings import Settings, resolve


def merge_rows(df: pd.DataFrame, path: Path,
               keys: list[str]) -> pd.DataFrame:
    """Gộp `df` với bảng đã có ở `path` theo `keys`, trả về khung đã gộp.

    Dòng cũ KHÔNG trùng khoá được giữ lại; dòng trùng khoá bị `df` thay thế.
    Tách riêng khỏi `write_csv` để người gọi còn sắp xếp lại trước khi ghi
    (Bảng 1 có thứ tự setting riêng, không phải thứ tự chữ cái).
    """
    path = Path(path)
    if path.exists():
        # `float_precision='round_trip'` là BẮT BUỘC: bộ phân tích số thực
        # mặc định của pandas không round-trip, nên 0.10222747059368344 đọc
        # lại thành 0.1022274705936834. Khoá gộp là số thực (φ), nên sai số
        # một ULP biến "thay thế dòng cũ" thành "thêm dòng trùng".
        old = pd.read_csv(path, float_precision="round_trip")
        missing = [k for k in keys if k not in old.columns or k not in df.columns]
        if missing:
            raise ValueError(
                f"{path.name}: thiếu cột khoá {missing}; "
                "sửa `keys` hoặc xoá file cũ, đừng ghi đè âm thầm")
        oi, ni = old.set_index(keys), df.set_index(keys)
        kept = oi[~oi.index.isin(ni.index)]
        # Giữ nguyên thứ tự: dòng mới trước, dòng cũ sống sót sau. KHÔNG sắp
        # xếp theo khoá — làm vậy sẽ đổi byte của mọi file đã có mà không đổi
        # một con số nào, khiến phép đối chiếu "trước/sau" mất tác dụng.
        df = pd.concat([ni, kept]).reset_index()
    return df


def _ensure_parent(path: Path) -> Path:
    """Tạo thư mục chứa nếu chưa có, rồi trả lại chính `path`.

    Cần từ khi `tesseract_repro.config` thôi gọi `mkdir()` ở cấp module. Tạo thư mục lúc
    **ghi** là đúng chỗ; làm việc đó lúc **import** thì không — khi ấy chỉ
    `--help` hay một lượt thu thập test cũng chạm vào hệ tệp.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def result_path(filename: str, settings: Settings | None = None) -> Path:
    """`results/<filename>` — nơi DUY NHẤT biết thư mục kết quả nằm ở đâu.

    Trước đây 20 chỗ trong `experiments/` tự ghép `config.RESULTS_DIR / …`.
    `config` chụp đường dẫn **lúc import**, nên không cách nào đổi được thư
    mục kết quả khi đang chạy; hàm này phân giải **lúc gọi**, vì vậy
    `settings.set_defaults(...)` mới có tác dụng thật.
    """
    return resolve(settings).results_dir / filename


def write_csv(df: pd.DataFrame, path: Path, *, keys: list[str] | None = None,
              index: bool = False) -> Path:
    """Ghi `df` ra `path`, gộp theo `keys` nếu có.

    Không truyền `keys` nghĩa là người gọi khẳng định `df` là toàn bộ bảng —
    khi đó ghi đè là đúng.
    """
    path = Path(path)
    if keys:
        df = merge_rows(df, path, keys)
    df.to_csv(_ensure_parent(path), index=index)
    return path


def read_json(path: Path):
    return json.loads(Path(path).read_text())


def write_json(obj, path: Path) -> Path:
    path = _ensure_parent(Path(path))
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False))
    return path


def cached_json(path: Path, build, *, force: bool = False, label: str = ""):
    """Trả về nội dung `path`; chỉ gọi `build()` khi chưa có hoặc `force`.

    Khuôn "nếu file có rồi thì đọc lại" đang được chép tay ở 6 script.
    """
    path = Path(path)
    if path.exists() and not force:
        if label:
            print(f"    [cache] {label}")
        return read_json(path)
    return write_json(build(), path) and read_json(path)
