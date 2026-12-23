"""Token trình bày cho mọi hình — tách khỏi `config` vì đây là tài sản thiết kế.

`config` lẽ ra chỉ trả lời "chạy thí nghiệm thế nào". Bảng màu trả lời "vẽ ra
trông thế nào". Trộn chung thì mỗi lần đổi một hue phải sờ vào file chứa cả
`SEED` lẫn `TRAIN_MONTHS`, và ngược lại.

Ba hue phân loại đã qua `validate_palette.js` trên nền sáng #ffffff. Lớp mw/gw
phân biệt bằng **kiểu nét**, không bằng màu, nên danh tính không bao giờ chỉ
dựa vào màu — điều kiện bắt buộc cho người mù màu và cho bản in đen trắng.
"""
from __future__ import annotations

__all__ = ["SERIES_COLORS", "TUNING_COLORS", "INK", "GRID", "SURFACE"]

# Ba hue phân loại, gán theo thứ tự cố định — không bao giờ xoay vòng.
SERIES_COLORS = {"f1": "#257de0", "recall": "#f47230", "precision": "#00b894"}

# Hình 7 dùng mã hoá riêng: xám = trước tinh chỉnh, xanh = sau tinh chỉnh.
# Cặp này KHÔNG đạt sàn chroma của validator — đó là ngoại lệ "xám ngữ cảnh"
# đã ghi trong tài liệu: xám ở đây là đường nền lùi lại, không phải một chuỗi
# ngang hàng.
TUNING_COLORS = {"baseline": "#6f6f6f", "tuned": "#257de0"}

# Mực chữ, lưới, nền. Chữ luôn mang token chữ, không bao giờ mang màu chuỗi.
INK, GRID, SURFACE = "#191919", "#d8d8d8", "#ffffff"
