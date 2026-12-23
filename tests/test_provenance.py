"""Sổ cái phải truy được về mã còn tồn tại — không chỉ về một chuỗi ký tự.

VÌ SAO CẦN TEST NÀY. Cột `command` của sổ cái là lời hứa "chạy lệnh này sẽ ra
lại con số kia". Lời hứa ấy chưa từng được kiểm. Hai cách nó âm thầm sai:

  1.  Đổi tên một script -> 146/148 dòng sổ cái trỏ vào hư không. Chính lần
      refactor này đã đổi tên cả 11 script; nếu quên một chỗ `sed` thì không
      có gì báo.
  2.  Lỗi 3 (xem NOTES.md): `results/` từng chứa số của HAI phiên bản mã cho
      cùng một hình, vì không ai buộc kết quả vào mã sinh ra nó.

Test này đóng lỗ thứ nhất hoàn toàn. Lỗ thứ hai cần đóng dấu phiên bản vào
từng file kết quả — nay làm được vì `codespace/` đã là kho git.
"""
from __future__ import annotations

import pathlib
import re

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def ledger_df():
    from tesseract_repro.report import ledger
    return ledger.collect()


def _scripts_in(cmd: str) -> list[str]:
    return re.findall(r"experiments/([A-Za-z_0-9]+)\.py", str(cmd))


def test_every_command_names_a_script_that_exists(ledger_df):
    missing = sorted({
        name for cmd in ledger_df["command"].dropna()
        for name in _scripts_in(cmd)
        if not (ROOT / "experiments" / f"{name}.py").exists()})
    assert not missing, (
        f"sổ cái trỏ tới script không tồn tại: {missing}. "
        "Đổi tên script thì phải cập nhật cột `command` trong cùng một commit.")


def test_most_rows_actually_carry_a_command(ledger_df):
    """Một dòng không có lệnh tái sinh thì không kiểm chứng được."""
    has = ledger_df["command"].fillna("").str.contains("experiments/").sum()
    assert has >= 0.9 * len(ledger_df), (
        f"chỉ {has}/{len(ledger_df)} dòng có lệnh tái sinh")


def test_every_experiment_script_is_reachable_from_the_ledger(ledger_df):
    """Script không xuất hiện trong sổ cái nào = kết quả của nó không được đối chiếu."""
    named = {n for cmd in ledger_df["command"].dropna() for n in _scripts_in(cmd)}
    on_disk = {p.stem for p in (ROOT / "experiments").glob("*.py")
               if p.stem != "make_ledger"}
    orphan = sorted(on_disk - named)
    assert not orphan, (
        f"script không được sổ cái nhắc tới: {orphan}. Hoặc viết collector "
        "cho nó, hoặc nói rõ vì sao nó không sinh hiện vật nào.")


def test_run_id_prefixes_are_decoupled_from_script_names():
    """Mã định danh lần chạy (`exp01-…`) CỐ Ý không đi theo tên file script.

    Tên script nói *nó dựng hiện vật nào* (`fig06_decay_and_tau.py`); mã định
    danh lần chạy là nhãn ổn định nằm cả trong tên file kết quả lẫn trong
    trường `run.name` bên trong JSON. Buộc hai thứ vào nhau nghĩa là mỗi lần
    đổi tên script lại phải viết lại 44 file kết quả và nội dung bên trong
    chúng — đúng kiểu thay đổi làm hỏng phép đối chiếu mà không đổi con số nào.

    Test này ghi lại quyết định đó, và sẽ đổ nếu ai đó vô tình đổi tiền tố.
    """
    import json
    res = ROOT / "results"
    sample = sorted(res.glob("exp*.json"))
    assert sample, "không còn file kết quả nào mang tiền tố mã định danh"
    for p in sample[:8]:
        name = json.loads(p.read_text())["run"]["name"]
        assert name == p.stem, (
            f"{p.name}: tên file và `run.name` ({name}) phải trùng nhau — "
            "đó là thứ buộc một con số vào đúng lần chạy đã sinh ra nó")
