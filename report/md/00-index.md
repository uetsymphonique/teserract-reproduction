# Báo cáo — chỉ mục

Bài viết chia theo mục, mỗi mục một file. Ghép theo thứ tự tên file.

| file | mục | trạng thái | từ |
|---|---|---|--:|
| `01-introduction.md` | 1. Introduction | **đã viết** | ~2.070 |
| `02-background.md` | 2. Background | **đã viết** | ~4.270 |
| `03-related-work.md` | 3. Related Work | **đã viết** | ~2.050 |
| `04-tesseract.md` | 4. TESSERACT: The Method Under Analysis | **đã viết** | ~3.590 |
| `05-experiments.md` | 5. Experiments and Evaluation | **đã viết** | ~6.100 |
| `06-conclusion.md` | 6. Conclusion | **đã viết** | ~1.200 |
| `99-references.md` | References | **đã viết** | 34 mục |

Sáu mục, theo `../outline.md`. Mục Data không đứng riêng: phần mô tả dữ liệu
của bài báo nằm ở §4.6, phần kiểm toán dữ liệu và mã của báo cáo nằm ở §5.1
và §5.2.

## Quy ước

- Bố cục: `../outline-v2.md`
- Thuật ngữ và văn phong: `../terminology.md`
  — mọi tiêu đề tiếng Anh, kể cả cấp ba, theo title case; thân bài tiếng
  Việt; term chuyên ngành giữ tiếng Anh; không vay term của ngành khác
- Trích dẫn bằng số: `[1]`, `[4]`… theo `99-references.md`
- Nhấn mạnh: in đậm chỉ dùng cho nhãn mở đoạn (ví dụ "Trục thời gian."), không
  dùng cho từ khoá giữa câu. Cần nhấn nhẹ thì *in nghiêng*; mặc định để chữ
  thường. Con số và tên bảng/hình không in đậm
- Không dùng chữ đẳng khoảng trong thân báo cáo. Term tiếng Anh, tên biến, ký
  hiệu toán, tên lệnh và tên kho mã đều *in nghiêng*. Quy ước này không áp cho
  chính file index và các file ghi chú
- **Không dùng hệ nhãn F1–F25.** Mỗi phát hiện là một tiểu mục có tiêu đề mô
  tả, trích chéo bằng số mục. Bảng tra duy nhất đặt ở §5.8
- Trích DAMA-DMBOK ghi kèm chương và mục ngay trong dấu ngoặc vuông:
  *[4, Ch13 §1.3.1]*. Không ghi *ChNN §x.y* trần
- Hai hệ số mục chồng nhau: §N của báo cáo và §N của bài báo. Mặc định §N là
  của báo cáo. Khi trỏ vào bài báo thì phải nói rõ ("§7 của bài", "mục của
  [1]"); khi một chỗ dễ nhầm thì viết "§5 của báo cáo này"

## Nguồn

| nguồn | vai trò |
|---|---|
| `../../brainstorm/BAO-CAO.md` | bản nháp 983 dòng / 10.637 từ — **nguồn nội dung chính**, không sửa nữa |
| `../../brainstorm/phan-tich-lien-he-dmbok.md` | phân tích DAMA-DMBOK đầy đủ, 806 dòng |
| `../../brainstorm/require.md` | yêu cầu của môn học |
| `../../codespace/results/TRACEABILITY.csv` | 200 dòng đối chiếu — mọi con số định lượng phải truy được về đây |
| `../../codespace/NOTES.md` | nhật ký nghiên cứu, 2.273 dòng |
| `../../brainstorm/2402.01359v2.pdf` | P2 — bài báo được phân tích |

## Ghép thành một file

```bash
cd documents/report && cat 0[1-6]-*.md 99-references.md > ../BAO-CAO-FULL.md
```
