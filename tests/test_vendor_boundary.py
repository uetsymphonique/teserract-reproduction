"""Ranh giới giữa mã CHẠY và mã giữ để THAM KHẢO.

Dự án có ba loại mã, và trộn chúng là cách một repo trở nên khó đọc:

    src/tesseract_repro/              mã của ta
    src/vendor/          mã đi mượn, CÓ chạy        — trên đường import
    vendor-reference/    mã đi mượn, KHÔNG chạy     — ngoài đường import

Loại thứ ba từng nằm chung với loại thứ hai. Hậu quả: `import transcend` chạy
được, dù không một dòng nào trong dự án gọi tới nó. Một gói không bao giờ
được thực thi mà lại sẵn sàng để import là cái bẫy — lần sau có người dùng
nhầm nó thay cho `tesseract.transcendent` thì không có gì cản.

Test này giữ ranh giới đó. Nếu sau này cần dùng thật một gói tham khảo, việc
đúng là **chuyển nó sang `src/vendor/`** và sửa test, chứ không phải chọc
thủng ranh giới.
"""
from __future__ import annotations

import ast
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
REFERENCE_ONLY = {p.name for p in (ROOT / "vendor-reference").iterdir()
                  if p.is_dir() and not p.name.startswith((".", "_"))}


def _top_level_imports(path: pathlib.Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    out: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            out.add(node.module.split(".")[0])
        elif isinstance(node, ast.Import):
            out.update(a.name.split(".")[0] for a in node.names)
    return out


def test_there_is_something_to_guard():
    """Nếu thư mục tham khảo rỗng thì các test dưới sẽ xanh một cách vô nghĩa."""
    assert REFERENCE_ONLY, "vendor-reference/ rỗng — test này đang không bảo vệ gì"


def test_running_code_never_imports_a_reference_only_package():
    offenders = []
    for folder in ("src/tesseract_repro", "src/vendor", "experiments", "tests"):
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.name == pathlib.Path(__file__).name:
                continue
            hit = _top_level_imports(path) & REFERENCE_ONLY
            if hit:
                offenders.append(f"{path.relative_to(ROOT)} -> {sorted(hit)}")
    assert not offenders, (
        "mã chạy đang import gói chỉ-để-tham-khảo:\n  " + "\n  ".join(offenders)
        + f"\nCác gói tham khảo: {sorted(REFERENCE_ONLY)}. Muốn dùng thật thì "
        "chuyển sang src/vendor/ và sửa test này — đừng nới ranh giới.")


def test_reference_only_packages_are_not_importable():
    """Ranh giới phải có thật lúc chạy, không chỉ trên giấy."""
    import importlib.util
    for name in sorted(REFERENCE_ONLY):
        assert importlib.util.find_spec(name) is None, (
            f"`{name}` vẫn import được — nó đang nằm trên sys.path. "
            "Kiểm tra lại `where` trong pyproject.toml.")


def test_every_reference_package_says_why_it_is_kept():
    """Giữ mã chết mà không ghi lý do thì ba tháng nữa không ai dám xoá."""
    doc = (ROOT / "vendor-reference" / "README.md").read_text(encoding="utf-8")
    for name in sorted(REFERENCE_ONLY):
        assert f"`{name}/`" in doc or f"## {name}" in doc, (
            f"vendor-reference/README.md không giải thích vì sao giữ `{name}`")


def test_vendored_packages_resolve_to_the_files_in_this_repo():
    """Mã mượn phải giải về `src/vendor/`, không về một thư mục trùng tên nào khác.

    Cái bẫy có thật ở máy này: thư mục cha của dự án tên là `tesseract/`, trùng
    tên gói. Chạy Python từ thư mục ông nội thì `import tesseract` bắt vào
    *namespace package* rỗng đó thay vì gói thật. Hiện submodule vẫn giải đúng
    nhờ finder của bản cài editable, nhưng chỗ dựa ấy mỏng — chỉ cần ai đó đặt
    một `metrics.py` vào thư mục kia là số liệu đổi mà không ai biết.

    Nên ta kiểm thứ thực sự quan trọng: **file** được nạp, chứ không phải tên.
    """
    import importlib

    vendor = ROOT / "src" / "vendor"
    for pkg, sub in (("tesseract", "metrics"), ("ember", None)):
        mod = importlib.import_module(f"{pkg}.{sub}" if sub else pkg)
        got = pathlib.Path(mod.__file__).resolve()
        assert got.is_relative_to(vendor), (
            f"{pkg}{'.' + sub if sub else ''} nạp từ {got}, "
            f"không phải từ {vendor}. Có thư mục trùng tên che mất gói.")
