"""Cưỡng chế các quy ước của `experiments/`.

Ba lỗi đã thực sự xảy ra trong dự án này và test ở đây là rào chắn cho từng
cái:

1. `--top-k` từng mang HAI nghĩa ở hai script, vì mỗi script tự dựng parser.
2. Quy tắc đặt tên file kết quả bị chép tay ở 20 chỗ, nên không nơi nào trả
   lời được "kết quả này do lượt chạy nào sinh ra" (Lỗi 3).
3. `core/config.py` là lớp tương thích tạm — nó chụp đường dẫn **lúc import**,
   nên `settings.set_defaults(...)` không có tác dụng với ai còn dùng nó.
"""
from __future__ import annotations

import ast
import pathlib

import pytest

EXP = pathlib.Path(__file__).resolve().parents[1] / "experiments"
SCRIPTS = sorted(EXP.glob("*.py"))


def _tree(path: pathlib.Path) -> ast.AST:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def test_there_are_scripts_to_check():
    assert len(SCRIPTS) >= 10


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_builds_its_parser_through_cli(path):
    """Không script nào được gọi thẳng `argparse.ArgumentParser(...)`.

    Cờ dùng chung phải đến từ `cli.standard_parser`, nếu không `--seed`,
    `--top-k`, `--force` lại trôi về mỗi nơi một nghĩa.
    """
    bad = [
        n.lineno for n in ast.walk(_tree(path))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "ArgumentParser"
    ]
    assert not bad, (
        f"{path.name} tự dựng argparse.ArgumentParser ở dòng {bad} — "
        "dùng `cli.standard_parser(__doc__, …)` rồi thêm cờ riêng vào đó.")


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_does_not_use_the_compat_config_module(path):
    """`core.config` chụp đường dẫn lúc import — script phải đọc `settings`."""
    hits = []
    for n in ast.walk(_tree(path)):
        if isinstance(n, ast.ImportFrom) and n.module:
            if n.module.endswith("core") and any(a.name == "config"
                                                 for a in n.names):
                hits.append(n.lineno)
            if n.module.endswith("core.config"):
                hits.append(n.lineno)
    assert not hits, (
        f"{path.name} import `core.config` ở dòng {hits} — dùng "
        "`settings.defaults()`, `io.result_path()` hoặc `paper.grids`.")


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda p: p.name)
def test_script_does_not_hand_build_a_results_path(path):
    """Đường dẫn `results/…` chỉ được sinh từ `io.result_path`."""
    src = path.read_text(encoding="utf-8")
    assert "RESULTS_DIR" not in src, (
        f"{path.name} còn ghép đường dẫn kết quả bằng tay — "
        "dùng `io.result_path(...)` hoặc `experiment.result_path(...)`.")
