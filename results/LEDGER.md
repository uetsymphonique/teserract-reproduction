# Sổ cái kết quả tái lập — P2 (TESSERACT Extended)

Sinh lúc 2026-12-23T12:59:10 · Python 3.12.16 · numpy 2.0.2 · pandas 2.2.3

Mỗi dòng: con số của ta, con số bài báo công bố (nếu có), và **lệnh sinh ra nó**. `khong_so` nghĩa là bài báo không công bố giá trị tương ứng — không phải ta thất bại.

| trạng thái | số dòng |
|---|---|
| khop | 81 |
| lech | 26 |
| khong_so | 24 |
| thieu | 17 |

## Chi tiết

| hiện vật | mô hình | đại lượng | ta | bài báo | lệch | tt | nguồn | ghi chú |
|---|---|---|---|---|---|---|---|---|
| Hình 1 | — | tổng số mẫu | 259230 | 259230 | 0.0 | khop | fig1-distribution.csv |  |
| Hình 1 | — | số malware | 26387 | 26387 | 0.0 | khop | fig1-distribution.csv |  |
| Hình 1 | — | số goodware | 232843 | 232843 | 0.0 | khop | fig1-distribution.csv |  |
| Hình 1 | — | tỉ lệ mw trung bình/tháng | 0.1002 | 0.1 | 0.0002 | khop | fig1-distribution.csv |  |
| Hình 1 | — | số tháng | 60 | 60 | 0.0 | khop | fig1-distribution.csv |  |
| Hình 2a | drebin | AUT(F1,48m) toàn bộ đặc trưng | 0.4721 |  |  | khong_so | exp01-drebin-full.json | bài không tách riêng AUT cho panel này |
| Hình 2b | drebin | AUT(F1,48m) top-10k | 0.4962 | 0.5 | -0.0038 | khop | exp01-drebin-top10000.json |  |
| Hình 2 | drebin | chênh lệch do chọn top-10k | 0.0241 |  |  | khong_so | — (dẫn xuất) | PHÁT HIỆN 1: chú thích hình không nói đã chọn đặc trưng |
| Hình 2c | deepdrebin | AUT(F1,48m) toàn bộ đặc trưng | 0.4194 |  |  | khong_so | exp01-deepdrebin-full.json | lớp đầu 531.459.400 tham số; chạy CPU 16 luồng, 2h18 |
| Hình 2d | deepdrebin | AUT(F1,48m) top-10k | 0.4922 | 0.49 | 0.0022 | khop | exp01-deepdrebin-top10000.json |  |
| Hình 2 | deepdrebin | chênh lệch do chọn top-10k | 0.0728 |  |  | khong_so | — (dẫn xuất) | PHÁT HIỆN 1 (mạnh hơn ở deepdrebin): gấp 3x mức của drebin |
| Hình 3 | drebin | Precision(mw) tăng theo %mw test | đúng | đúng |  | khop | fig3-drebin.csv |  |
| Hình 3 | drebin | F1(mw) phồng theo %mw test | đúng | đúng |  | khop | fig3-drebin.csv |  |
| Hình 3 | drebin | Precision(gw) giảm theo %mw test | đúng | đúng |  | khop | fig3-drebin.csv |  |
| Hình 3 | drebin | Recall(mw) bất biến khi giữ nguyên 20,690 mw (4 mốc) | đúng | đúng |  | khop | fig3-drebin.csv |  |
| Hình 3 | deepdrebin | Precision(mw) tăng theo %mw test | đúng | đúng |  | khop | fig3-deepdrebin.csv |  |
| Hình 3 | deepdrebin | F1(mw) phồng theo %mw test | đúng | đúng |  | khop | fig3-deepdrebin.csv |  |
| Hình 3 | deepdrebin | Precision(gw) giảm theo %mw test | đúng | đúng |  | khop | fig3-deepdrebin.csv |  |
| Hình 3 | deepdrebin | Recall(mw) bất biến khi giữ nguyên 20,690 mw (4 mốc) | đúng | đúng |  | khop | fig3-deepdrebin.csv |  |
| Hình 4 | svm-2d | Recall(mw) tăng theo %mw train | đúng | đúng |  | khop | fig4-motivating.csv |  |
| Hình 4 | svm-2d | Precision(mw) giảm theo %mw train | đúng | đúng |  | khop | fig4-motivating.csv |  |
| Hình 5 | drebin | Recall(mw) tăng theo %mw train (test 10%) | đúng | đúng |  | khop | fig5-drebin.csv |  |
| Hình 5 | drebin | Precision(mw) giảm theo %mw train (test 10%) | đúng | đúng |  | khop | fig5-drebin.csv |  |
| Hình 5 | drebin | Recall(mw) tăng theo %mw train (test 90%) | đúng | đúng |  | khop | fig5-drebin.csv |  |
| Hình 5 | drebin | Precision(mw) giảm theo %mw train (test 90%) | đúng | đúng |  | khop | fig5-drebin.csv |  |
| Hình 5 | deepdrebin | Recall(mw) tăng theo %mw train (test 10%) | đúng | đúng |  | khop | fig5-deepdrebin.csv |  |
| Hình 5 | deepdrebin | Precision(mw) giảm theo %mw train (test 10%) | đúng | đúng |  | khop | fig5-deepdrebin.csv |  |
| Hình 5 | deepdrebin | Recall(mw) tăng theo %mw train (test 90%) | đúng | đúng |  | khop | fig5-deepdrebin.csv |  |
| Hình 5 | deepdrebin | Precision(mw) giảm theo %mw train (test 90%) | đúng | đúng |  | khop | fig5-deepdrebin.csv |  |
| Bảng 2 | drebin | số ô khớp (±0,02) | 31/31 | 31/31 |  | khop | exp01-drebin-top10000.json |  |
| Hình 6 | drebin | AUT(F1,48m) | 0.4962 | 0.5 | -0.0038 | khop | exp01-drebin-top10000.json |  |
| Bảng 2 | deepdrebin | số ô khớp (±0,02) | 15/31 | 31/31 |  | lech | exp01-deepdrebin-top10000.json |  |
| Hình 6 | deepdrebin | AUT(F1,48m) | 0.4922 | 0.49 | 0.0022 | khop | exp01-deepdrebin-top10000.json |  |
| Bảng 3 | drebin | AUT(F1,48m) @ σ̂ | 0.4962 | 0.5 | -0.0038 | khop | table3-drebin.csv |  |
| Bảng 3 | drebin | AUT(F1,48m) @ φ*_F1 | 0.523 | 0.51 | 0.013 | khop | table3-drebin.csv |  |
| Bảng 3 | drebin | AUT(F1,48m) @ φ*_Pr | 0.4819 | 0.39 | 0.0919 | lech | table3-drebin.csv |  |
| Bảng 3 | drebin | AUT(F1,48m) @ φ*_Rec | 0.4212 | 0.37 | 0.0512 | lech | table3-drebin.csv |  |
| Bảng 3 | drebin | n_train @ φ*_F1 | 18990 |  |  | khong_so | table3-drebin.csv | PHÁT HIỆN 7: Bảng 3 của P2 không có cột n_train |
| Hình 7a/d | drebin | ΔAUT(F1,48m) sau tinh chỉnh | 0.0268 |  |  | khong_so | exp05-drebin-tr2014-*.json | P2 nói cả 6 panel đều cải thiện |
| Hình 7b/e | drebin | ΔAUT(F1,24m) sau tinh chỉnh | 0.0011 |  |  | khong_so | exp05-drebin-tr2015-*.json | P2 nói cả 6 panel đều cải thiện |
| Hình 7c/f | drebin | ΔAUT(F1,24m) sau tinh chỉnh | -0.0847 |  |  | khong_so | exp05-drebin-tr2016-*.json | P2 nói cả 6 panel đều cải thiện |
| Bảng 3 | deepdrebin | AUT(F1,48m) @ σ̂ | 0.4922 | 0.49 | 0.0022 | khop | table3-deepdrebin.csv |  |
| Bảng 3 | deepdrebin | AUT(F1,48m) @ φ*_F1 | 0.4275 | 0.53 | -0.1025 | lech | table3-deepdrebin.csv |  |
| Bảng 3 | deepdrebin | AUT(F1,48m) @ φ*_Pr | 0.4738 | 0.32 | 0.1538 | lech | table3-deepdrebin.csv |  |
| Bảng 3 | deepdrebin | AUT(F1,48m) @ φ*_Rec | 0.5547 | 0.3 | 0.2547 | lech | table3-deepdrebin.csv |  |
| Bảng 3 | deepdrebin | n_train @ φ*_F1 | 28485 |  |  | khong_so | table3-deepdrebin.csv | PHÁT HIỆN 7: Bảng 3 của P2 không có cột n_train |
| Hình 7a/d | deepdrebin | ΔAUT(F1,48m) sau tinh chỉnh | -0.0647 |  |  | khong_so | exp05-deepdrebin-tr2014-*.json | P2 nói cả 6 panel đều cải thiện |
| Hình 7b/e | deepdrebin | ΔAUT(F1,24m) sau tinh chỉnh | -0.0408 |  |  | khong_so | exp05-deepdrebin-tr2015-*.json | P2 nói cả 6 panel đều cải thiện |
| Hình 7c/f | deepdrebin | ΔAUT(F1,24m) sau tinh chỉnh | -0.0033 |  |  | khong_so | exp05-deepdrebin-tr2016-*.json | P2 nói cả 6 panel đều cải thiện |
| Hình 8 | ember | AUT(F1) — suy giảm theo thời gian |  |  |  | thieu | — | P2 dùng 255.499 gw / 148.231 mw; lọc theo năm cho 725.652 / 800.000. Bài không nêu công thức lấy mẫu con |
| Hình 9 | ember | AUT(F1) — ước lượng tích luỹ |  |  |  | thieu | — | P2 dùng 255.499 gw / 148.231 mw; lọc theo năm cho 725.652 / 800.000. Bài không nêu công thức lấy mẫu con |
| Hình 10 | drebin | AUT(F1,48m) huấn luyện lại hằng tháng | 0.7939 | 0.79 | 0.0039 | khop | exp07-drebin-incremental.json |  |
| Hình 11 | drebin | AUT(F1,48m) @ 0%/tháng | 0.4962 | 0.496 | 0.0002 | khop | fig11-drebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | drebin | AUT(F1,48m) @ 1%/tháng | 0.6217 | 0.632 | -0.0103 | khop | fig11-drebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | drebin | AUT(F1,48m) @ 5%/tháng | 0.6903 | 0.698 | -0.0077 | khop | fig11-drebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | drebin | AUT(F1,48m) @ 10%/tháng | 0.7043 | 0.705 | -0.0007 | khop | fig11-drebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | drebin | AUT(F1,48m) @ 25%/tháng | 0.7662 | 0.763 | 0.0032 | khop | fig11-drebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 10 | deepdrebin | AUT(F1,48m) huấn luyện lại hằng tháng | 0.8323 | 0.82 | 0.0123 | khop | exp07-deepdrebin-incremental.json |  |
| Hình 11 | deepdrebin | AUT(F1,48m) @ 0%/tháng | 0.4922 | 0.489 | 0.0032 | khop | fig11-deepdrebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | deepdrebin | AUT(F1,48m) @ 1%/tháng | 0.6646 | 0.651 | 0.0136 | khop | fig11-deepdrebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | deepdrebin | AUT(F1,48m) @ 5%/tháng | 0.7412 | 0.713 | 0.0282 | khop | fig11-deepdrebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | deepdrebin | AUT(F1,48m) @ 10%/tháng | 0.7472 | 0.753 | -0.0058 | khop | fig11-deepdrebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 11 | deepdrebin | AUT(F1,48m) @ 25%/tháng | 0.8296 | 0.793 | 0.0366 | khop | fig11-deepdrebin.csv | số bài báo lấy từ Bảng 4 (hình không in số) |
| Hình 12 | drebin | AUT(F1) phần giữ lại @ từ chối 5% | 0.4987 |  |  | khong_so | fig12-drebin-sweep.csv | P2 không công bố ngưỡng; ta dùng phân vị |
| Hình 12 | drebin | AUT(F1) phần giữ lại @ từ chối 10% | 0.5329 |  |  | khong_so | fig12-drebin-sweep.csv | P2 không công bố ngưỡng; ta dùng phân vị |
| Hình 12 | drebin | AUT(F1) phần giữ lại @ từ chối 20% | 0.5502 |  |  | khong_so | fig12-drebin-sweep.csv | P2 không công bố ngưỡng; ta dùng phân vị |
| Hình 12 | drebin | AUT(F1) phần giữ lại @ từ chối 30% | 0.526 |  |  | khong_so | fig12-drebin-sweep.csv | P2 không công bố ngưỡng; ta dùng phân vị |
| Hình 12 | deepdrebin | AUT(F1) phần giữ lại |  |  |  | thieu | — | cần NCM từ SoftMax; P2 không nêu công thức |
| Hình 13 | drebin | AUT_cml(F1,48m) | 0.596 |  |  | khong_so | fig13-cumulative.csv | ước lượng điểm 0.4962; PHÁT HIỆN 8: hàm này bị comment trong mã gốc |
| Hình 13 | deepdrebin | AUT_cml(F1,48m) | 0.5878 |  |  | khong_so | fig13-cumulative.csv | ước lượng điểm 0.4922; PHÁT HIỆN 8: hàm này bị comment trong mã gốc |
| Bảng 1 | drebin | ô khớp — 10fold | 4/4 | 4/4 |  | khop | table1-drebin.csv |  |
| Bảng 1 | drebin | ô khớp — inconsistent_gw_mw | 3/4 | 4/4 |  | lech | table1-drebin.csv |  |
| Bảng 1 | drebin | ô khớp — temporally_consistent | 4/4 | 4/4 |  | khop | table1-drebin.csv |  |
| Bảng 1 | drebin | ô khớp — temporally_inconsistent | 2/4 | 4/4 |  | lech | table1-drebin.csv |  |
| Bảng 1 | drebin | ô khớp — TỔNG | 13/16 | 16/16 |  | lech | table1-drebin.csv | ô Ts90/Tr90 temporally_inconsistent: PHÁT HIỆN 3, nhiều khả năng lỗi in trong bài |
| Bảng 1 | deepdrebin | ô khớp — 10fold | 3/4 | 4/4 |  | lech | table1-deepdrebin.csv |  |
| Bảng 1 | deepdrebin | ô khớp — inconsistent_gw_mw | 2/4 | 4/4 |  | lech | table1-deepdrebin.csv |  |
| Bảng 1 | deepdrebin | ô khớp — temporally_consistent | 2/4 | 4/4 |  | lech | table1-deepdrebin.csv |  |
| Bảng 1 | deepdrebin | ô khớp — temporally_inconsistent | 1/4 | 4/4 |  | lech | table1-deepdrebin.csv |  |
| Bảng 1 | deepdrebin | ô khớp — TỔNG | 8/16 | 16/16 |  | lech | table1-deepdrebin.csv | ô Ts90/Tr90 temporally_inconsistent: PHÁT HIỆN 3, nhiều khả năng lỗi in trong bài |
| Bảng 4 | drebin | No update — AUT(F1,48m) @ φ=σ̂ | 0.4962 | 0.496 | 0.0002 | khop | exp01-drebin-top10000.json |  |
| Bảng 4 | drebin | No update — AUT(F1,24m) @ φ=σ̂ | 0.6087 | 0.609 | -0.0003 | khop | exp01-drebin-top10000.json |  |
| Bảng 4 | deepdrebin | No update — AUT(F1,48m) @ φ=σ̂ | 0.4922 | 0.489 | 0.0032 | khop | exp01-deepdrebin-top10000.json |  |
| Bảng 4 | deepdrebin | No update — AUT(F1,24m) @ φ=σ̂ | 0.6101 | 0.636 | -0.0259 | khop | exp01-deepdrebin-top10000.json |  |
| Bảng 4 | drebin | No update — AUT(F1,48m) @ φ=φ*_F1 | 0.5033 | 0.505 | -0.0017 | khop | exp11-drebin-phistar-noupdate.json |  |
| Bảng 4 | drebin | No update — AUT(F1,24m) @ φ=φ*_F1 | 0.6184 | 0.645 | -0.0266 | khop | exp11-drebin-phistar-noupdate.json |  |
| Bảng 4 | deepdrebin | No update — AUT(F1,48m) @ φ=φ*_F1 |  | 0.534 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | No update — AUT(F1,24m) @ φ=φ*_F1 |  | 0.667 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | AL: 1% — AUT(F1,48m) @ φ=σ̂ | 0.6217 | 0.632 | -0.0103 | khop | exp07-drebin-al1.json |  |
| Bảng 4 | drebin | AL: 1% — AUT(F1,24m) @ φ=σ̂ | 0.7138 | 0.723 | -0.0092 | khop | exp07-drebin-al1.json |  |
| Bảng 4 | deepdrebin | AL: 1% — AUT(F1,48m) @ φ=σ̂ | 0.6646 | 0.651 | 0.0136 | khop | exp07-deepdrebin-al1.json |  |
| Bảng 4 | deepdrebin | AL: 1% — AUT(F1,24m) @ φ=σ̂ | 0.7345 | 0.66 | 0.0745 | lech | exp07-deepdrebin-al1.json |  |
| Bảng 4 | drebin | AL: 1% — AUT(F1,48m) @ φ=φ*_F1 | 0.6814 | 0.655 | 0.0264 | khop | exp11-drebin-phistar-al1.json |  |
| Bảng 4 | drebin | AL: 1% — AUT(F1,24m) @ φ=φ*_F1 | 0.7646 | 0.74 | 0.0246 | khop | exp11-drebin-phistar-al1.json |  |
| Bảng 4 | deepdrebin | AL: 1% — AUT(F1,48m) @ φ=φ*_F1 |  | 0.657 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | AL: 1% — AUT(F1,24m) @ φ=φ*_F1 |  | 0.686 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | AL: 1% — Lc(48m) số nhãn | 1984 | 1993 | -9.0 | lech | exp07-drebin-al1.json | PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, vốn không có kỳ sau để dùng |
| Bảng 4 | drebin | AL: 5% — AUT(F1,48m) @ φ=σ̂ | 0.6903 | 0.698 | -0.0077 | khop | exp07-drebin-al5.json |  |
| Bảng 4 | drebin | AL: 5% — AUT(F1,24m) @ φ=σ̂ | 0.7769 | 0.778 | -0.0011 | khop | exp07-drebin-al5.json |  |
| Bảng 4 | deepdrebin | AL: 5% — AUT(F1,48m) @ φ=σ̂ | 0.7412 | 0.713 | 0.0282 | khop | exp07-deepdrebin-al5.json |  |
| Bảng 4 | deepdrebin | AL: 5% — AUT(F1,24m) @ φ=σ̂ | 0.8072 | 0.709 | 0.0982 | lech | exp07-deepdrebin-al5.json |  |
| Bảng 4 | drebin | AL: 5% — AUT(F1,48m) @ φ=φ*_F1 | 0.7185 | 0.722 | -0.0035 | khop | exp11-drebin-phistar-al5.json |  |
| Bảng 4 | drebin | AL: 5% — AUT(F1,24m) @ φ=φ*_F1 | 0.8074 | 0.8 | 0.0074 | khop | exp11-drebin-phistar-al5.json |  |
| Bảng 4 | deepdrebin | AL: 5% — AUT(F1,48m) @ φ=φ*_F1 |  | 0.735 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | AL: 5% — AUT(F1,24m) @ φ=φ*_F1 |  | 0.735 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | AL: 5% — Lc(48m) số nhãn | 10007 | 10052 | -45.0 | lech | exp07-drebin-al5.json | PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, vốn không có kỳ sau để dùng |
| Bảng 4 | drebin | AL: 10% — AUT(F1,48m) @ φ=σ̂ | 0.7043 | 0.705 | -0.0007 | khop | exp07-drebin-al10.json |  |
| Bảng 4 | drebin | AL: 10% — AUT(F1,24m) @ φ=σ̂ | 0.808 | 0.808 | 0.0 | khop | exp07-drebin-al10.json |  |
| Bảng 4 | deepdrebin | AL: 10% — AUT(F1,48m) @ φ=σ̂ | 0.7472 | 0.753 | -0.0058 | khop | exp07-deepdrebin-al10.json |  |
| Bảng 4 | deepdrebin | AL: 10% — AUT(F1,24m) @ φ=σ̂ | 0.8143 | 0.757 | 0.0573 | lech | exp07-deepdrebin-al10.json |  |
| Bảng 4 | drebin | AL: 10% — AUT(F1,48m) @ φ=φ*_F1 | 0.7331 | 0.738 | -0.0049 | khop | exp11-drebin-phistar-al10.json |  |
| Bảng 4 | drebin | AL: 10% — AUT(F1,24m) @ φ=φ*_F1 | 0.8169 | 0.815 | 0.0019 | khop | exp11-drebin-phistar-al10.json |  |
| Bảng 4 | deepdrebin | AL: 10% — AUT(F1,48m) @ φ=φ*_F1 |  | 0.764 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | AL: 10% — AUT(F1,24m) @ φ=φ*_F1 |  | 0.761 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | AL: 10% — Lc(48m) số nhãn | 20037 | 20127 | -90.0 | lech | exp07-drebin-al10.json | PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, vốn không có kỳ sau để dùng |
| Bảng 4 | drebin | AL: 25% — AUT(F1,48m) @ φ=σ̂ | 0.7662 | 0.763 | 0.0032 | khop | exp07-drebin-al25.json |  |
| Bảng 4 | drebin | AL: 25% — AUT(F1,24m) @ φ=σ̂ | 0.8081 | 0.809 | -0.0009 | khop | exp07-drebin-al25.json |  |
| Bảng 4 | deepdrebin | AL: 25% — AUT(F1,48m) @ φ=σ̂ | 0.8296 | 0.793 | 0.0366 | khop | exp07-deepdrebin-al25.json |  |
| Bảng 4 | deepdrebin | AL: 25% — AUT(F1,24m) @ φ=σ̂ | 0.8313 | 0.775 | 0.0563 | lech | exp07-deepdrebin-al25.json |  |
| Bảng 4 | drebin | AL: 25% — AUT(F1,48m) @ φ=φ*_F1 | 0.75 | 0.789 | -0.039 | khop | exp11-drebin-phistar-al25.json |  |
| Bảng 4 | drebin | AL: 25% — AUT(F1,24m) @ φ=φ*_F1 | 0.8289 | 0.814 | 0.0149 | khop | exp11-drebin-phistar-al25.json |  |
| Bảng 4 | deepdrebin | AL: 25% — AUT(F1,48m) @ φ=φ*_F1 |  | 0.801 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | AL: 25% — AUT(F1,24m) @ φ=φ*_F1 |  | 0.791 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | AL: 25% — Lc(48m) số nhãn | 50129 | 50355 | -226.0 | lech | exp07-drebin-al25.json | PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, vốn không có kỳ sau để dùng |
| Bảng 4 | drebin | Inc. retrain — AUT(F1,48m) @ φ=σ̂ | 0.7939 | 0.794 | -0.0001 | khop | exp07-drebin-incremental.json |  |
| Bảng 4 | drebin | Inc. retrain — AUT(F1,24m) @ φ=σ̂ | 0.8081 | 0.808 | 0.0001 | khop | exp07-drebin-incremental.json |  |
| Bảng 4 | deepdrebin | Inc. retrain — AUT(F1,48m) @ φ=σ̂ | 0.8323 | 0.819 | 0.0133 | khop | exp07-deepdrebin-incremental.json |  |
| Bảng 4 | deepdrebin | Inc. retrain — AUT(F1,24m) @ φ=σ̂ | 0.8288 | 0.812 | 0.0168 | khop | exp07-deepdrebin-incremental.json |  |
| Bảng 4 | drebin | Inc. retrain — AUT(F1,48m) @ φ=φ*_F1 | 0.8155 | 0.802 | 0.0135 | khop | exp11-drebin-phistar-incremental.json |  |
| Bảng 4 | drebin | Inc. retrain — AUT(F1,24m) @ φ=φ*_F1 | 0.8235 | 0.81 | 0.0135 | khop | exp11-drebin-phistar-incremental.json |  |
| Bảng 4 | deepdrebin | Inc. retrain — AUT(F1,48m) @ φ=φ*_F1 |  | 0.838 |  | thieu | — | chưa chạy |
| Bảng 4 | deepdrebin | Inc. retrain — AUT(F1,24m) @ φ=φ*_F1 |  | 0.834 |  | thieu | — | chưa chạy |
| Bảng 4 | drebin | Inc. retrain — Lc(48m) số nhãn | 200585 | 201490 | -905.0 | lech | exp07-drebin-incremental.json | PHÁT HIỆN 11: bài tính cả nhãn của kỳ 48, vốn không có kỳ sau để dùng |
| Bảng 4 | drebin | Rejection (sigma) — baseline không-từ-chối AUT(F1,48m) | 0.4962 | 0.496 | 0.0002 | khop | table4-rejection-drebin-sigma.csv | mốc để biết dòng Rejection có so được hay không |
| Bảng 4 | drebin | Rejection (sigma) — AUT(F1,48m) @ Qc=29,391 | 0.575 | 0.537 | 0.038 | khop | table4-rejection-drebin-sigma.csv | nội suy tuyến tính theo Qc |
| Bảng 4 | drebin | Rejection (sigma) — AUT(F1,24m) @ Qc=29,391 | 0.7571 | 0.658 | 0.0991 | lech | table4-rejection-drebin-sigma.csv | nội suy tuyến tính theo Qc |
| Bảng 4 | drebin | Rejection (phistar) — baseline không-từ-chối AUT(F1,48m) | 0.5033 | 0.505 | -0.0017 | khop | table4-rejection-drebin-phistar.csv | mốc để biết dòng Rejection có so được hay không |
| Bảng 4 | drebin | Rejection (phistar) — AUT(F1,48m) @ Qc=10,891 | 0.5319 | 0.558 | -0.0261 | khop | table4-rejection-drebin-phistar.csv | nội suy tuyến tính theo Qc |
| Bảng 4 | drebin | Rejection (phistar) — AUT(F1,24m) @ Qc=10,891 | 0.6537 | 0.717 | -0.0633 | lech | table4-rejection-drebin-phistar.csv | nội suy tuyến tính theo Qc |
| Bảng 4 | drebin | ΔAUT khi chuyển σ̂→φ* ở dòng Rejection (Qc −63%) | -0.0431 | 0.021 | -0.0641 | lech | table4-rejection-drebin-{sigma,phistar}.csv | PHÁT HIỆN 13: bài nói φ* cách ly ít hơn 2/3 mà VẪN tốt hơn (+0,021); ta đo được KÉM hơn |
| Bảng 4 | deepdrebin | Rejection (sigma) — AUT/Qc |  | 35127 |  | thieu | — | cần NCM từ SoftMax; P2 không nêu công thức |
| Bảng 4 | deepdrebin | Rejection (phistar) — AUT/Qc |  | 19695 |  | thieu | — | cần NCM từ SoftMax; P2 không nêu công thức |
| Hình 14 | drebin | AUT(F1,48m) — dex | 0.4962 |  |  | khong_so | exp10-drebin-compare.csv | trục dex_date (lựa chọn của P2); train 57,740 mẫu, mw 9.9% |
| Hình 14 | drebin | AUT(F1,48m) — vts | 0.3429 |  |  | khong_so | exp10-drebin-compare.csv | trục vt_scan_date (thời điểm quan sát); train 38,979 mẫu, mw 9.8% |
| Hình 14 | drebin | AUT(F1,48m) — dexctl | 0.405 |  |  | khong_so | exp10-drebin-compare.csv | trục dex_date, train hạ mẫu khớp vts; train 38,925 mẫu, mw 9.9% |
| Hình 14 | drebin | ΔAUT tổng (dex -> vts) | -0.1533 |  |  | khong_so | exp10-drebin-compare.csv | cả hai trục đều THOẢ C1 |
| Hình 14 | drebin | ΔAUT do cỡ tập train | -0.0912 |  |  | khong_so | exp10-drebin-compare.csv | 59.5% tổng lệch |
| Hình 14 | drebin | ΔAUT do RIÊNG trục thời gian | -0.0621 |  |  | khong_so | exp10-drebin-compare.csv | 40.5% tổng lệch; đã khử cỡ train và tỉ lệ mw. PHÁT HIỆN 10: C1 không xác định duy nhất một phép chia |

