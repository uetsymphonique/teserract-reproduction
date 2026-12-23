"""Kiểm kê hiện vật của P2 — một mệnh đề độc lập với mã thu thập."""
from __future__ import annotations

__all__ = ["INVENTORY", "EXTRA_ARTIFACTS"]

# ======================================================================
#  Kiểm kê hiện vật — và vì sao nó phải tồn tại
#
#  Bảng 4 của P2 bị bỏ sót suốt nhiều lượt báo cáo. Nguyên nhân không phải
#  bất cẩn một lần: `collect()` trước đây gọi tay một danh sách hàm, nên một
#  hiện vật KHÔNG có hàm thu thập thì đơn giản là không xuất hiện — không lỗi,
#  không cảnh báo, không dòng nào trong sổ cái. Thiếu sót im lặng.
#
#  INVENTORY là mệnh đề độc lập: "P2 có đúng 17 hiện vật này". Nó được đọc từ
#  mục lục bài báo, không từ mã. `collect()` đối chiếu hai bên và **ném lỗi**
#  nếu lệch. Thêm một hiện vật vào kiểm kê mà quên viết collector thì sổ cái
#  không sinh ra được — đúng hành vi mong muốn.
#
#  Đây là bản rút gọn có chủ ý của phương án "mỗi thực nghiệm tự khai báo dòng
#  của nó". Phương án đầy đủ phải sửa cả 11 script và chỉ đổi *chỗ đặt* mã;
#  nó không sửa được lỗi đã xảy ra. Lỗi đã xảy ra là **không ai so danh sách
#  hiện vật của bài với danh sách collector**, và 40 dòng dưới đây sửa đúng nó.
# ======================================================================

#: 13 hình + 4 bảng. Khoá là tiền tố `artifact` mà các Row dùng.
INVENTORY: dict[str, str] = {
    "Hình 1":  "phân bố tập dữ liệu theo thời gian (§2.3)",
    "Hình 2":  "suy giảm theo thời gian, 4 panel toàn-đặc-trưng / top-10k (§2.4)",
    "Hình 3":  "thiên lệch không gian — quét tỉ lệ mw tập TEST (§3.1)",
    "Hình 4":  "ví dụ động cơ, SVM tuyến tính 2 đặc trưng (§3)",
    "Hình 5":  "thiên lệch không gian — quét tỉ lệ mw tập TRAIN (§3.1)",
    "Hình 6":  "suy giảm theo thời gian ở δ = φ = 10% (§4.4)",
    "Hình 7":  "trước/sau Thuật toán 1, 6 panel (§4.4)",
    "Hình 8":  "EMBER — suy giảm theo thời gian (§5.1)",
    "Hình 9":  "EMBER — ước lượng tích luỹ (§5.1)",
    "Hình 10": "huấn luyện lại tăng dần (§6.1)",
    "Hình 11": "học chủ động theo độ bất định (§6.1)",
    "Hình 12": "từ chối bằng TRANSCENDENT (§6.1)",
    "Hình 13": "bản tích luỹ của Hình 6 (Phụ lục A.3)",
    "Bảng 1":  "bốn kịch bản thiên lệch × 8 cột (§3.2)",
    "Bảng 2":  "AUT theo cửa sổ quan sát τ (§4.2)",
    "Bảng 3":  "AUT sau Thuật toán 1 (§4.4)",
    "Bảng 4":  "so sánh hiệu năng/chi phí các phương pháp trì hoãn (§6.1)",
}

#: Hiện vật của RIÊNG chúng tôi, không có trong P2. Tách khỏi INVENTORY để
#: không bao giờ bị đếm lẫn vào tỉ lệ tái lập.
EXTRA_ARTIFACTS: dict[str, str] = {
    "Hình 14": "hai trục thời gian — exp10, không có trong P2",
}

