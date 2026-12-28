# Tái lập TESSERACT (Extended Version)

Mã nguồn và dữ liệu để dựng lại thực nghiệm của **P2** —
*TESSERACT: Eliminating Experimental Bias in Malware Classification across Space
and Time (Extended Version)*, arXiv:2402.01359v2.

## Chạy nhanh

```bash
source activate.sh                                  # hoặc: conda activate ./.venv
python experiments/fig06_decay_and_tau.py --top-k 10000   # Drebin, §2.4
python experiments/fig06_decay_and_tau.py                 # toàn bộ đặc trưng
python experiments/fig06_decay_and_tau.py --model deepdrebin
```

Lần chạy đầu sẽ dựng cache từ 1,68 GB JSON (vài phút). Các lần sau nạp trong vài giây.

## Bố cục

Mã trong dự án có **ba loại**, và chúng không được ở chung:

| | ở đâu | trên đường import? |
|---|---|---|
| mã của ta | `src/tesseract_repro/` | có |
| mã đi mượn, **có** chạy | `src/vendor/` | có |
| mã đi mượn, **không** chạy | `vendor-reference/` | **không** |

Loại thứ ba để ngoài `src/` là chủ ý: nó là vật chứng cho lập luận về khả
năng tái lập, không phải phụ thuộc. Để chung sẽ khiến nó import được, và một
gói không bao giờ chạy mà lại sẵn sàng để import là cái bẫy.
`tests/test_vendor_boundary.py` cưỡng chế ranh giới này.
Tên import của mã mượn giữ nguyên (`from tesseract import metrics`) vì
`tesseract` tự import nội bộ bằng đường tuyệt đối — đổi tên gói sẽ phải sửa
mã của tác giả, trái nguyên tắc số 2.

Trong `tesseract_repro/`, thư viện chia **bốn tầng**, chỉ được phụ thuộc xuống dưới. Quy
tắc này do `tests/test_layering.py` cưỡng chế bằng AST, không phải quy ước
suông.

```
codespace/
├── data/                  dữ liệu của P2 (xem NOTES.md)
│   ├── android-259k/        259.230 app, đặc trưng Drebin
│   └── ember/               EMBER 2017v2 + 2018 (§5.1)
├── src/
│   ├── tesseract_repro/                  ◄ mã của ta, bốn tầng
│   │   ├── settings.py        tầng 0 — Settings: cấu hình TRUYỀN ĐƯỢC
│   │   ├── paper/             tầng 0 — những gì BÀI BÁO công bố (dữ liệu thuần)
│   │   │   ├── reference.py     mọi con số P2 in ra
│   │   │   └── grids.py         lưới quét của từng hình/bảng
│   │   ├── core/              tầng 1 — hạ tầng
│   │   │   ├── config.py        lớp tương thích CŨ — mã mới đừng dùng
│   │   │   ├── io.py            đọc/ghi kết quả (GỘP thay vì ghi đè)
│   │   │   │                    + result_path(): nơi duy nhất biết results/
│   │   │   ├── cli.py           cờ dòng lệnh dùng chung cho MỌI script
│   │   │   ├── theme.py         màu/mực dùng chung cho hình
│   │   │   └── plotting.py      khung hình + lưu
│   │   ├── ml/                tầng 2 — nghiệp vụ
│   │   │   ├── datasets/        nạp dữ liệu có cache (base.py = hợp đồng chung)
│   │   │   ├── models.py        Drebin SVM, DeepDrebin
│   │   │   ├── features.py      chọn top-10k đặc trưng (§2.4)
│   │   │   ├── sampling.py      hạ mẫu theo tỉ lệ malware
│   │   │   ├── experiment.py    bộ chạy + lưu kết quả
│   │   │   ├── tuning.py        Thuật toán 1 (§4.3)
│   │   │   └── conformal.py     ICE/CCE cho TRANSCENDENT
│   │   └── report/            tầng 3 — đối chiếu
│   │       ├── reporting.py     so kết quả với bài báo
│   │       └── traceability/    traceability matrix: row / collectors / inventory / engine
│   └── vendor/              ◄ mã ĐI MƯỢN **có chạy** — gốc nguồn thứ hai
│       ├── tesseract/         thư viện gốc S2Lab; 25 chỗ import, KHÔNG bỏ được
│       ├── ember/             dùng ở ml/datasets/ember.py (Hình 8/9 còn tắc)
│       └── VENDOR.md            xuất xứ, sửa đổi duy nhất, module nào được dùng
├── experiments/           tên script = hiện vật nó dựng, không phải thứ tự viết
│   ├── fig01_dataset_overview.py    Hình 1
│   ├── fig03_05_spatial_bias.py     Hình 3 + Hình 5
│   ├── fig04_motivating.py          Hình 4
│   ├── fig06_decay_and_tau.py       Hình 6 + Bảng 2
│   ├── fig07_algorithm1.py          Hình 7 + Bảng 3
│   ├── fig10_11_delay.py            Hình 10 + Hình 11
│   ├── fig12_rejection.py           Hình 12
│   ├── fig13_cumulative.py          Hình 13
│   ├── tab01_bias_settings.py       Bảng 1
│   ├── tab04_costs.py               Bảng 4
│   ├── probe_timestamp_axis.py      phản biện C1 — KHÔNG phải hiện vật của P2
│   └── make_traceability.py         dựng traceability matrix
├── vendor-reference/      mã bên thứ ba giữ để THAM KHẢO — NGOÀI đường import
│   └── transcend/           không ai import; vật chứng cho os.urandom
├── cache/                 sản phẩm trung gian (sinh lại được, xoá thoải mái)
├── results/               CÓ theo dõi trong git
│   ├── TRACEABILITY.csv           chỉ mục — mở results/ là thấy đầu tiên
│   ├── TRACEABILITY.md
│   ├── runs/      54 JSON   một file = một lượt experiment.run(): bằng chứng thô
│   ├── tables/    38 CSV    bảng số để đối chiếu với bài báo
│   └── figures/   17 PNG
└── tests/                 pipeline · layering · provenance · vendor_boundary
                           · script_conventions · results_layout
```