## Lệnh tái sinh

- `experiments/fig01_dataset_overview.py`
- `experiments/fig03_05_spatial_bias.py --model deepdrebin`
- `experiments/fig03_05_spatial_bias.py --model drebin`
- `experiments/fig04_motivating.py`
- `experiments/fig06_decay_and_tau.py --model deepdrebin --top-k 10000`
- `experiments/fig06_decay_and_tau.py --model drebin --top-k 10000`
- `experiments/fig06_decay_and_tau.py --top-k {10000|none}`
- `experiments/fig07_algorithm1.py --model deepdrebin --part tune table3 fig7`
- `experiments/fig07_algorithm1.py --model drebin --part tune table3 fig7`
- `experiments/fig10_11_delay.py (φ=σ̂)`
- `experiments/fig10_11_delay.py --model deepdrebin`
- `experiments/fig10_11_delay.py --model drebin`
- `experiments/fig12_rejection.py --model drebin`
- `experiments/fig13_cumulative.py`
- `experiments/probe_timestamp_axis.py --part probe runs`
- `experiments/tab01_bias_settings.py --model deepdrebin`
- `experiments/tab01_bias_settings.py --model drebin`
- `experiments/tab04_costs.py --model deepdrebin (φ=φ*_F1)`
- `experiments/tab04_costs.py --model drebin (φ=φ*_F1)`
- `experiments/tab04_costs.py --part rejection --model drebin`
