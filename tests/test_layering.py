"""Cưỡng chế phân tầng của gói `tesseract_repro`.

VÌ SAO CẦN TEST NÀY. Bố cục thư mục chỉ là gợi ý: Python vui vẻ cho
`tesseract_repro/core/io.py` import `tesseract_repro.report.ledger` và tạo một vòng phụ thuộc mà không
ai thấy, cho tới lúc một `import` vô hại ở chỗ khác gãy. Trước khi tách tầng,
cả 19 module nằm phẳng trong một thư mục và `config` bị 11 module import —
không có cách nào *phát hiện* một phụ thuộc đi sai chiều.

Bốn tầng, chỉ được import xuống dưới:

    0  tesseract_repro.paper     những gì BÀI BÁO công bố — dữ liệu thuần
       tesseract_repro.settings  cấu hình chạy
    1  tesseract_repro.core      hạ tầng: config, io, cli, theme, plotting
    2  tesseract_repro.ml        nghiệp vụ: mô hình, đặc trưng, lấy mẫu, bộ chạy
    3  tesseract_repro.report    đối chiếu và sổ cái

Thêm một tầng hoặc đổi quy tắc thì sửa `LAYER` ở đây — và phải cố ý.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "tesseract_repro"

LAYER = {"paper": 0, "settings": 0, "core": 1, "ml": 2, "report": 3}


def _layer_of(path: pathlib.Path) -> tuple[str, int] | None:
    """Tầng của một file theo đường dẫn tương đối trong `tesseract_repro/`."""
    rel = path.relative_to(SRC).parts
    key = rel[0][:-3] if rel[0].endswith(".py") else rel[0]
    return (key, LAYER[key]) if key in LAYER else None


def _imported_p2_packages(path: pathlib.Path) -> set[str]:
    """Các gói con của `tesseract_repro` mà file này import, đọc bằng AST chứ không bằng regex.

    Regex từng bỏ sót đúng ba dạng trong chính dự án này: import thụt lề trong
    thân hàm, import nhiều dòng trong ngoặc, và `# noqa` bám đuôi. AST không
    bỏ sót dạng nào.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            parts = node.module.split(".")
            if parts[0] == "tesseract_repro":
                if len(parts) > 1:
                    out.add(parts[1])
                else:                       # from tesseract_repro import <ten>
                    out.update(a.name for a in node.names)
        elif isinstance(node, ast.Import):
            for a in node.names:
                parts = a.name.split(".")
                if parts[0] == "tesseract_repro" and len(parts) > 1:
                    out.add(parts[1])
    return out


ALL_FILES = sorted(SRC.rglob("*.py"))


@pytest.mark.parametrize("path", ALL_FILES, ids=lambda p: str(p.name))
def test_module_only_imports_lower_layers(path):
    here = _layer_of(path)
    if here is None:                        # tesseract_repro/__init__.py
        return
    name, lvl = here
    for dep in _imported_p2_packages(path):
        if dep not in LAYER:                # ví dụ `setup_logging` từ tesseract_repro/__init__
            continue
        assert LAYER[dep] <= lvl, (
            f"{path.relative_to(SRC)} (tầng {lvl}, {name}) import "
            f"tesseract_repro.{dep} ở tầng {LAYER[dep]} — phụ thuộc đi NGƯỢC lên trên. "
            "Hoặc chuyển module, hoặc đảo chiều phụ thuộc; đừng nới quy tắc.")


def test_paper_layer_imports_nothing_from_p2():
    """Tầng 0 phải thật sự là lá: nếu nó import lên, mọi tầng khác hết an toàn."""
    for path in sorted((SRC / "paper").rglob("*.py")):
        deps = {d for d in _imported_p2_packages(path) if d in LAYER}
        assert not deps, f"{path.name} import {sorted(deps)}; tesseract_repro.paper phải là lá"


def test_every_subpackage_is_declared_in_layer_map():
    """Thư mục con mới mà quên khai báo tầng thì test này đổ, không trôi lọt."""
    found = {p.name for p in SRC.iterdir()
             if p.is_dir() and not p.name.startswith(("_", "."))}
    assert found <= set(LAYER), f"gói con chưa khai báo tầng: {found - set(LAYER)}"
