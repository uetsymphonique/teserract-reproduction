# Tái lập TESSERACT (Extended Version)

Mã nguồn và dữ liệu để dựng lại thực nghiệm của **P2** —
*TESSERACT: Eliminating Experimental Bias in Malware Classification across Space
and Time (Extended Version)*, arXiv:2402.01359v2.

## Chạy nhanh

```bash
source activate.sh                                  # hoặc: conda activate ./.venv
python experiments/exp01_decay_and_tau.py           # Drebin, toàn bộ đặc trưng
python experiments/exp01_decay_and_tau.py --top-k 10000
python experiments/exp01_decay_and_tau.py --model deepdrebin
```

Lần chạy đầu sẽ dựng cache từ 1,68 GB JSON (vài phút). Các lần sau nạp trong vài giây.

## Bố cục

```
codespace/
├── data/                  dữ liệu của P2 (xem NOTES.md)
│   ├── android-259k/        259.230 app, đặc trưng Drebin
│   └── ember/               EMBER 2017v2 + 2018 (§5.1)
├── src/
│   ├── p2/                  ◄ mã của ta
│   │   ├── config.py          đường dẫn, siêu tham số, lưới thực nghiệm
│   │   ├── reference.py       MỌI con số bài báo công bố (P3 -> reference_p3.py)
│   │   ├── theme.py           màu/mực dùng chung cho hình
│   │   ├── cli.py             bốn cờ dòng lệnh lặp lại ở nhiều script
│   │   ├── io.py              đọc/ghi kết quả — GỘP thay vì ghi đè
│   │   ├── datasets/          nạp dữ liệu có cache (base.py = hợp đồng chung)
│   │   ├── models.py          Drebin SVM, DeepDrebin
│   │   ├── features.py        chọn top-10k đặc trưng (§2.4)
│   │   ├── experiment.py      bộ chạy + lưu kết quả
│   │   ├── plotting.py        khung hình + lưu
│   │   ├── reporting.py       đối chiếu tự động với bài báo
│   │   └── ledger.py          sổ cái: mọi hiện vật của P2 vs số của ta
│   ├── tesseract/           ◄ thư viện gốc S2Lab (nguyên trạng)
│   ├── transcend/           ◄ nguyên trạng
│   ├── ember/               ◄ nguyên trạng
│   └── VENDOR.md              xuất xứ + sửa đổi duy nhất
├── experiments/           script, mỗi file một hình/bảng của bài báo
├── cache/                 sản phẩm trung gian (sinh lại được, xoá thoải mái)
├── results/               kết quả .json của từng lần chạy
└── tests/
```

## Nguyên tắc tổ chức

Bốn quy tắc, đặt ra để tránh đúng những vấn đề của các repo gốc:

1. **Không hard-code đường dẫn trong script.** Tất cả nằm ở `p2/config.py`.
2. **Không sửa mã của tác giả.** `src/tesseract`, `src/transcend`, `src/ember`
   giữ nguyên trạng (một ngoại lệ 3 dòng, ghi rõ ở `src/VENDOR.md`). Muốn đổi
   hành vi thì viết ở `p2/`. Nhờ vậy con số sinh ra còn so được với bài báo.
3. **Mọi lần chạy đều tự đối chiếu.** `p2/reporting.py` so kết quả với
   `reference.PAPER_TABLE2`. "Tái lập" không phải là chạy ra một con số bất kỳ.
4. **Mọi lần chạy đều truy nguyên được.** `results/*.json` lưu cả cấu hình lẫn
   phiên bản thư viện.
5. **Không script nào được xoá kết quả của script khác.** Ghi bảng qua
   `p2.io.write_csv(..., keys=[...])`; có khoá thì dòng cũ không trùng khoá
   được giữ lại. Quy tắc này ra đời sau ba lần mất dữ liệu thật (xem NOTES.md).

## Giới hạn đã biết

| Hạng mục | Tình trạng |
|---|---|
| Android 259K — Hình 6, Bảng 2 | tái lập được: 31/31 ô khớp ±0,02 (**phải bật `--top-k 10000`**, xem NOTES.md) |
| Chọn đặc trưng top-10k (§2.4) | tái lập được |
| EMBER §5.1 | chỉ tái lập **xu hướng** — P2 không công bố công thức hạ mẫu |
| Hidost §5.2 | **không** — tập dữ liệu không lấy được công khai |
| DeepDrebin | Keras thay vì PyTorch; kiến trúc giống, khởi tạo khác |

Chi tiết ở `NOTES.md`.