`results/` gom theo **loại file**, không gom theo hình/bảng của bài báo. Cách
kia (`figure06/`, `table03/`…) đọc đẹp hơn nhưng không trụ được: riêng
`exp01-drebin-top10000` nuôi Hình 2, Hình 6, Bảng 2, đường 0 % của Hình 11,
Hình 13 *và* đường cơ sở của Hình 12 — gom theo hiện vật thì phải nhân sáu
bản hoặc chọn một chỗ tuỳ tiện.

Quy tắc nằm gọn trong `io._BUCKETS` và được `tests/test_results_layout.py`
cưỡng chế. Traceability matrix lưu **tên file trần** chứ không lưu đường dẫn,
nên đổi bố cục chỉ sửa một hàm; 200 dòng `source`/`command` không phải viết lại.

Ba quy ước của `experiments/` được **test cưỡng chế**
(`tests/test_script_conventions.py`), không phải nhắc nhau giữ:

| quy ước | vì sao | rào chắn |
|---|---|---|
| không script nào gọi `argparse.ArgumentParser` — cờ chung đến từ `cli.standard_parser` | `--top-k` từng mang hai nghĩa ở hai script | `test_script_builds_its_parser_through_cli` |
| không script nào import `core.config` | `config` chụp đường dẫn **lúc import**, nên `set_defaults()` vô hiệu | `test_script_does_not_use_the_compat_config_module` |
| không script nào tự ghép `results/…` | quy tắc đặt tên từng bị chép tay ở 20 chỗ (gốc của Lỗi 3) | `test_script_does_not_hand_build_a_results_path` |

Tên **file kết quả** vẫn mang tiền tố `exp01-`, `exp07-`, `exp11-`. Đó là mã
định danh lần chạy, **cố ý** không đi theo tên script: nó nằm cả trong tên file
lẫn trong trường `run.name` bên trong JSON, nên buộc nó vào tên file nguồn sẽ
khiến mỗi lần đổi tên script phải viết lại 44 file kết quả.
`tests/test_provenance.py` ghi lại và canh giữ quyết định này.

## Vẽ lại hình mà không tính lại

`fig03_05_spatial_bias.py` và `fig12_rejection.py` nhận cờ `--replot`: dựng lại
PNG từ CSV đã ghi, không nạp dữ liệu và không huấn luyện lại. Dùng nó cho mọi
thay đổi thuần hình thức (nhãn, màu, chú giải) — tính lại chỉ để sửa một cái
nhãn là cách nhanh nhất để hình và số đến từ hai lần chạy khác nhau.

## Ngôn ngữ

Chú thích, docstring và log message **trong mã** viết bằng tiếng Anh. Tài liệu
phân tích (`README.md`, `NOTES.md`, `src/vendor/VENDOR.md`,
`vendor-reference/README.md`) viết bằng tiếng Việt.

Ký hiệu của bài báo — `σ̂`, `φ*_F1`, `τ`, `E_max` — giữ nguyên ở cả hai nơi,
kể cả trong các file `results/`, vì chúng là khoá đối chiếu với Bảng 3/Bảng 4.

## Giới hạn đã biết

| Hạng mục | Tình trạng |
|---|---|
| Android 259K — Hình 6, Bảng 2 | tái lập được: 31/31 ô khớp ±0,02 (**phải bật `--top-k 10000`**, xem NOTES.md) |
| Chọn đặc trưng top-10k (§2.4) | tái lập được |
| EMBER §5.1 | chỉ tái lập **xu hướng** — P2 không công bố công thức hạ mẫu |
| Hidost §5.2 | **không** — tập dữ liệu không lấy được công khai |
| DeepDrebin | Keras thay vì PyTorch; kiến trúc giống, khởi tạo khác |

Chi tiết ở `NOTES.md`.
