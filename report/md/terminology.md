# Quy ước thuật ngữ và văn phong

Áp dụng cho toàn bộ bài viết trong `documents/`.

## Quy ước chung

1. **Tiêu đề mục: tiếng Anh. Thân bài: tiếng Việt.**
2. **Term chuyên ngành giữ nguyên tiếng Anh**, không cố dịch. Lần xuất hiện
   đầu tiên có thể chú giải ngắn trong ngoặc, sau đó dùng thẳng term.
3. **Không vay term của chuyên ngành khác.** Nếu một khái niệm đã có tên
   chuẩn trong ML / software engineering / data management thì dùng tên đó,
   không mượn ẩn dụ từ kế toán, y khoa, khảo cổ, quân sự.
4. **Một khái niệm — một từ.** Không dùng hai từ thay phiên cho cùng một thứ.
5. Văn phong khoa học/kĩ thuật: phát biểu được kiểm chứng, nêu bằng chứng
   kèm theo, không dùng tính từ cảm thán.

## Ba chỗ phải sửa so với bản nháp `brainstorm/BAO-CAO.md`

| bản nháp | vay từ ngành | dùng thay | ghi chú |
|---|---|---|---|
| **sổ cái** | kế toán | **traceability matrix** | nối claim công bố → giá trị đo → file nguồn → lệnh. Cùng họ khái niệm với *lineage* (DMBOK Ch12), nên gọi đúng tên thì tự neo vào khung lý thuyết |
| **hiện vật** / **tạo tác** | khảo cổ, bảo tàng | **artifact** | bản nháp dùng lẫn hai từ cho một khái niệm. `artifact` là term chuẩn trong nghiên cứu tái lập (ACM Artifact Evaluation) |
| **độ đặc hiệu** | chẩn đoán y khoa | **recall (gw)** | đã là tên cột trong kết quả (`recall_gw`), dùng luôn cho khớp mã–hình–văn |

## Bảng thuật ngữ

### Giữ nguyên tiếng Anh — không dịch

| term | ghi chú |
|---|---|
| `concept drift`, `time decay` | không dịch thành "trôi khái niệm" / "suy giảm theo thời gian" |
| `spatial bias`, `temporal bias` | |
| `seed` | không dịch thành "hạt giống ngẫu nhiên" |
| `feature`, `feature space`, `feature selection` | |
| `classifier`, `training set`, `test set`, `validation` | |
| `label`, `labeling cost` | |
| `provenance` | không dịch thành "xuất xứ" |
| `lineage` — *as designed* / *as implemented* | neo DMBOK Ch12 §4.1, giữ nguyên tiếng Anh |
| `metadata` | |
| `deterministic`, `determinism` | không dịch thành "tất định" |
| `overfitting` | không dịch thành "khớp quá" |
| `downsampling`, `undersampling` | |
| `grid search` | |
| `stratified k-fold`, `cross-validation` | |
| `precision`, `recall`, `F1` | |
| `prior` (tiên nghiệm lớp) | |
| `active learning`, `incremental retraining`, `rejection` | |
| `AUT`, `C1`, `C2`, `C3`, `φ`, `φ*`, `σ̂`, `δ`, `τ` | ký hiệu của P2, giữ nguyên |
| `goodware` (gw), `malware` (mw) | |
| `traceability matrix` | |
| `artifact` | |
| `reproduction study`, `reproducibility` | |
| `ground truth` | |
| `reference data` | neo DMBOK Ch10 |
| `data quality dimension` | neo DMBOK Ch13 |

### Dùng tiếng Việt — đã là cách nói chuẩn, không phải dịch gượng

| tiếng Việt | ghi chú |
|---|---|
| nhãn | khi nói về nhãn dữ liệu nói chung; dùng `label` khi nhắc tới trường dữ liệu cụ thể |
| tập dữ liệu | |
| mô hình | |
| tỉ lệ mã độc | `malware rate` cũng được, chọn một và giữ nhất quán |
| trục thời gian | |
| độ lệch chuẩn, trung bình điều hoà | term toán học chuẩn |
| kỳ kiểm thử | hoặc `test period`, chọn một |

### Tránh

| không dùng | vì |
|---|---|
| "bộ phân lớp" | dùng `classifier` |
| "ảo giác ổn định" | văn nói; viết thẳng: "độ lệch chuẩn giữa các fold chỉ 0,0004, nên con số trông ổn định" |
| "con số đáng sợ" | thay bằng phát biểu có kiểm chứng |
| "chôn", "bán rẻ", "mục đi" | ẩn dụ; dùng "link rot" cho URL hỏng |
| "nửa xây dựng" | dùng "constructive half" hoặc viết lại thành "các artifact khắc phục" |

## Lưu ý khi viết

- **Mỗi phát biểu định lượng đi kèm nguồn**: số mục, tên file kết quả, hoặc
  dòng trong traceability matrix.
- **Phân biệt rõ ba loại bằng chứng**, vì bài có cả ba và chúng có độ tin cậy
  khác nhau: (a) đọc mã nguồn, (b) phép đo lặp lại có đối chứng, (c) suy luận.
  Loại (c) phải nói rõ là suy luận.
- **Khi nêu một hiệu số, nêu luôn ngưỡng nhiễu tương ứng** — và nói rõ ngưỡng
  đó đo trên pipeline độc lập hay trên cùng một model.
