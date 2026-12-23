"""Sổ cái kết quả — mỗi con số đi kèm nguồn gốc và cách tái sinh ra nó.

Với một đồ án quản lý dữ liệu thì đây không phải phụ lục: nó CHÍNH LÀ nội dung.
Các phát hiện về P2 đều có dạng "bài báo công bố X, ta đo được Y". Lời đó chỉ
đáng tin nếu Y truy được về tận lệnh đã sinh ra nó — đúng thứ mà P2 thiếu và là
lý do chúng tôi phải đoán mò suốt (top-10k không khai báo, φ* không gieo hạt,
Bảng 3 giấu n_train, hàm vẽ Hình 13 bị comment).

Mỗi dòng sổ cái gồm:
    artifact · model · quantity · ours · paper · delta · status · source · command

`status`:
    khop        — trong dung sai
    lech        — ngoài dung sai
    khong_so    — bài báo không công bố con số tương ứng
    thieu       — chưa chạy

Bố cục gói (tách từ một file 682 dòng):
    row.py          Row, dung sai, hàm đọc kết quả
    collectors.py   một hàm cho mỗi hiện vật — kiến thức về bài báo
    inventory.py    13 hình + 4 bảng, đọc từ mục lục bài báo
    engine.py       gom, kiểm độ phủ, kết xuất Markdown
"""
from tesseract_repro.report.ledger.engine import (EXTRA_ARTIFACTS, INVENTORY, _artifact_key,
                              check_coverage, collect, coverage_summary,
                              to_markdown)
from tesseract_repro.report.ledger.row import TOL_AUT, Row

__all__ = ["Row", "TOL_AUT", "collect", "to_markdown", "check_coverage",
           "coverage_summary", "_artifact_key", "INVENTORY", "EXTRA_ARTIFACTS"]
