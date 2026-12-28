# Môi trường tái lập thực nghiệm TESSERACT (P1 / P2 / P3) + EMBER

Tạo ngày 2026-12-18. Máy: Linux, 96 cores, GPU **Tesla T4 15 GB**, `/dis` còn ~1.3 TB.

## Kích hoạt

```bash
conda activate /dis/soc/minhtq/workspace/tesseract/codespace/.venv
# hoặc:  source /dis/soc/minhtq/workspace/tesseract/codespace/activate.sh
```
Notebook: chọn kernel **"Python 3.12 (tesseract)"**.

## Dữ liệu của P2 (đã gom vào `codespace/data/`, 2026-12-19)

P2 chỉ dùng **hai** tập dữ liệu. Đã `mv` từ `midterm-project/` sang đây (cùng
filesystem nên là thao tác đổi tên, tức thời và đảo ngược được).

```
codespace/data/
├── android-259k/                    1.87 GB  <- transcendent-features/
│   ├── extended-features-X.json     1.68 GB    đặc trưng Drebin
│   ├── extended-features-y.json     1.0 MB     nhãn
│   └── extended-features-meta.json  187 MB     dex_date, markets, vt_detection…
└── ember/                           24.4 GB  <- ember-dataset/
    ├── 2017v2/   train_features_0..5.jsonl, test_features.jsonl
    └── 2018/     train_features_0..5.jsonl, test_features.jsonl,
                  ember_model_2018.txt  (LightGBM tiền huấn luyện của tác giả EMBER)
```

### Archive gốc đã xoá (2026-12-19)

Hai file `.tar.bz2` (3,21 GB) đã xoá **sau khi** đối chiếu danh sách file bên trong
archive với bản đã giải nén: 7/7 và 8/8 file, tên + kích thước trùng khít.

Chúng **không** nằm trong git nào — muốn lấy lại phải tải lại:

```bash
curl -O https://ember.elastic.co/ember_dataset_2017_2.tar.bz2   # 1,751,237,573 B
curl -O https://ember.elastic.co/ember_dataset_2018_2.tar.bz2   # 1,696,539,273 B
```
SHA-256 chính thức (đã verify lúc tải lần đầu):
```
60142493c44c11bc3fef292b216a293841283d86ff58384b5dc2d88194c87a6d  ember_dataset_2017_2.tar.bz2
b6052eb8d350a49a8d5a5396fbe7d16cf42848b86ff969b77464434cf2997812  ember_dataset_2018_2.tar.bz2
```

Bốn archive trong `android_malware_detectors/examples/data/` (206 MB) cũng đã xoá,
nhưng chúng **được git theo dõi** nên khôi phục offline tức thì:
`cd android_malware_detectors && git checkout -- examples/data`.

Đã kiểm chứng sau khi chuyển: `extended-features-y.json` có **259,230 mẫu /
26,387 malware** — khớp đúng con số P2 công bố. Tổng byte trước/sau khớp tuyệt đối.

**Hai chỗ đã làm phẳng** so với bản tải về:
* `transcendent-features/extended-features-X.json/extended-features-X.json`
  (thư mục trùng tên lồng file) → bỏ một tầng.
* `ember-dataset/ember2018/ember2018/` → bỏ một tầng.

### Vì sao chỉ hai tập này

Đã tra lại chính văn bản P2: tập Android duy nhất là **259,230** mẫu; không có
chỗ nào chạy lại 129,728 mẫu của P1. MaMaDroid chỉ được **nhắc tới** khi bàn về
kết luận cũ của P1, không chạy lại. Hidost (§5.2) thì không lấy được.

Những thứ **cố tình để lại** ở `midterm-project/` vì không thuộc P2:

| Thư mục | Thuộc về | Lý do |
|---|---|---|
| `drebin-features/` (729 MB) | P1 | tập 129,728 của USENIX'19 |
| `mamadroid-features/` (2.1 GB) | P1 | P2 đã bỏ MaMaDroid |
| `hypercube/` (13 GB) | P3 | HYPERCUBE |
| `android_malware_detectors/` (12 GB) | P3 | gồm dữ liệu mẫu vừa giải nén |
| `APIGraph/` (105 MB) | P3 | tập D_A |
| `transcend-features/` (73 MB) | Transcend gốc | không phải dữ liệu của P2 |
| `dmbok-kb/`, `*.pdf`, `*.md` | môn học | tài liệu |

Các **repo mã nguồn** (`tesseract-ml-release`, `transcendent-release`,
`ember-code`, …) vẫn nằm nguyên ở `midterm-project/` — `.pth` và các bản cài
`-e` trỏ vào đó, nên **không được di chuyển** chúng nếu không cài lại env.

## Mã nguồn (2026-12-19)

Đã chép ba thư viện gốc vào `src/` để `codespace/` tự chứa, và viết một gói `tesseract_repro/`
sạch ở trên. Xuất xứ và sửa đổi: `src/vendor/VENDOR.md`. Bố cục và lý do: `README.md`.

**Thay đổi quan trọng với môi trường:** file `.pth` cũ (trỏ sang
`midterm-project/tesseract-ml-release` và `transcendent-release`) **đã gỡ**, và
bản `ember` cài editable từ `midterm-project/ember-code` **đã gỡ**. Thay vào đó
là một bản cài editable duy nhất của chính `codespace/`:

```bash
pip install --no-deps -e /dis/soc/minhtq/workspace/tesseract/codespace
```

Nhờ vậy `tesseract`, `transcend`, `ember`, `tesseract_repro` đều phân giải về `codespace/src/`.
Hai gói của P3 (`hypercube`, `android_malware_detectors`) **vẫn** trỏ sang
`midterm-project/` — có chủ ý, vì chúng thuộc phần mở rộng chứ không phải P2.

Kiểm thử: `cd codespace && ./.venv/bin/python -m pytest` — hiện 10/10 qua, chạy
~16 giây, không cần tới tập dữ liệu lớn (dùng `tesseract.mock`).

## Thuật toán 1 — tinh chỉnh φ (2026-12-20, exp05)

Hiện vật: Hình 7 (6 panel) + Bảng 3, cả hai mô hình.
Mã: `src/tesseract_repro/tuning.py`, `experiments/fig07_algorithm1.py`.

### Mốc xác thực mạnh nhất của cả dự án

Dòng σ̂ của Bảng 3 (không tinh chỉnh gì), Drebin:

| | ta | bài báo |
|---|---|---|
| FP (48m) | 3.203 | 3.201 |
| FN (48m) | 13.254 | 13.251 |
| AUT(F1/Pr/Rec, 48m) | 0,4962 / 0,7459 / 0,3883 | 0,50 / 0,75 / 0,39 |

Lệch 2 FP và 3 FN trên 259.230 mẫu. Mọi kết luận về nhánh Drebin đứng trên nền này.

### Vì sao KHÔNG dùng `spatial.search_optimal_train_ratio`

Hàm phát hành hiện thực bản hội nghị (P1), không phải Thuật toán 1 của P2.
Năm điểm lệch, đối chiếu từng dòng — chi tiết trong docstring `tesseract_repro/tuning.py`:

1. **Miền dò dừng ở 0,60** (`end_tr_rate=0.6` mặc định), trong khi §4.3 nói rõ
   φ chạy tới 1,0. Bảng 3 công bố φ*_Rec = 0,95 — **nằm ngoài lưới của chính
   mã nguồn đi kèm**.  → PHÁT HIỆN 5
2. **Bước "ưu tiên điểm bất định"** (§4.3) không tồn tại: `downsample_to_rate(y, …)`
   chỉ nhận mảng nhãn, không có X, không có bộ phân lớp.  → PHÁT HIỆN 6
3. Không có chọn đặc trưng top-10k.
4. RNG không gieo hạt (xem mục thiên lệch không gian).
5. `find_optimal_train_ratio` sắp xếp AUT giảm dần rồi lấy điểm hợp lệ đầu tiên
   — bỏ dòng 5 (khởi tạo φ*=σ̂) và dòng 11 ("chỉ thay nếu *tốt hơn*").

Ta cũng KHÔNG hiện thực điểm 2, và nói rõ lý do: bài không nêu lấy khoảng cách
từ bộ phân lớp nào, ở vòng nào, hay xử lý ra sao khi φ đổi làm siêu phẳng dịch.

Tối ưu của ta: một lượt lưới cho ra cả ba mục tiêu (19 lần fit thay vì 57), vì
mỗi φ chỉ cần một lần huấn luyện là có đủ tp/fp/tn/fn.

### φ* không tái lập được

7/9 tổ hợp (mục tiêu, năm) đổi φ* khi chỉ đổi hạt giống.

| Tr | mục tiêu | Drebin (seed 0/1/2) | DeepDrebin | bài báo |
|---|---|---|---|---|
| 2014 | F1 | 0,30 · 0,20 · 0,25 | 0,20 · 0,25 · 0,20 | 0,55 / **0,20** |
| 2014 | Recall | 0,80 · 0,80 · 0,75 | 0,55 · 0,80 · 0,60 | 0,95 |
| 2015 | F1 | 0,10 · 0,10 · 0,09 | 0,10 · 0,09 · 0,09 | 0,35 |
| 2016 | F1 | 0,05 · 0,35 · 0,25 | 0,10 · 0,05 · 0,10 | 0,35 |

DeepDrebin Tr=2014 **khớp bài báo** (0,20, trúng 2/3 seed) — bằng chứng hiện
thực Thuật toán 1 của ta đúng.

Nguyên nhân, đo được: nhiễu lớn hơn khoảng cách giữa hai điểm lưới tốt nhất.

| Tr | khoảng cách đỉnh 1↔2 | nhiễu (std qua 3 seed) | tỉ lệ |
|---|---|---|---|
| 2014 | 0,0030 | 0,0067 | 2,2× |
| 2015 | 0,0040 | 0,0078 | 2,0× |
| 2016 | 0,0005 | 0,0175 | **35×** |

Năm 2016: sáu φ tốt nhất trải vỏn vẹn 0,0048 AUT, từng điểm dao động tới ±0,027.
Lưới phẳng so với nhiễu — thuật toán đang tung đồng xu chứ không tối ưu.

### Hình 7: 6/6 panel bài báo nói cải thiện, ta thấy 1

| panel | mô hình | trước | sau | |
|---|---|---|---|---|
| (a) Tr2014 | Drebin | 0,4962 | 0,5230 | **+0,027** ✔ |
| (b) Tr2015 | Drebin | 0,5631 | 0,5641 | +0,001 |
| (c) Tr2016 | Drebin | 0,5730 | 0,4883 | **−0,085** |
| (d) Tr2014 | DeepDrebin | 0,4922 | 0,4275 | **−0,065** |
| (e) Tr2015 | DeepDrebin | 0,5825 | 0,5417 | −0,041 |
| (f) Tr2016 | DeepDrebin | 0,6153 | 0,6120 | −0,003 |

Panel (d) là trường hợp sạch nhất: dùng **đúng** φ=0,20 bài báo chọn, dòng σ̂
khớp (0,4922 vs 0,49), vậy mà ta đi xuống 0,065 còn họ lên 0,04.

### PHÁT HIỆN 7 — φ điều khiển hai biến, bài báo chỉ nói một

Hạ mẫu goodware để đạt φ cũng chính là vứt bỏ dữ liệu huấn luyện:

| φ | nguồn | n_train | giữ lại |
|---|---|---|---|
| 0,10 | σ̂ | 57.740 | 100% |
| 0,20 | φ*_F1 DeepDrebin (bài báo) | 28.485 | 49% |
| 0,30 | φ*_F1 Drebin của ta | 18.990 | 33% |
| **0,55** | **φ*_F1 Drebin bài báo** | **10.393** | **18%** |
| 0,95 | φ*_Rec bài báo | 6.017 | 10% |

**Bảng 3 không có cột `n_train`** — người đọc không thấy "tinh chỉnh F1" nghĩa
là ném đi 82% tập huấn luyện. Hai hiệu ứng ngược chiều bị trộn làm một, và tác
động khác nhau lên hai mô hình: SVM tuyến tính chịu được mất nửa dữ liệu, mạng
nơ-ron 10 epoch thì không. Bằng chứng: với φ=0,20 DeepDrebin của ta có **ít FP
hơn** (2.463 vs 2.681) và **nhiều FN hơn** (14.859 vs 13.447) — ngược cơ chế P2
mô tả, vì mô hình yếu đi chứ không phải dịch ngưỡng.

Cách tách hai biến: giữ nguyên n_train, hạ mẫu cả hai lớp. `downsample_to_rate`
có sẵn `fixed_size=True` làm đúng việc đó — không được dùng ở đâu cả.

### Cỡ hiệu ứng so với nhiễu

φ*_Pr của ta = 0,10, gần như chính σ̂. Ép từ 9,9% lên đúng 10,0% chỉ loại 2.012
goodware trên 52.024 (3,9%). Riêng việc đó làm AUT(Precision,48m) tụt **0,035**.
Toàn bộ lợi ích P2 công bố cho tinh chỉnh F1 là **0,01** (0,50 → 0,51).

Nhiễu lấy mẫu lớn gấp ba lần rưỡi hiệu ứng được tuyên bố.


## Ước lượng tích luỹ — Hình 13 (2026-12-20, exp06)

Mã: `tesseract_repro.reporting.cumulative()` / `aut_cml()`, `experiments/fig13_cumulative.py`.
**Không huấn luyện gì** — số đếm tích luỹ đã có sẵn trong kết quả exp01.

### PHÁT HIỆN 8 — hàm tính Hình 13 bị comment trong mã phát hành

`tesseract/metrics.py` TÍNH `tp_cumu`/`fp_cumu`/`tn_cumu`/`fn_cumu` ở mỗi kỳ
(dòng ~341), nhưng hàm biến chúng thành F1/Precision/Recall tích luỹ — tức đúng
Hình 13 — **bị comment toàn bộ từ dòng 452**. Dữ liệu có, code chết.

Ta viết lại trong `tesseract_repro/reporting.py`, cùng công thức với đoạn bị comment, kèm 3
test (kỳ đầu tiên phải trùng ước lượng điểm; lớp gw đảo vai trò tp↔tn, fp↔fn).

### Kết quả

| mô hình | AUT (điểm) | AUT_cml | chênh | F1 kỳ cuối: điểm → tích luỹ |
|---|---|---|---|---|
| Drebin | 0,4962 | 0,5960 | +0,0998 | 0,0845 → 0,4747 |
| DeepDrebin | 0,4922 | 0,5878 | +0,0956 | 0,0556 → 0,4732 |

Minh hoạ đúng điều P2 cảnh báo ở §4.2 (*"can be misleading if reported on their
own"*): tích luỹ nâng AUT lên ~0,10 và biến điểm cuối từ 0,08 thành 0,47. Nếu
một bài báo chỉ báo cáo tích luỹ mà không nói rõ, người đọc sẽ thấy một mô hình
"còn dùng được" thay vì một mô hình đã sụp.

**Lưu ý hiện thực**: phải tính lại từ số đếm tích luỹ, KHÔNG phải trung bình cộng
dồn của ước lượng điểm — hai thứ khác nhau khi cỡ mẫu các kỳ khác nhau, mà ở đây
thì có (12/2018 chỉ 907 mẫu so với 5.600).


## Bảng 1 hoàn tất cả hai mô hình (2026-12-20)

| | khớp ±0,05 |
|---|---|
| Drebin | 11/16 (bỏ ô lỗi in: 11/15) |
| DeepDrebin | 7/16 |

> **Đính chính 2026-12-23** — con số 11/16 ở trên **không tái lập được**, và
> cũng không khớp chính file `table1-drebin.csv` đã commit (13/16). Giá trị
> tất định là **12/16**. Xem "Bảng 1 chứa số của hai phiên bản mã" ở cuối tài
> liệu.

Dòng 10-fold CV tái lập **tốt nhất** (Drebin 4/4, lệch lớn nhất 0,034) — đúng
dòng mà P2 dựng lên để chứng minh nó sai về phương pháp. Các dòng có ràng buộc
thời gian + lấy mẫu lại thì tái lập kém nhất, vì chúng đi qua `downsample_to_rate`.

Nhận xét đáng đưa vào bài: *đánh giá thiên lệch lại là đánh giá dễ tái lập nhất;
đánh giá hiện thực là đánh giá mong manh nhất.* Một nhóm chạy theo tiêu chí "số
của tôi khớp số đã công bố" sẽ bị chính tiêu chí đó đẩy về phía giao thức sai.

### Giới hạn của bản DeepDrebin do tôi viết lại — KHÔNG phải phát hiện về bài báo

14/16 ô Bảng 1 của DeepDrebin cao hơn bài báo, trung bình +0,06. Cộng với exp01
(0,5090 vs 0,49) và Bảng 3 (Precision 0,771 vs 0,65). Bản gốc dùng PyTorch, tôi
viết bằng Keras: cùng kiến trúc và siêu tham số Phụ lục A.1, khác khởi tạo trọng
số mặc định và chi tiết SGD.

Hệ quả: nhánh DeepDrebin chỉ tái lập **xu hướng**, không tái lập **giá trị**.
Mọi kết luận về bài báo phải dựa vào nhánh Drebin; DeepDrebin là bằng chứng hỗ trợ.

## Refactor: ba giai đoạn, nghiệm thu bằng sổ cái (2026-12-22)

Tiêu chí nghiệm thu đặt ra TRƯỚC khi sửa: `LEDGER.csv` phải trùng **từng byte**
(md5 `c2448fc8c500dd56f4f2f08b7b812273`) và 46 test phải xanh. Giai đoạn 1 và 2
đạt cả hai. Giai đoạn 3 cố ý đổi đúng một dòng — và lý do đáng ghi.

### Giai đoạn 1 — `datasets/base.py`: hợp đồng chung

`android.Dataset` và `ember.EmberData` là hai lớp **rời nhau** cùng mang bộ ba
`(X, y, t)`. `experiment.run()` nhận cả hai chỉ nhờ duck typing.

Chi phí đo được, không phải giả định: trong exp10 tôi đã phải tự viết
`dataclasses.replace(ds, t=…)` và một hàm cắt tập con ngay trong script —
**cả hai chỉ chạy với `Dataset`**.

Thêm `TimeAwareDataset` (`Protocol`, không phải lớp cơ sở — tập dữ liệu không
nên bị buộc kế thừa) cùng `subset()` / `with_timestamps()` / `time_order()`.
exp10 chuyển sang dùng chúng, bỏ `import dataclasses`.

Một lỗi lộ ra khi chuyển: bản viết tay trong exp10 đặt `_names=None,
_names_path=None` khi cắt tập con. **Sai** — cắt theo *hàng* không đụng tới
*cột*, nên tên đặc trưng phải giữ. `base.subset` giữ chúng, và có test.

`EmberData` nhận thêm property `name` (dẫn xuất từ `release`) để thoả hợp
đồng. `_rename()` chỉ đổi `name` khi nó là field thật, nên `dataclasses.replace`
không nổ trên `EmberData`.

### Giai đoạn 2 — tách `config.py`

174 dòng trộn bốn mối quan tâm. Tách thành ba, cập nhật **14 file** gọi:

| file | dòng | nội dung |
|---|---|---|
| `config.py` | 95 | đường dẫn, seed, cửa sổ thời gian, siêu tham số, lưới thực nghiệm |
| `theme.py` | 26 | token trình bày: 3 hue, mực, lưới, nền |
| `reference.py` | 191 | **mọi con số bài báo công bố** |

Nhóm thứ ba là lý do chính. Đó là **dữ liệu**, không phải cấu hình, và hai
bảng trong đó (`PAPER_TABLE1`, `PAPER_TABLE4`) phải *render trang PDF thành
ảnh* mới đọc được — tức là kết quả của một bước trích xuất thủ công, có thể
sai, cần soát độc lập với mã chạy. Khi thêm P3: tạo `reference_p3.py`, không
nối vào đây.

Sau giai đoạn 2: **46/46 test, md5 sổ cái TRÙNG TUYỆT ĐỐI.**

### Giai đoạn 3 — `INVENTORY` + `check_coverage()`

Không làm bản "mỗi thực nghiệm tự khai báo dòng của nó" như đã đề xuất ban
đầu. Lý do: phương án đó phải sửa cả 11 script và chỉ đổi *chỗ đặt* mã — nó
**không sửa được lỗi đã thật sự xảy ra**. Lỗi đã xảy ra là không ai so danh
sách hiện vật của bài với danh sách collector, nên Bảng 4 biến mất im lặng:
không lỗi, không cảnh báo, không dòng nào.

40 dòng sửa đúng chỗ đó:

* `INVENTORY` — 17 hiện vật, đọc từ **mục lục bài báo**, không từ mã.
* `EXTRA_ARTIFACTS` — Hình 14 là của ta, tách riêng để không bao giờ bị đếm
  lẫn vào tỉ lệ tái lập.
* `check_coverage()` — **ném `AssertionError`**, không in cảnh báo. Một sổ cái
  thiếu hiện vật mà vẫn sinh ra được thì chính nó thành nguồn của con số sai.

**Chạy lần đầu, nó bắt lỗi ngay:** *"Hình 9 có trong kiểm kê nhưng KHÔNG có
collector"*. Hai hình EMBER bị gộp thành một dòng tên `"Hình 8/9"`.

→ **Độ phủ đúng là 15/17, không phải 16/17.** Con số 16/17 tôi báo cáo trước
đó sai, vì đếm Hình 8 và Hình 9 thành *một* hiện vật thiếu thay vì *hai*. Lỗi
này có từ lần kiểm kê đầu và sống sót qua mọi lần rà bằng mắt. Đã sửa cả trong
sổ cái lẫn tài liệu DMBOK (§6.8).

Đây là lần thứ ba một tạo tác đối soát bắt lỗi mà người làm không tự thấy. Và
nó lặp lại đúng bài học của §6.8: **thiếu sót im lặng là chế độ hỏng nguy hiểm
nhất của metadata.**

### Kết quả

* 7 test mới (tổng **53**, tất cả xanh).
* Sổ cái **148 dòng**, độ phủ in ra mỗi lần chạy: `15/17 — chưa có: Hình 8, Hình 9`.
* Thêm một mô hình của P3 giờ không còn phải sờ vào 11 file: tập dữ liệu chỉ
  cần thoả `TimeAwareDataset`, hằng số của bài đi vào `reference_p3.py`, và
  quên khai báo hiện vật thì sổ cái **không sinh ra được**.

### Còn nợ

Chưa làm: gom boilerplate của 10 script thực nghiệm (9/10 tự dựng argparse,
10/10 tự `to_csv`, 8/10 tự viết 8–15 dòng matplotlib). Đây là diff lớn nhất và
lợi ích thấp nhất trong bốn hạng mục, nên để sau cùng — và khi làm thì làm bản
nhẹ (`standard_parser()`, `cached()`, `plotting.panel()`), không phải framework
`@register`/`class Artifact`: mười script không đủ để trả giá cho một framework.

## Bảng 4 — bảng bị bỏ sót, và hai phát hiện nó mang lại (2026-12-22, exp11)

### Lỗi kiểm kê

P2 có **bốn** bảng, không phải ba. Bảng 4 "Performance-cost comparison of delay
methods" (tr.21) không được đếm, nên mẫu số đúng là **17 hiện vật** (13 hình +
4 bảng), không phải 16.

Hệ quả nặng hơn con số: suốt nhiều báo cáo tôi khẳng định *"Hình 11 bài báo
không công bố số"*. **Sai.** Bảng 4 công bố đúng những con số đó. Mười dòng sổ
cái của Hình 11 từng mang trạng thái `khong_so` với ghi chú sai; nay đã nối vào
`config.PAPER_TABLE4` và **khớp 10/10**.

Appendix A đã đọc hết: chỉ có Hình 13 (đã đếm) và Bảng 5 (bảng ký hiệu, không
phải hiện vật thực nghiệm). Không còn hiện vật nào bị sót.

### Nửa σ̂ — không tốn một giây tính toán

Bảng 4 còn một cột không hình nào có: **AUT ở τ = 24 tháng**. Dữ liệu per-period
đã nằm sẵn trong exp07, chỉ cần tích phân lại trên 24 kỳ đầu. 20 khớp / 10 lệch.
**Drebin đúng cả 12 ô AUT**, nhiều ô lệch dưới 0,001.

### Phát hiện 11 — bài tính tiền cho nhãn nó không bao giờ dùng

Lc của ta thấp hơn bài **đúng −0,45% ở cả 5 dòng**. Một hằng số, không phải nhiễu:

| | ta | bài | lệch | kỳ cuối × tỉ lệ |
|---|---|---|---|---|
| AL 1% | 1.984 | 1.993 | −9 | 907 × 0,01 = 9,07 |
| AL 5% | 10.007 | 10.052 | −45 | 907 × 0,05 = 45,4 |
| AL 10% | 20.037 | 20.127 | −90 | 907 × 0,10 = 90,7 |
| AL 25% | 50.129 | 50.355 | −226 | 907 × 0,25 = 226,8 |
| Inc. | 200.585 | 201.490 | −905 | 907 × 1,00 |

Bài tính Lc trên trọn 201.490 mẫu test (= 259.230 − 57.740), gồm cả kỳ 48 có
907 mẫu. Nhưng nhãn kỳ cuối **không có kỳ nào sau để dùng** — trả tiền mà không
hưởng lợi. Sai số nhỏ, nhưng có hệ thống, và nằm đúng trong bảng mà bài gọi là
*"a concrete tool for the industry"*.

### Cột DeepDrebin 24m đáng ngờ (chưa kết luận)

Drebin: 24m − 48m trung bình **+0,075** (hợp lý, 24m bỏ nửa suy giảm nặng).
DeepDrebin theo bài: **+0,009 / −0,004 / +0,004 / −0,018** ở bốn dòng AL — gần
như trùng cột 48m. Ta đo +0,070 / +0,066 / +0,067. Cột đó không hành xử như một
cột AUT 24m. **Chưa gọi là lỗi sao chép**: cần kiểm thêm.

### (A) Cột φ = φ*_F1 — exp11 --part phistar, 25 phút, 6 run

φ*_F1 = 0,55 (Bảng 3, kịch bản train 2014). Khớp **8/12** ô.

Bài khẳng định: *"The training ratios with φ*_F1 exhibit better results for both
classifiers **without incurring additional costs**"*. Kiểm cả hai vế:

* **Vế chi phí — đúng tuyệt đối.** Lc nhánh φ* bằng *chính xác* nhánh σ̂:
  AL 25% cho 50.129 ở cả hai; Inc. retrain cho 200.585 ở cả hai.
* **Vế hiệu năng — 11/12, không phải 12/12.** Ngoại lệ: **AL 25% ở τ=48m,
  0,7500 vs 0,7662 — φ* KÉM hơn 0,0162.**

Lệch 0,0162 nằm *dưới* ngưỡng ±0,02 nên tôi **không** gọi là bác bỏ. Thêm nữa
φ* chỉ chạy một seed, mà Phát hiện 4 cho thấy `spatial.py` không gieo hạt (biên
độ đo được 0,9541/0,9501/0,9487). Kết luận đúng mức: *khẳng định "tất cả" hơi
mạnh hơn dữ liệu cho phép*. Muốn chắc phải chạy 3 seed.

### (C) Dòng Rejection — sửa baseline trước khi so

exp08 huấn luyện bộ phân lớp triển khai trên **8 tháng** (4 tháng còn lại hiệu
chuẩn ICE) nên baseline không-từ-chối chỉ 0,4054, trong khi "No update" của
Bảng 4 là 0,496. **Lệch 0,09 — lớn hơn chính hiệu ứng đang đo**, nên trước đây
dòng Rejection không so sánh được.

exp11 dùng **hiệu chuẩn chéo 4 fold theo thời gian**: mỗi fold được chấm bởi mô
hình không thấy nó (9/12 tháng), còn mô hình **triển khai** thấy trọn 12 tháng.

| | ta | Bảng 4 "No update" | lệch |
|---|---|---|---|
| φ = σ̂ | 0,4962 | 0,496 | +0,0002 |
| φ = φ* | 0,5033 | 0,505 | −0,0017 |

Baseline khớp ⇒ cột AUT mới có nghĩa. Nội suy tuyến tính theo Qc về đúng điểm
vận hành của bài:

| | ta | bài | lệch |
|---|---|---|---|
| Rejection(σ̂) AUT48 @ Qc=29.391 | 0,5750 | 0,537 | **+0,038** |
| Rejection(σ̂) AUT24 @ Qc=29.391 | 0,7571 | 0,658 | **+0,099** |
| Rejection(φ*) AUT48 @ Qc=10.891 | 0,5319 | 0,558 | −0,026 |
| Rejection(φ*) AUT24 @ Qc=10.891 | 0,6537 | 0,717 | −0,063 |

### Phát hiện 13 — luận điểm "cách ly ít hơn mà vẫn tốt hơn" không tái lập được

Văn bản tr.21: *"For DREBIN, TRANSCENDENT leads to a significant decrease in
rejected samples—two-thirds less—while still improving performance."*

| | Qc | AUT(F1,48m) |
|---|---|---|
| bài: σ̂ → φ* | 29.391 → 10.891 (−63%) | 0,537 → 0,558 = **+0,021** |
| ta: σ̂ → φ* | 29.391 → 10.891 (−63%) | 0,5750 → 0,5319 = **−0,043** |

Ta đo được **đánh đổi thông thường**: cách ly ít hơn thì hiệu năng kém hơn. Bài
báo báo cáo một bữa trưa miễn phí mà ta không thấy. Đây là mâu thuẫn trực diện
thứ hai, sau Hình 7.

Lưu ý thận trọng: ta hơn bài **+0,038** ở nhánh σ̂ nhưng kém **−0,026** ở nhánh
φ*. Hai dấu ngược nhau ⇒ nhiều khả năng NCM/ngưỡng của ta khác bản gốc, không
phải bài sai hoàn toàn. Điều *chắc chắn* là **chiều của hiệu ứng ngược nhau**,
và điều đó không giải thích được bằng chênh lệch hằng số.

Ghi chú kỹ thuật: `LinearSVC` báo `ConvergenceWarning` ở các fold hiệu chuẩn
(`max_iter=5000` là do Appendix A.1 quy định nên giữ nguyên). Các fold chạy trên
tập nhỏ hơn nên dễ chạm trần hơn tập đầy đủ. Chưa đánh giá ảnh hưởng tới NCM.

Quan sát phụ: AUT theo tỉ lệ từ chối **không đơn điệu** — nhánh σ̂ đỉnh quanh
reject 8% (0,5880) rồi giảm. Bài chỉ công bố một điểm vận hành nên không thấy.

### Sổ cái sau Bảng 4

**147 dòng: khop 81, lech 26, khong_so 24, thieu 16.** 16 dòng thiếu gần như
toàn bộ là nhánh DeepDrebin của cột φ* và hai dòng Rejection DeepDrebin.

## Hình 2c — DeepDrebin trên toàn bộ 2.657.297 đặc trưng (2026-12-21)

Ô cuối cùng còn thiếu của nhóm Hình 2. Chạy xong 02:03:26 ngày 21/12, rc=0,
8.282 giây (2h18) trên **CPU 16 luồng**, không đụng GPU.

### Vì sao phải chạy CPU

Lớp Dense đầu tiên là `2.657.297 × 200 = 531.459.400` tham số: 1,98 GiB trọng số
+ 1,98 GiB gradient (SGD trơn, không có slot optimizer). Cộng batch đã làm dày và
phân mảnh thì cần ≈6,6 GiB. T4 lúc đó còn 7.480 MiB trống theo `nvidia-smi`, nhưng
TF chỉ tạo được device 6.327 MB (CUDA context ăn phần còn lại) → `ResourceExhaustedError`
khi xin 2.142.614.816 byte. Máy và GPU dùng chung với `ninfer-serve` của nnhoa
(7.433 MiB, 95 GB RSS), nên chuyển hẳn sang CPU thay vì tranh.

Đo thật trước khi chọn số luồng, không đoán: 16 luồng 1007 ms/step, 32 luồng
985 ms, 64 luồng 934 ms. Gần như không scale ⇒ nghẽn ở **băng thông bộ nhớ**,
không phải số core. Chọn 16 luồng cho phải phép với người dùng khác.

### Một lỗi phải sửa trước khi chạy được

`DeepDrebin._logits` hard-code batch dự đoán 4096. Ở top-10k thì
4096 × 10.000 × 4 B = 164 MB, vô hại. Ở toàn bộ đặc trưng thì
4096 × 2.657.297 × 4 B = **43,5 GB cho một lượt dự đoán**. Thay bằng ngân sách
1 GiB (`_predict_batch_size`): toàn đặc trưng → 101 hàng, top-10k vẫn → 4096 hàng,
nên **mọi kết quả cũ không đổi**. 4 test mới, 46/46 pass.

### Kết quả — Phát hiện 1 mạnh hơn hẳn

| mô hình | toàn bộ đặc trưng | top-10k | chênh | bài báo |
|---|---|---|---|---|
| Drebin | 0,4721 | 0,4962 | **+0,0241** | 0,50 |
| DeepDrebin | **0,4194** | 0,4922 | **+0,0728** | 0,49 |

Cả hai mô hình: con số **top-10k** mới khớp bài báo, con số **toàn bộ đặc trưng**
thì không (DeepDrebin lệch −0,071 so với 0,49). Bảng 2 dựng từ bản toàn đặc trưng
chỉ khớp **2/31 ô** (MAE 0,065, lớn nhất 0,190) so với 31/31 của Drebin top-10k.

Đây là bằng chứng định lượng cho Phát hiện 1: §2.4 có nói chọn top-10.000 theo |w|
lớn nhất, nhưng **chú thích Hình 2 không nói panel nào áp dụng nó**. Người đọc nhìn
hình sẽ tưởng 0,49 là hiệu năng trên không gian đặc trưng đầy đủ. Với DeepDrebin
khoảng cách là 0,073 AUT — **gấp 3 lần** mức của Drebin, và lớn hơn cả độ lệch
chuẩn theo seed (±0,0131) 5,5 lần. Chọn đặc trưng ở đây không phải chi tiết kỹ
thuật phụ; nó là một bậc tự do không được ghi lại — đúng khoảng cách
*As Designed* / *As Implemented Lineage* (DMBOK Ch12 §4.1).

### Sổ cái sau khi có 2c

85 dòng: **khop 35, lech 14, khong_so 34, thieu 2**. Hai dòng còn thiếu là
Hình 12 DeepDrebin (P2 không nêu công thức NCM từ SoftMax) và Hình 8/9 EMBER
(không nêu công thức lấy mẫu con). **15/16 hiện vật** đã dựng lại.

## Hai trục thời gian — C1 có xác định duy nhất một phép chia không? (2026-12-20, exp10)

Đây là thực nghiệm **mở rộng**, không có đối ứng trong P2. Nó trả lời câu hỏi
mà §5.6 của tài liệu phân tích mới chỉ nêu được bằng lý thuyết.

### Thiết kế

`extended-features-meta.json` mang **hai** cột thời gian cho cùng một app:
`dex_date` (lúc biên dịch DEX — P2 dùng cột này) và `vt_scan_date` (lúc
VirusTotal quét, tức lúc app được *quan sát*). Không cột nào được bài báo chỉ
định là chuẩn, và một phép chia thoả C1 trên cột này vẫn thoả C1 trên cột kia.

Ba nhánh Drebin, cùng mọi siêu tham số, **chỉ khác mảng `t`**:

| nhánh | mô tả |
|---|---|
| `dex` | trục `dex_date` — tái lập exp01, dùng làm kiểm tra nội tại |
| `vts` | trục `vt_scan_date` |
| `dexctl` | trục `dex_date`, tập train hạ mẫu **phân tầng** về đúng cỡ và đúng tỉ lệ malware của nhánh `vts` |

Nhánh thứ ba là bắt buộc: đổi trục vừa đổi *ngữ nghĩa thời gian* vừa đổi *tập
nào rơi vào cửa sổ 12 tháng đầu*. Không khử yếu tố thứ hai thì mọi chênh lệch
đều quy được cho cỡ tập train.

### Độ xê dịch giữa hai cột

| | |
|---|---|
| cùng tháng | 44.950 / 259.230 = **17,34%** → **lệch tháng 82,66%** |
| cùng năm | 171.201 = 66,04% → lệch năm 33,96% |
| độ trễ (ngày) | trung vị **89** · p25 28 · p75 238 · p95 512 · min −141 · max 1111 |
| quét trước khi biên dịch | 1.059 mẫu |

Phân bố theo năm đổi hẳn: `dex_date` cho 2014:57.740 / 2016:40.755 /
2018:62.302, còn `vt_scan_date` cho 2014:38.925 / 2016:**73.202** /
2018:**98.986** (+ 2.148 mẫu rơi sang 2019).

> **Đính chính cho §5.5 của tài liệu phân tích.** Mục đó ghi độ trễ gán nhãn
> "trung vị 126 ngày, p75 274, tối đa 751" và "370 mẫu quét trước khi tạo".
> Đo lại trên **toàn bộ** tập: trung vị **89**, p75 **238**, tối đa **1111**,
> **1.059** mẫu âm. Con số cũ là của **riêng nửa B** (n=129.502) — phân tích
> trước đó chỉ xử lý được dạng chuỗi ISO và bỏ lặng lẽ 129.728 bản ghi dạng
> int epoch. Tức là **chính lỗ hổng Ch08 (lược đồ vỡ đôi) đã cắt mất một nửa
> của một phân tích về lỗ hổng đó.** Đã thêm `test_parse_vt_handles_both_schema_halves`.

### Kết quả — AUT(F1) trên cùng 48 kỳ đầu

| nhánh | n_train | mw train | AUT F1 | AUT Pr | AUT Rec |
|---|--:|--:|--:|--:|--:|
| `dex` | 57.740 | 9,87% | **0,4962** | 0,7459 | 0,3883 |
| `dexctl` | 38.925 | 9,86% | 0,4050 | 0,6552 | 0,3082 |
| `vts` | 38.979 | 9,85% | **0,3429** | 0,5388 | 0,2846 |

Phân rã:

| thành phần | ΔAUT | phần của tổng |
|---|--:|--:|
| tổng `dex` → `vts` | **−0,1533** (−30,9% tương đối) | 100% |
| do cỡ tập train | −0,0912 | 59,5% |
| **do RIÊNG trục thời gian** | **−0,0621** | 40,5% |

**Phát hiện 10.** Sau khi khử cỡ tập train và tỉ lệ malware, **chỉ việc đổi cột
thời gian đã làm AUT giảm 0,062** — trong khi *cả hai trục đều thoả C1*. Để so
sánh: toàn bộ lợi ích mà Thuật toán 1 của P2 tuyên bố là **+0,01**. Lựa chọn
một cột thời gian — một quyết định bài báo không ghi lại ở đâu — có ảnh hưởng
**gấp sáu lần** thứ mà cả §4.3 và Bảng 3 dành chỗ để trình bày.

Nói gọn: **C1 chỉ có nghĩa sau khi đã chốt "dấu thời gian nào". P2 không chốt.**
Bài báo lập luận rằng thiếu C1 thì kết quả sai; nó không nói rằng có C1 vẫn
chưa đủ để hai kết quả so sánh được với nhau.

### F1 theo giai đoạn, và một hiệu ứng thành phần

| nhánh | kỳ 1–12 | kỳ 13–36 | kỳ 37–48 | min |
|---|--:|--:|--:|--:|
| `dex` | 0,711 | 0,443 | 0,382 | 0,085 |
| `dexctl` | 0,692 | 0,334 | 0,263 | 0,115 |
| `vts` | 0,616 | 0,319 | **0,116** | 0,012 |

Đuôi của nhánh `vts` sụp sâu hơn hẳn, và có lý do cấu trúc: `vt_scan_date` của
nửa A chỉ tới 2017-06-26, nên thành phần nửa A trong các kỳ test là **100% →
100% → 10,6% → 0%**. Từ kỳ 37 trở đi nhánh `vts` kiểm thử **thuần nửa B**. Đó
không phải quy luật của malware mà là **vết của thao tác ghép hai mẻ thu thập**
(Ch08) hằn vào trục thời gian. Chính nó cũng là một lý lẽ nữa cho phát hiện 10.

### Vì sao KHÔNG dùng APIGraph như §8 mục 4 của tài liệu phân tích đề xuất

Phương án gốc — cắt theo `dex_date` rồi cắt theo `first_seen` của APIGraph
trên 16.926 app giao nhau — **bất khả thi như một thực nghiệm phân loại**, và
giờ có số để nói tại sao:

| | |
|---|---|
| giao nhau theo md5 | 16.926 (5,25% APIGraph · 6,53% D_T) — khớp §5.6 |
| malware trong phần giao | **57** (D_T gọi 46, APIGraph gọi 57, cả hai 46) |
| tỉ lệ malware | **0,337%** |
| 12 tháng train đầu | 5.218 mẫu, trong đó **51/57 malware** |

Còn **6 malware** cho toàn bộ các kỳ test. Không có AUT nào đo được từ đó.
Phiên bản trong tập (dex_date vs vt_scan_date) đạt đúng mục tiêu đã nêu —
"phép đo trực tiếp cho thấy C1 chưa đủ" — mà lại ở **quy mô đầy đủ 259.230
mẫu**, không cần tập dữ liệu ngoài.

Các số liệu APIGraph của §5.6 đều tái lập đúng: 65,59% lệch tháng, 22,78% lệch
năm, trung vị +32 ngày, 92,06% muộn hơn.

### Kiểm tra nội tại

- `dex` trùng exp01 **từng điểm trên cả 48 kỳ** ✔ — chứng minh chỉ có mảng `t` thay đổi.
- `t_dex` trích lại từ JSON khớp `ds.t` của cache ✔ (ghép theo vị trí an toàn).
- Ba nhánh đều qua `assert_train_test_temporal_consistency` ✔ — **C1 thoả ở cả ba**.

### Một lỗi của tôi trong lần chạy đầu

`_stratified_control` ban đầu viết `[_ym(d) < _ym(min(t_vts)) + 12 for d in t_vts]`
— `min()` nằm **trong** list comprehension nên được tính lại trên toàn mảng cho
từng phần tử: 259.230² ≈ 6,7×10¹⁰ phép so sánh. Nhánh chạy 11 phút rồi bị dừng,
trong khi hai nhánh kia xong trong 16 s và 7 s. Phát hiện bằng `py-spy dump`
(kẹt tại đúng dòng đó). Sau khi hoisting: **11 giây**.

## Trì hoãn suy giảm — Hình 10 & 11, cả hai mô hình (2026-12-20, exp07)

Hoàn tất nhánh DeepDrebin lúc 20:24 (Hình 10: 2.930 s; Hình 11: 4 lượt, 5.812 s).
Cả hai kiểm tra nội tại đều ✔: mốc 0% trùng exp01 từng điểm trên 48 kỳ
(0.492203 vs 0.492203), và F1 tăng đơn điệu theo tỉ lệ gán nhãn.

### Hình 10 — huấn luyện lại tăng dần (đối chứng được với bài báo)

| mô hình | ta | P2 | lệch | so với không huấn luyện lại |
|---|---|---|---|---|
| Drebin | 0.7939 | 0.79 | +0.0039 | 0.4962 → +0.298 |
| DeepDrebin | 0.8323 | 0.82 | +0.0123 | 0.4922 → +0.340 |

Tập train cuối kỳ 258.325 mẫu (đầu kỳ 57.740). Đây là **đối chứng số thứ hai
mạnh nhất của dự án**, sau dòng σ̂ của Bảng 3: cả hai mô hình đều lọt dung sai
±0,05 mà không cần tinh chỉnh gì.

### Hình 11 — học chủ động (bài báo KHÔNG công bố số nào)

| %nhãn/tháng | Drebin | DeepDrebin | n_train cuối |
|---|---|---|---|
| 0% | 0.4962 | 0.4922 | 57.740 |
| 1% | 0.6217 | 0.6646 | 59.724 |
| 5% | 0.6903 | 0.7412 | 67.747 |
| 10% | 0.7043 | 0.7472 | 77.777 |
| 25% | 0.7662 | 0.8296 | 107.869 |

10 dòng này vào sổ cái với trạng thái `khong_so`: P2 mô tả Hình 11 bằng lời,
không đưa con số nào để đối chiếu.

### Hiệu suất biên trên mỗi nhãn — AUT thu được chia cho số nhãn phải gán

| | Drebin | DeepDrebin |
|---|---|---|
| 1% | 6,33e-5 | 8,69e-5 |
| 5% | 1,94e-5 | 2,49e-5 |
| 10% | 1,04e-5 | 1,27e-5 |
| 25% | 5,39e-6 | 6,73e-6 |
| 100% (Hình 10) | 1,48e-6 | 1,70e-6 |

**1% đầu tiên hiệu quả hơn gán nhãn toàn bộ 43× (Drebin) và 51× (DeepDrebin)
trên mỗi nhãn.** Và 25% nhãn đã đạt 96,5% / **99,7%** mức huấn luyện lại đầy đủ
— với DeepDrebin, ba phần tư ngân sách gán nhãn cuối cùng mua được 0,003 AUT.

So sánh chéo đáng chú ý: học chủ động ở 1%/tháng mua +0,126 (Drebin) / +0,172
(DeepDrebin), trong khi Thuật toán 1 — thứ bài báo dành cả §4.3 và Bảng 3 để
trình bày — tuyên bố +0,01 và ta không tái lập được (xem Hình 7). Nghĩa là
đòn bẩy thật nằm ở **quản lý vòng đời dữ liệu** (gán nhãn thêm bao nhiêu, khi
nào), không nằm ở tinh chỉnh tỉ lệ lớp trên tập train cố định.

## Nhóm thiên lệch không gian (2026-12-19)

### Hình 1 — khớp tuyệt đối

60 tháng, 259.230 mẫu, 26.387 malware, 232.843 goodware, tỉ lệ mw trung bình
mỗi tháng 10,0% — trùng từng con số P2 công bố.

**Nhưng hình để lộ một điều bài báo không bàn:** 2017 có **đúng 5.600 ứng dụng
mỗi tháng, độ lệch chuẩn bằng 0** — một hạn ngạch cứng. 2018 cũng 5.600/tháng
cho tới tháng 9 rồi cạn dần (5.558 → 5.437 → **907** vào tháng 12). Trong khi
2014–2016 biến thiên tự nhiên (std 754–2.340). Tập dữ liệu là **ghép của hai
chế độ lấy mẫu khác nhau**: 2014–2016 kế thừa từ P1, 2017–2018 bổ sung cho P2
theo hạn ngạch.

Liên quan tới Hình 6: điểm kiểm thử cuối (tháng 48) chỉ dựa trên **57 mẫu
malware**, và tỉ lệ mw ba tháng cuối giảm dần (10,0% → 8,0% → 6,3%) — dấu hiệu
nhãn VirusTotal chưa chín, chứ không hẳn là concept drift. Cú sụp bắt đầu từ
10/2018 khi cỡ mẫu vẫn đầy, nên **không** quy được hoàn toàn cho lấy mẫu; nhưng
điểm cuối cùng thì quá mỏng để diễn giải.

### Hình 3 & 5 — cả năm xu hướng đều tái lập

| Tuyên bố của P2 | Đo được |
|---|---|
| %mw test ↑ ⇒ Precision(mw) ↑ | 0,692 → 0,995 ✔ |
| %mw test ↑ ⇒ F1(mw) phồng lên | 0,474 → 0,530 ✔ |
| %mw test ↑ ⇒ Precision(gw) ↓ | 0,933 → 0,146 ✔ |
| %mw train ↑ ⇒ Recall(mw) ↑ | 0,351 → 0,733 ✔ |
| %mw train ↑ ⇒ Precision(mw) ↓ | 0,676 → 0,226 ✔ |

Kiểm tra nội tại xác nhận code đúng: Recall(mw) **không đổi** (0,361) qua mọi
tỉ lệ test — đúng lý thuyết, vì recall không phụ thuộc số mẫu âm.

### Lỗi tái lập trong chính mã nguồn tác giả phát hành

`tesseract/spatial.py` chọn mẫu bằng `random.sample` của **thư viện chuẩn
Python** (dòng 332/336), không phải numpy, **không nhận seed**, và dòng
`random.seed(33)` ở dòng 257 **bị comment lại**.

Hệ quả: mọi con số Hình 3, Hình 5 và Bảng 1 của P2 đều từ một lần rút mẫu
không gieo hạt. Ta đo được cùng một ô cho F1 = 0,9541 / 0,9501 / 0,9487 qua ba
lần chạy. `tesseract_repro.sampling.to_mw_rate` gieo **cả hai** RNG nên phía ta tái lập được;
có test hồi quy.

### Bảng 1 — và một ô gần như chắc chắn là lỗi in

Ba dòng không-CV, 12 ô, mỗi ô chạy 3 seed:

* nhiễu do lấy mẫu: std TB **0,012**
* dòng *temporally consistent* (dòng hiện thực, cũng là dòng P2 nhấn mạnh):
  lệch +0,003 / −0,012 / −0,002 / +0,033 — **khớp rất tốt**
* một ô lệch **+0,457**: *temporally inconsistent*, Ts=90%, Tr=90%.
  Ta: 0,947 ± 0,008. Bài báo: 0,49.

Ba lý do độc lập cho thấy 0,49 là lỗi:

1. Ở tỉ lệ 90% dương, bộ phân lớp **tầm thường** (đoán tất cả là malware) đã đạt
   F1 = 0,947. Giá trị 0,49 thấp hơn hẳn mức tầm thường.
2. Trong cột Ts=90% của chính bảng đó, Drebin tăng khi Tr đi 10%→90% ở **cả ba
   dòng còn lại** (0,91→0,98 · 0,31→0,77 · 0,53→0,80). Chỉ dòng này giảm.
3. DeepDrebin ở **đúng ô đó** là 0,92 — sát con số 0,947 của ta.

## DeepDrebin + độ ổn định theo seed (2026-12-19)

`exp01 --model deepdrebin --top-k 10000`, bốn seed khác nhau:

| seed | AUT(F1,48m) |
|---|---:|
| 0 | 0,4922 |
| 1 | 0,5239 |
| 2 | 0,5194 |
| 3 | 0,5005 |
| **TB** | **0,5090 ± 0,0131** (biên độ 0,032) |
| P2 công bố | 0,49 |

### Ba điều rút ra

**1. Lần khớp đầu tiên có phần may mắn.** Seed 0 cho 0,4922, lệch +0,002 so với
bài báo — nhìn như tái lập hoàn hảo. Nhưng trung bình 4 seed là 0,5090, lệch
**+0,019**. Nhiễu seed một mình (std 0,013) *không* giải thích hết khoảng cách
này: còn một độ lệch hệ thống, gần như chắc chắn do ta hiện thực bằng Keras thay
vì PyTorch (khởi tạo mặc định khác nhau: Glorot uniform vs Kaiming uniform).
Trên 31 ô của Bảng 2, khoảng cách trung bình tới bài báo là 0,031 còn std theo
seed chỉ 0,014 — chỉ **12/31 ô** có khoảng cách nằm trong 2×std.

**2. Kết luận chính của P2 không chịu nổi nhiễu seed.** P2 tự đính chính P1 bằng
lập luận: AUT 48 tháng của Drebin (0,50) ≥ DeepDrebin (0,49), nên "học sâu bền
vững hơn" là sai. Khoảng cách ấy là **0,01**. Nhưng riêng DeepDrebin đã dao động
biên độ **0,032** chỉ vì đổi seed khởi tạo. Trong số liệu của ta, Drebin (SVM,
tất định, luôn ra đúng 0,4962) thực ra **thấp hơn** trung bình DeepDrebin
(0,5090) — tức đảo ngược thứ tự.

Không nói điều này bác bỏ P2 — hiện thực của ta có độ lệch hệ thống. Nhưng nó
cho thấy **một lần chạy đơn seed không đủ sức phân giải khoảng cách 0,01**. Đây
đúng là lập luận "temporal luck" của P3, chuyển trục từ cửa sổ thời gian sang
khởi tạo trọng số. P2 không báo cáo phương sai nào cho DeepDrebin.

**3. Drebin thì tất định.** SVM tuyến tính chạy lại luôn ra đúng 0,4962 — nên
mọi con số Drebin trong `results/` đều so sánh trực tiếp được.

### Hình 2c bị chặn (không phải vì thiết kế)

DeepDrebin trên **toàn bộ** 2.657.297 đặc trưng cần lớp Dense đầu tiên với
531 triệu tham số = 2,1 GB trọng số + 2,1 GB gradient. GPU Tesla T4 đang bị
`ninfer-serve` của người dùng khác chiếm **10,1/15 GB**, chỉ còn 4,6 GB. Ép chạy
có nguy cơ làm hỏng job của họ. Đây là hạn chế tài nguyên nhất thời, không phải
hạn chế phương pháp — chạy được khi GPU rảnh, hoặc chuyển sang CPU (ước tính
vài giờ).

## Lỗi nổ bộ nhớ khi nạp cache (phát hiện & sửa 2026-12-19)

**Triệu chứng:** `exp01 --top-k 10000` đạt ~120 GB RSS, dù phần thực nghiệm chỉ
chạy 21 giây.

**Nguyên nhân:** một dòng trong `android._read_cache`:

```python
names = np.asarray(json.load(f))        # SAI
```

Tên đặc trưng dài nhất là một URL **12.036 ký tự**. NumPy suy ra dtype rộng cố
định `<U12036` rồi **đệm cả 2.657.297 tên lên cùng độ rộng**:

```
2.657.297 × 12.036 × 4 byte = 119,1 GB
```

khớp đúng 120 GB đo được. Đường `_build()` không dính vì sklearn
`get_feature_names_out()` vốn trả object array — nên lần chạy đầu (dựng cache)
thoát, còn **mọi lần đọc cache sau đều nổ**.

**Sửa:** `dtype=object`, và chuyển `feature_names` sang nạp trễ — hiện không
thực nghiệm nào dùng tới nó.

| | trước | sau |
|---|---:|---:|
| RSS đỉnh | 125.876.300 KB (120 GB) | 1.133.992 KB (**1,08 GB**) |
| Thời gian | 2:47 | **0:22** |
| AUT(F1,48m) | 0,4962 | 0,4962 (không đổi) |

Giảm **111 lần**. Đã thêm test hồi quy `test_read_feature_names_uses_object_dtype`.

**Chưa đo:** đường dựng cache `_build()` (parse 1,68 GB JSON + DictVectorizer).
Chỉ chạy khi cache vắng mặt hoặc `--rebuild-cache`. Máy dùng chung — người khác
thường giữ ~105 GB — nên đo lại đường này cần cân nhắc thời điểm.

## Parse theo luồng + sửa lỗi ghi cache (2026-12-19)

Viết lại `_build()`: thay vì `json.load()` nguyên file X 1,68 GB rồi mới đưa vào
`DictVectorizer`, giờ duyệt từng bản ghi bằng `json.JSONDecoder.raw_decode` trên
một buffer trượt và dựng thẳng mảng CSR.

Vẫn là parser JSON đúng chuẩn (không tự đếm dấu ngoặc), nên không phụ thuộc vào
cách file xuống dòng hay thụt lề. Đã kiểm thử với chunk size 1, 2, 3, 7, 16, 64
byte — kể cả khi buffer bị cắt giữa một chuỗi UTF-8 nhiều byte.

**Tính đúng đắn:** bản dựng mới **trùng khít từng bit** với cache cũ —
shape, nnz (26.967.831), dtype, toàn bộ X, y, t và 2.657.297 tên đặc trưng.
Có test khẳng định `_stream_vectorize` cho kết quả y hệt `DictVectorizer(sort=True)`.

### Lỗi thứ hai lộ ra trong lúc đo

`--rebuild-cache` **chưa bao giờ chạy được** khi cache đã tồn tại:
`Path.rename` không ghi đè nổi thư mục không rỗng (`OSError 39`). Lần đo đầu
tiên của đường rebuild thực ra đã crash — con số nó in ra là vô nghĩa. Đã sửa
thành dời-rồi-hoán-đổi, kèm test hồi quy.

### Số đo cuối

| Đường chạy | Trước | Sau |
|---|---:|---:|
| Đọc cache + thực nghiệm | 120 GB / 2:47 | **1,08 GB / 0:22** |
| Dựng cache từ đầu + thực nghiệm | hỏng (OSError 39) | **1,38 GB / 1:05** |

AUT(F1,48m) = 0,4962 ở mọi đường — không đổi. Bộ test: 25/25 qua.

## Kết quả tái lập đầu tiên (2026-12-19) — và một phát hiện

`experiments/fig06_decay_and_tau.py`, Drebin, train 2014 → test 48 tháng 2015–2018.
Tập train lấy được **57.740 mẫu, malware 9,9%** — khớp đúng số app năm 2014 của
tập dữ liệu và ràng buộc C3 (σ̂ ≈ 10%).

| | AUT(F1,48m) | Bảng 2: số ô khớp (±0,02) | Sai số TB |
|---|---:|---:|---:|
| Toàn bộ đặc trưng | 0,4721 | 7/31 | 0,027 |
| **Top-10k đặc trưng** | **0,4962** | **31/31** | **0,002** |
| P2 công bố | 0,50 | — | — |

**Phát hiện:** với toàn bộ không gian đặc trưng, **30/31 ô của Bảng 2 đều thấp hơn
bài báo**, lệch trung bình −0,0265 với độ lệch chuẩn chỉ 0,0114 — tức là một độ
lệch *hệ thống*, không phải nhiễu ngẫu nhiên. Bật chọn đặc trưng top-10k thì độ
lệch biến mất hoàn toàn: 31/31 ô khớp, sai số lớn nhất 0,007.

Kết luận: **Hình 6 và Bảng 2 của P2 được tính SAU khi đã chọn top-10k đặc trưng**,
nhưng chú thích hình/bảng không nói điều đó. §2.4 chỉ nói chọn đặc trưng "không
ảnh hưởng đáng kể" tới hiệu năng — thực tế nó nâng AUT thêm 0,024, tức ~5%.

Đây là một chi tiết cấu hình không được công bố, phải suy ngược ra từ số liệu.
Về mặt quản lý dữ liệu, đây đúng là vấn đề **Process Metadata** (DMBOK Ch12):
dữ liệu và mã nguồn đều công khai, nhưng thiếu mô tả quy trình thì người khác
vẫn ra số khác.

## Vì sao Python 3.12

Đây là giao của hai ràng buộc ngược chiều nhau:

| Repo | Yêu cầu |
|---|---|
| `hypercube-ml` (P3) | `requires-python >= 3.12` |
| `tensorflow 2.18` (DeepDrebin, RAMDA, HCC) | hỗ trợ tối đa 3.12 |

→ **3.12 là phiên bản duy nhất chạy được cả hai.**

Tương tự với numpy: `android_malware_detectors` cần `numpy>=2.0.2`, còn TF 2.18 cần
`numpy<2.1` → chốt **numpy 2.0.2**.

## Một môi trường hay hai?

Hai nhánh code nằm hai bên ranh giới numpy 2.0:

* **Nhánh cũ (2019–2022)**: `tesseract-ml-release`, `transcendent-release` —
  `setup.py` ghim `numpy==1.22.4` / `numpy==1.16.2`, `scikit-learn==0.20.3`.
* **Nhánh mới (2025)**: `android_malware_detectors`, `hypercube-ml` —
  numpy 2, sklearn 1.6.1, TF 2.18.

Đã quét toàn bộ mã nguồn nhánh cũ để tìm API bị gỡ ở numpy 2 / sklearn 1.6.
**Chỉ có đúng một điểm va chạm: `np.trapz`** (xem bên dưới). Không có
`np.float_`, `np.NaN`, `sklearn.externals`, `DataFrame.append`, …
→ **Dùng chung MỘT môi trường được**, không cần tách hai.

## Các thay đổi đã áp lên mã nguồn

### 1. `tesseract-ml-release/tesseract/metrics.py` — `np.trapz` → `_trapz`

Bản gốc giữ tại `metrics.py.orig`. Diff đúng 3 chỗ:

```python
# NumPy >= 2.0 removed np.trapz in favour of np.trapezoid; ...
_trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
```

**Lưu ý trung thực:** `np.trapz` ở numpy 2.0.2 *vẫn chạy*, chỉ phát
`DeprecationWarning` — nên đây là vá **phòng xa + khử cảnh báo**, không phải sửa
lỗi chí mạng. Nó sẽ thành lỗi thật ở numpy bản sau.

Đáng chú ý: `hypercube-ml/hypercube/temporal_luck/aut.py` đã viết sẵn
`np.trapezoid`. Sau khi vá, **hai cài đặt AUT cho kết quả trùng khít** (đã kiểm
chứng, sai khác < 1e-12) → có thể đối chiếu chéo AUT của P2 với A-AUT của P3
trên cùng một tập dữ liệu mà không lo lệch do công thức.

### 2. Hai repo cũ được nạp bằng `.pth` thay vì `pip install`

`.venv/lib/python3.12/site-packages/_s2lab_legacy.pth` trỏ tới
`tesseract-ml-release/` và `transcendent-release/`.

Lý do: `setup.py` của chúng khai báo `setup_requires` với các pin cũ
(`numpy==1.16.2`, `scikit-learn==0.20.3`). Nếu chạy `pip install -e .`,
setuptools sẽ cố tải và **biên dịch numpy 1.16 từ mã nguồn trên Python 3.12** —
chắc chắn hỏng. Nạp qua `.pth` cho kết quả tương đương `-e` cho mục đích
`import`, mà không chạm vào `setup.py`.

Ngoài ra `transcendent-release/requirements.txt` có dòng `sklearn==0.0` — đây là
gói giả đã bị PyPI vô hiệu hoá từ 2023, **không được dùng file này**.

### 3. Ba repo còn lại: `pip install --no-deps -e .`

`android_malware_detectors`, `hypercube-ml`, `ember-code`.

Dùng `--no-deps` vì `hypercube-ml/pyproject.toml` khai báo
`android-malware-detectors @ git+ssh://git@github.com/...` — pip sẽ cố clone qua
SSH và thất bại. Ta đã cài bản local của repo đó trước rồi.

## Cảnh báo về `lief` (ảnh hưởng EMBER / P2 §5.1)

`ember-code/requirements.txt` ghim `lief==0.9.0` (2019) — không có wheel cho
Python 3.12. Đã cài **lief 0.16.6** thay thế.

* **Đường dùng được:** `.jsonl` (đặc trưng đã trích sẵn) → vector.
  `ember.read_vectorized_features` / `create_vectorized_features` →
  `PEFeatureExtractor.process_raw_features` **không đụng tới lief**.
  Đã kiểm chứng: `PEFeatureExtractor(2).dim == 2381`. ✅
* **Đường KHÔNG dùng được:** trích đặc trưng từ file PE thô
  (`raw_features(bytez, lief_binary)`). Code này viết theo API lief 0.9/0.12 và
  tham chiếu `lief.not_found` — đã bị gỡ ở lief ≥ 0.15.

Vì ta đã có sẵn `.jsonl` của EMBER 2017v2 + 2018, giới hạn này **không cản trở**
việc tái lập Hình 8a/9a của P2.

## Đã kiểm chứng

```
python 3.12.16 | numpy 2.0.2 | scipy 1.15.1 | scikit-learn 1.6.1
pandas 2.2.3   | matplotlib 3.10.0 | seaborn 0.13.2 | lightgbm 4.5.0
lief 0.16.6    | tensorflow 2.18.0
```

* import sạch: `tesseract.{evaluation,metrics,temporal,selection,rejection,spatial,loader,viz,transcendent}`,
  `transcend.{calibration,scores,thresholding,data}`, `ember`,
  `android_malware_detectors`, `hypercube.{temporal_luck.aut, stas.sampler}`
* `tesseract.metrics.aut` == `hypercube aut` (sai khác < 1e-12)
* TensorFlow nhận GPU `/physical_device:GPU:0`, matmul trên GPU chạy được
* **Chạy trọn pipeline TESSERACT trên dữ liệu mock**: `time_aware_train_test_split`
  (train 12 tháng / test 1 tháng, 24 kỳ) → `fit_predict_update(LinearSVC)` →
  `AUT(f1,24m) = 0.93`

Dung lượng `.venv`: **5.3 GB** (phần lớn là các wheel CUDA của TF).

## Dữ liệu mẫu trong `android_malware_detectors/examples/data/` (đã giải nén 2026-12-18)

Tổng 11 GB. Đã kiểm chứng nạp được bằng chính env này.

| File / thư mục | Nội dung | Số mẫu | % của D_T |
|---|---|---|---|
| `transcend_meta.json` | metadata (dex_date, markets, vt_detection…) | **259,230** | **100%** |
| `azoo.csv` | sha256 ↔ sha1 ↔ md5 + metadata | 259,230 | 100% |
| `drebin_dataset_dict_compressed.json` (1.2 GB) | dict `{sha256: {feature: 1}}` | 200,000 | 77.2% |
| `ramda_dataset_dir/` (254,853 file `.npy`) | vector `uint8` shape (379,) | 254,853 | 98.3% |
| `malscan_features_compressed_dir/` (50,000 `.npz`) | vector `float64` shape (21986,) | 50,000 | 19.3% |

**Quan trọng:** 200,000 và 50,000 là số tròn → đây là **tập con demo** mà tác giả cắt
ra cho notebook, không phải dữ liệu đầy đủ của thực nghiệm trong bài.

Hệ quả khi tái lập Bảng IV của P3 (cột D_T):

* **Drebin / DeepDrebin / HCC** — *không bị ảnh hưởng*. Ba mô hình này đều chạy trên
  không gian đặc trưng Drebin, mà ta đã có **đủ 259,230 mẫu** trong
  `midterm-project/transcendent-features/` (chính là tập của P2). Dùng tập đó thay
  cho file demo 200k.
* **RAMDA** — 98.3%, thiếu 4,377 mẫu. Sai lệch không đáng kể.
* **MalScan** — chỉ 19.3%. **Không đủ** để khớp µ=0.56 / σ=0.16 của Bảng IV. Muốn
  đầy đủ phải tự trích đặc trưng centrality từ APK (cần AndroZoo API key) hoặc xin
  tác giả.

### Lưu ý an toàn về `transcend_data.zip`

Archive này chứa đường dẫn `../android_benchmark_orig/data/meta_files/transcend_meta.json`
— tức là nó **ghi ra ngoài thư mục giải nén** (zip-slip). Đã giải bằng `unzip -j`
để bỏ toàn bộ đường dẫn lưu trong archive; file nằm đúng ở `data/transcend_meta.json`,
là vị trí các notebook tìm tới. Đã xác nhận không có gì rơi ra ngoài `data/`.
Ba file `.tar.xz` còn lại sạch (không có `../` hay đường dẫn tuyệt đối).

## Refactor giai đoạn 4 — và hai lỗi nó phơi ra (2026-12-22)

Yêu cầu: gom boilerplate của 12 script thực nghiệm. Trước khi sửa một dòng
nào, đã chụp 29 file CSV trong `results/` làm mốc và chạy lại 5 script rẻ để
biết chúng vốn có tái lập được chính output của mình hay không. **Bước này mới
là bước tìm ra vấn đề**, không phải bước refactor.

### Lỗi 1 — refactor giai đoạn 2 đã làm hỏng `plotting.py` suốt từ 00:51

Phép thay thế bằng regex ở giai đoạn 2 (tách `config` -> `config`/`theme`) đã
viết:

```python
from tesseract_repro import config                 # noqa: E402, theme
```

`theme` rơi vào phần **chú thích**, không vào danh sách import. Hậu quả:
`plotting.base_style()` ném `NameError`, kéo theo **7 script hình**
(exp02, 03, 05, 06, 07, 08, 09). Cùng lỗi còn một bản thứ hai ở exp10.

Vì sao không ai thấy trong suốt 18 tiếng:

* 53 test không có test nào **gọi** hàm vẽ — chỉ import module.
* Phép so md5 `LEDGER.csv` không đụng tới: sổ cái chỉ đọc JSON/CSV **đã nằm
  sẵn trên đĩa**, nó không chạy lại script nào.

Nói cách khác, bằng chứng tôi đưa ra ở giai đoạn 2 ("ledger md5 trùng tuyệt
đối, 46/46 test xanh") **không phủ phần mã đã hỏng**. Một phép kiểm chỉ có giá
trị trên đúng đường mã nó đi qua.

Rào mới, để loại cả lớp lỗi này chứ không chỉ một ca:

```python
def test_no_undefined_names_in_source():   # pyflakes trên src/tesseract_repro + experiments + tests
def test_plotting_entry_points_actually_run():   # base_style/save phải CHẠY
```

Rào này bắt lỗi ngay trong phiên: `reporting.emit` của tôi chú thích kiểu trả
về là `Path` mà quên import — pyflakes báo trước khi kịp commit.

### Lỗi 2 — lần thứ ba một script xoá kết quả của chính nó

Chạy `fig07_algorithm1.py` với tham số mặc định (1 hạt giống) **xoá mất 40
dòng** của hai hạt giống kia: `alg1-grid-drebin-tr2014.csv` từ 60 dòng còn 20.
Đó chính là dữ liệu chứng minh phát hiện "φ* bất ổn theo hạt giống". Khôi phục
được nhờ ảnh chụp đầu phiên.

Trước đó đã có hai ca cùng cơ chế: `tab01_bias_settings.py` (mất 12 ô Bảng 1) và cùng
khuôn `df.to_csv(path)` nằm ở **16 chỗ** trong `experiments/`. Nguyên nhân
chung: mỗi lần chạy sinh ra một **phần** của bảng, nhưng `to_csv` ghi như thể
nó là **toàn bộ** bảng.

Sửa tại gốc — `tesseract_repro/io.py`:

```python
io.write_csv(df, path, keys=["seed", "phi"])   # có khoá -> GỘP
io.write_csv(df, path)                          # không khoá -> ghi đè (cố ý)
io.merge_rows(df, path, keys)                   # chỉ gộp, để người gọi tự sắp xếp
```

Hai chi tiết bắt buộc, đều phát hiện bằng cách chạy thật chứ không bằng suy luận:

1. **Không sắp xếp theo khoá sau khi gộp.** Bản đầu có `sort_values(keys)`; nó
   đổi byte của mọi file đã có mà không đổi một con số nào, khiến phép đối
   chiếu "trước/sau" mất tác dụng ngay lần dùng đầu tiên.
2. **`pd.read_csv(..., float_precision="round_trip")`.** Bộ phân tích số thực
   mặc định của pandas không round-trip: `0.10222747059368344` đọc lại thành
   `0.1022274705936834`. Khoá gộp của exp05 là φ (số thực), nên sai một ULP
   biến "thay thế dòng cũ" thành "thêm dòng trùng" — lưới seed 0 phình từ 20
   lên 21 dòng. Bắt được vì đã đối chiếu từng byte với ảnh chụp.

### Phần refactor thật sự: bốn helper

| | dòng | thay cho |
|---|---|---|
| `tesseract_repro/cli.py` | 38 | 18/36 lần `add_argument` — bốn cờ `--model --seed --top-k --force` |
| `tesseract_repro/io.py` | 87 | 16 chỗ `df.to_csv(path)` |
| `plotting.panel/finish` | +30 | `base_style + plt.subplots + fig.legend + suptitle` ở 7 script |
| `reporting.emit` | +15 | `to_csv + print(df.to_string()) + print(path)` ở 11 script |

`finish` phải nhận `legend_y`/`title_y` chứ không được đặt cứng: bản đầu cố
định `-0.09` đã làm legend Hình 11 (3 panel) đè lên nhãn trục x — exp07 cần
`-0.13`, exp09 cần `-0.1` và `title_y=1.04`.

### Lỗi 3 — `results/` chứa số của HAI phiên bản mã khác nhau

Chạy lại `exp03` sau khi port, `fig3-drebin.csv` và `fig5-drebin.csv` ra khác
bản trên đĩa (tp 7246 -> 7245; F1 ô (train 0,75 / test 0,1) 0,4384 -> 0,4622).
Hai bước loại trừ:

1. **exp03 tất định.** Chạy lại lần hai bằng đúng mã đó: hai file **trùng từng
   byte**. Một thay đổi tất định không thể cho hai kết quả khác nhau, nên phần
   port không phải nguyên nhân.
2. **Chữ ký của khác biệt.** Mọi cột kích thước mẫu — `n_train`, `p`, `n`,
   `tot` — **giống hệt ở cả 10/10 dòng**; chỉ `tp`/`fp` đổi. Tức sampler chọn
   **cùng số lượng nhưng khác phần tử**.

Đó đúng là dấu vết của bản vá `tesseract_repro/sampling.py` (gieo cả `random` lẫn
`np.random`, mtime 19/12 22:57 — Phát hiện 4). Các file Drebin trên đĩa được
sinh **trước** bản vá đó; hai file DeepDrebin cùng thực nghiệm lại mang mtime
23:14 và 23:18, tức **sau**. Nói cách khác, Hình 3 và Hình 5 đã nằm trong
`results/` suốt ba ngày với **nhánh Drebin từ mã cũ và nhánh DeepDrebin từ mã
mới**, và không gì phát hiện ra.

*(Suy luận từ mtime: mtime cũ của hai file Drebin đã bị ghi đè khi chạy lại,
nên quan hệ trước/sau là suy ra chứ không đọc trực tiếp được.)*

Điều đáng nói không phải con số — sổ cái dựng lại sau đó vẫn **148 dòng, 0
dòng đổi trạng thái**, vì các dòng Hình 3/5 là kiểm xu hướng và xu hướng không
đổi. Điều đáng nói là **sổ cái không có khái niệm "dòng này do phiên bản mã
nào sinh ra"**. Nó đối chiếu số của ta với số bài báo, nhưng không đối chiếu
số của ta với chính mã của ta. Đây chính là *as-implemented lineage* (DMBOK
Ch12 §4.1) bị thiếu, lần này xảy ra với chính người đang viết bài phê bình về
nó.

Hướng xử lý (**chưa làm**): ghi `git describe` hoặc hash nội dung của
`src/tesseract_repro/` vào mỗi file kết quả, và để sổ cái cảnh báo khi các dòng của cùng
một hiện vật không cùng một hash. Chưa làm vì `codespace/` hiện **không phải
repo git** — cần `git init` trước, và đó là quyết định của chủ đồ án.

### Một cái bẫy lộ ra khi gom cờ: `--top-k` có HAI nghĩa

`exp01` khai `--top-k` mặc định `None` (= dùng toàn bộ 2.657.297 đặc trưng),
còn `exp08`/`exp11` mặc định `config.TOP_K_FEATURES` (= 10.000). Cùng một tên
cờ, hai nghĩa trái ngược. Chạy `exp01` không tham số cho AUT 0,4721; chạy
`exp08` không tham số thì đã là top-10k.

**Cố ý KHÔNG thống nhất trong đợt này.** Đổi mặc định của `exp01` sẽ đổi luôn
ý nghĩa của mọi lệnh đã ghi trong NOTES và đổi tên file kết quả
(`-full` <-> `-top10000`), tức là sửa dữ liệu lịch sử để cho đẹp mã. `exp01`
vì vậy giữ parser riêng; `tesseract_repro/cli.py` chỉ phục vụ 6 script dùng đúng một nghĩa.

### Kết quả đo — ước tính ban đầu của tôi SAI

Tôi dự đoán `experiments/` giảm từ 2.023 xuống ~1.650 dòng. Thực tế:

| | trước | sau |
|---|---|---|
| 10 script được port | 1.904 | 1.853 (**−51**) |
| `src/tesseract_repro` | 2.535 | 2.713 (**+178**) |

**Tổng số dòng TĂNG.** Lý do: phần lớn thứ trông như boilerplate không phải
logic trùng lặp — mỗi script có cờ riêng, nhãn riêng, tiêu đề riêng; gom lại
chỉ đổi chỗ chứ không bớt.

Vậy giá trị của giai đoạn 4 **không nằm ở số dòng**. Nó nằm ở chỗ: lỗi ghi đè
giờ chỉ còn **một** chỗ để sửa, và đã sửa; và `float_precision` chỉ còn một
chỗ để làm đúng. Nếu chỉ tính theo số dòng thì giai đoạn 4 là lỗ.

### Nghiệm thu

| phép kiểm | kết quả |
|---|---|
| pyflakes trên `src/tesseract_repro` + `experiments` + `tests` | sạch |
| `pytest` | **62/62** (46 -> 53 -> 62) |
| 28 file CSV so với mốc đầu phiên | **26 trùng từng byte**, 2 file khác do Lỗi 3 |
| sổ cái dựng lại | 148 dòng, **0 dòng đổi trạng thái** (khop 81 / lech 26 / khong_so 24 / thieu 17) |
| độ phủ hiện vật | 15/17 (thiếu Hình 8, Hình 9 — EMBER) |

Script đã port: exp03, exp04, exp05, exp06, exp07, exp08, exp09, exp10, exp11
(+ exp02 phần vẽ). **exp01 cố ý không port** (xem mục `--top-k` ở trên).
Chạy lại kiểm chứng được: exp02, exp03 (hai lần), exp05, exp06, exp09, exp11,
make_ledger. exp04, exp07, exp08, exp10 chưa chạy lại toàn phần — chỉ kiểm
bằng pyflakes, `--help`, và cho dữ liệu thật đi qua đúng đường mã mới
(exp04: gộp 4 ô vào bảng 16 ô, ra đúng bảng gốc).

## Việc còn lại trước khi chạy thực nghiệm thật

1. `experiments/` của `hypercube-ml` vẫn thiếu bundle dữ liệu — `reproduce_results.md`
   còn để placeholder `[url]` chưa điền; phần VTT và App Market chưa được công bố.
2. Đặc trưng MalScan đầy đủ (xem bảng trên).

---

## Refactor giai đoạn 5 — module hoá thật, không phải dọn chỗ (23/12/2026)

Bốn giai đoạn trước khử **trùng lặp**. Người dùng hỏi về **module hoá**, và
đó là việc khác. Giai đoạn này làm việc còn lại, trong một kho git mới khởi
tạo nên mỗi bước đảo ngược được.

### Chẩn đoán: cấu hình là biến toàn cục bị đóng băng

`tesseract_repro.config` bị 11/19 module import, và **12 chỗ** gán `default=config.X` ngay
tại `def` / `dataclass`. Python định trị tham số mặc định **một lần, lúc định
nghĩa hàm**. Hệ quả:

1. Gán `config.TOP_K_FEATURES = 5000` sau khi import **không có tác dụng gì**.
   Cấu hình trông như sửa được nhưng không sửa được.
2. Không chạy được hai cấu hình trong một tiến trình.
3. Test muốn đổi một tham số phải vá module toàn cục, và vết vá rò sang test
   khác theo thứ tự chạy.

Và hệ quả đã thực sự xảy ra: **`--top-k` mang hai nghĩa**.

| nơi | mặc định | nghĩa |
|---|---|---|
| `experiment.run` | `None` | không chọn đặc trưng |
| `experiment.run_static` | `10000` | chọn top-10k |
| `cli.standard_parser` | `10000` | chọn top-10k |

Giai đoạn 4 tôi chỉ **ghi chú** cái bẫy này rồi cố ý không port `exp01`. Đó là
né, không phải sửa. Gốc của nó là **hai bộ chạy song song** mỗi bộ tự chọn
mặc định riêng rồi trôi lệch — chứ không phải CLI.

### Đã sửa

`tesseract_repro/settings.py` — `Settings` là dataclass đông cứng, phân giải **lúc gọi**,
truyền xuống được, `.evolve()` tạo nhánh cục bộ. Kèm `UNSET`: cần một giá trị
"chưa nói gì" **khác** `None`, vì ở đây `None` có nghĩa thật (= toàn bộ đặc
trưng). Chính việc `None` phải gánh hai vai là cách `--top-k` mọc ra hai nghĩa.

`config.py` cũng **thôi gọi `mkdir()` lúc import**. Một thư viện không nên
chạm hệ tệp khi chỉ được import — `--help` và một lượt thu thập test cũng
không nên tạo thư mục.

### Bốn tầng, và một test cưỡng chế chúng

```
0  paper/ (reference, grids) + settings     dữ liệu thuần
1  core/  (config io cli theme plotting)    hạ tầng
2  ml/    (models features sampling experiment tuning conformal datasets/)
3  report/(reporting ledger/)
```

Điểm quan trọng không phải bốn thư mục — mà là `tests/test_layering.py`: nó
đọc **AST** của từng file và đổ nếu có phụ thuộc đi ngược lên tầng trên. Bố
cục thư mục chỉ là gợi ý; Python vui vẻ cho `core/io.py` import
`report/ledger` và tạo vòng phụ thuộc mà không ai thấy. Dùng AST chứ không
regex là có lý do: trong chính lần refactor này, regex của tôi bỏ sót đúng ba
dạng — import thụt lề trong thân hàm, import nhiều dòng trong ngoặc, và
`# noqa` bám đuôi. Phải sửa ba lượt mới sạch.

Phân tầng xanh ngay lần chạy đầu (31 test), nghĩa là cách chia tầng khớp với
cấu trúc phụ thuộc vốn có chứ không phải áp đặt.

### Tên script theo hiện vật

`exp01…exp11` mang **đúng không** thông tin: `exp05` dựng Hình 7 *và* Bảng 3,
`exp07` dựng Hình 10 *và* 11, `exp10` không dựng hiện vật nào của P2. Muốn
biết script nào vẽ Hình 10 thì phải `grep`.

Tiền tố file kết quả (`exp01-`, `exp07-`, `exp11-`) **giữ nguyên có chủ ý**:
nó là mã định danh lần chạy, nằm cả trong tên file lẫn trong `run.name` bên
trong JSON. Buộc nó vào tên file nguồn nghĩa là mỗi lần đổi tên script phải
viết lại 44 file kết quả và cả ruột của chúng.
`tests/test_provenance.py` ghi lại quyết định này và canh nó.

### Rào thứ hai: sổ cái phải trỏ tới mã còn tồn tại

Cột `command` là lời hứa "chạy lệnh này sẽ ra lại con số kia", và lời hứa ấy
**chưa từng được kiểm**. Lần refactor này đổi tên cả 11 script; sót một chỗ
`sed` là 146/148 dòng trỏ vào hư không mà không ai báo.
`test_provenance.py` đóng hẳn lỗ đó. Lỗ còn lại — Lỗi 3, `results/` chứa số
của hai phiên bản mã — cần đóng dấu phiên bản vào từng file kết quả, nay
**làm được** vì `codespace/` đã là kho git.

### Nghiệm thu

| phép kiểm | kết quả |
|---|---|
| pytest | **97/97** (62 → 93 → 97) |
| pyflakes | sạch |
| chạy lại ĐẦY ĐỦ `fig03_05_spatial_bias --model drebin` sau bước 1+2 | `fig3-drebin.csv`, `fig5-drebin.csv` **không đổi một byte** |
| chạy lại fig01 + fig13 + make_ledger sau bước 3 | không file số liệu nào đổi |
| sổ cái sau khi tách `ledger.py` | tập 148 dòng **khớp từng ô**; chỉ thứ tự đổi |
| sổ cái sau khi đổi tên script | **mọi cột trừ `command` giống hệt**; 146 dòng đổi tên lệnh |

### Số dòng lại tăng — lần thứ hai

| | trước | sau |
|---|---|---|
| `src/tesseract_repro` | 2.713 | **3.094** |
| `experiments` | 1.969 | 1.984 |
| `tests` | ~700 | **990** |

Giai đoạn 4 tôi đã dự đoán sai theo hướng này một lần và báo lại; lần này tôi
không dự đoán giảm. Phần tăng ở `src/tesseract_repro` gần như toàn bộ là `settings.py` và
các docstring giải thích *vì sao*; phần tăng ở `tests` là hai rào mới. Cái
mua được không phải ít dòng hơn, mà là: cấu hình sửa được thật, phụ thuộc
không đi ngược được nữa, và hai lớp lỗi cũ (ghi đè kết quả, sổ cái trỏ sai)
nay có test chặn.

## Refactor giai đoạn 6 — `experiments/` (23/12/2026)

Giai đoạn 5 module hoá **thư viện** và dừng ở cửa `experiments/`. Hậu quả:
`Settings` là một đối tượng truyền được, nhưng không script nào dùng nó.

### Ba khuyết tật, đo được chứ không cảm tính

**1. Ba quy ước dòng lệnh trong cùng một thư mục.** 6/12 script dùng
`cli.standard_parser`, 4 script tự dựng `argparse.ArgumentParser`, 2 script
không nhận tham số nào (kể cả `--help`). Nghĩa là `--force` của `fig07` và
`--force` của `fig12` là hai đoạn mã riêng — đúng cơ chế đã sinh ra lỗi
`--top-k` hai nghĩa.

**2. Logic thư viện nằm trong script.** Ba hàm trùng lặp:

| hàm | ở đâu | chuyển về |
|---|---|---|
| `_run_or_load` — chạy-hoặc-nạp-cache | `fig07`, `fig10_11`, **hai lược đồ tên khác nhau** | `ml.experiment.run_cached()` |
| `_slice` / `_slice_year` — 3 dòng y hệt | `fig03_05`, `fig07` | `ml.sampling.slice_years()` |
| `_aut` / `_aut_over` — AUT trên n kỳ đầu | `probe`, `fig07` | `report.reporting.aut_over()` |

**3. `core/config.py` tự ghi "đừng thêm gì mới vào đây" mà 11/12 script vẫn
đọc qua nó.** Nặng hơn cả thẩm mỹ: `config` làm `_ST = defaults()` **lúc
import**, nên nó chụp một bản cứng. Ai đọc `config.RESULTS_DIR` thì
`settings.set_defaults(...)` không còn tác dụng — tức `Settings` vô hiệu
đúng ở nơi nó cần có hiệu lực nhất.

20 chỗ trong `experiments/` tự ghép `config.RESULTS_DIR / f"{tag}.json"`.
Đó cũng là lý do sâu của **Lỗi 3**: quy tắc đặt tên file kết quả không có
một chủ sở hữu nào.

### Đã làm

- `io.result_path(filename)` — tầng 1, nơi **duy nhất** biết `results/` ở đâu,
  phân giải **lúc gọi**. `experiment.result_path(run_name)` uỷ thác cho nó.
- `experiment.run_cached(ds, cfg, force=…)` — gộp hai bản `_run_or_load`.
- `sampling.slice_years`, `reporting.aut_over` — hết trùng lặp.
- `reporting.emit` và `Results.save` thôi dùng `config`; `ml/experiment.py`
  và `report/reporting.py` nay **không import `config`** nữa.
- `cli.standard_parser` thêm `seed_default` / `top_k_default` theo quy ước
  UNSET. Cần thiết: `fig06` phải giữ mặc định `None` vì ở đó hai cờ ấy quyết
  định **tên file kết quả** — mặc định 10000 sẽ biến `exp01-drebin-top10000`
  thành `…-seed0`, đổi tên chính đường cơ sở mà bốn script khác nạp lại.
- Cả 12 script qua `cli.standard_parser`; `argparse` biến mất khỏi
  `experiments/`.
- Dọn 6 cảnh báo pyflakes tồn đọng và bỏ `sys.path.insert(...)` trong
  `probe_timestamp_axis` (bản cài editable đã lo việc đó từ lâu).

### Một đính chính

Trước đây tôi báo "pyflakes sạch". Sai: sạch chỉ đúng với test
`test_no_undefined_names_in_source`, nó **lọc riêng lỗi undefined name**.
pyflakes đầy đủ vẫn còn 6 cảnh báo (import thừa, f-string không placeholder)
có từ trước. Đã đối chiếu với bản commit cũ để chắc không phải do đổi tên
sinh ra, và nay đã dọn hết.

### Nghiệm thu

| phép kiểm | kết quả |
|---|---|
| pytest | **139/139** (102 → 139) |
| pyflakes `src` + `experiments` + `tests` | **sạch lần đầu tiên** |
| `--help` của cả 12 script | chạy được |
| mặc định CLI của `fig06`/`fig07`/`tab01`/`fig13` | **không đổi** (kiểm bằng cách chặn `parse_args`) |
| chạy lại fig01 + fig13 + make_ledger | không file số liệu nào đổi |
| chạy lại ĐẦY ĐỦ `fig03_05_spatial_bias --model drebin` | *(xem dòng dưới)* |

### Rào mới: `tests/test_script_conventions.py`

Ba quy ước trên nay là test, không phải lời nhắc: không `ArgumentParser`
trong `experiments/`, không import `core.config`, không tự ghép đường dẫn
`results/`.

### Số dòng

| | trước | sau |
|---|---|---|
| `src/tesseract_repro` | 3.094 | 3.169 |
| `experiments` | 1.984 | **1.928** |
| `tests` | 990 | **1.156** |

Lần đầu `experiments/` ngắn đi, nhưng tổng vẫn tăng: phần tăng nằm ở rào
chắn và ở docstring giải thích *vì sao*.

## Giai đoạn 7 — chuyển toàn bộ chú thích trong mã sang tiếng Anh

Yêu cầu: comment, docstring, log message **trong mã** sang tiếng Anh. Tài liệu
(`README.md`, `NOTES.md`, `src/vendor/VENDOR.md`, `vendor-reference/README.md`)
giữ tiếng Việt — chúng là bài phân tích, không phải mã.

Phạm vi đã chọn gồm cả **mức C**: những chuỗi tiếng Việt *chảy vào `results/`*
cũng đổi. Đây là phần duy nhất chạm tới dữ liệu đã sinh, nên làm bằng cách di
trú tại chỗ: **chỉ đổi dòng tiêu đề và các ô mô tả, không đụng một ô số nào.**

| file kết quả | đổi |
|---|---|
| `exp10-drebin-compare.csv` | `nhanh,mo_ta,ky_test` → `arm,description,test_periods`; 3 ô mô tả dịch |
| `exp10-timestamp-shift.csv` | `truc,nam,ty_le_mw` → `axis,year,mw_rate` |
| `fig11-{drebin,deepdrebin}.csv` | `n_train_cuoi` → `n_train_final` |
| `table4-phistar-drebin.csv` | `n_train_dau,n_train_cuoi` → `n_train_start,n_train_final` |

Từ vựng sổ cái cũng đổi theo: `khop/lech/khong_so/thieu` →
`match/mismatch/no_number/missing`, `Hình`/`Bảng`/`Phụ lục` →
`Figure`/`Table`/`Appendix`. Việc đổi làm bằng regex có biên từ
`(?<![A-Za-z_])…(?![A-Za-z_])` để không chạm vào `preprocessing`, `reproduce`…

### Ký hiệu toán KHÔNG dịch

`σ̂`, `φ*_F1`, `τ`, `E_max`, `µ` giữ nguyên ở cả mã lẫn `results/`. Chúng là ký
hiệu của bài báo, không phải tiếng Việt; dịch chúng sẽ làm mất liên kết với
Bảng 3 và Bảng 4.

### Một lỗi do chính việc dịch gây ra

Dịch thông điệp lỗi làm hỏng các khẳng định `pytest.raises(match=...)` còn trỏ
vào chuỗi tiếng Việt. Năm chỗ, đều ở `tests/test_pipeline.py`:

| `match=` cũ | mới |
|---|---|
| `"thiếu cột khoá"` | `"key columns"` |
| `"model không rõ"` | `"unknown model"` |
| `"không chia hết"` | `"not divisible"` |
| `"không tìm thấy mảng JSON"` | `"no JSON array found"` |
| `"không nằm trong kiểm kê"` | `"not in the inventory"` |

Bài học nhỏ nhưng đúng chủ đề đồ án: **một chuỗi ký tự vừa là thông điệp cho
người đọc vừa là khoá đối sánh của máy** thì mọi lần sửa chữ đều là sửa hợp
đồng. Đây chính là lý do `tests/test_provenance.py` tồn tại cho cột `command`.

### Nghiệm thu

| phép kiểm | kết quả |
|---|---|
| `grep` dấu tiếng Việt trong `src/` + `experiments/` + `tests/` | **0 dòng** |
| pyflakes `src/tesseract_repro` + `experiments` + `tests` | sạch |
| pytest | **139/139** |
| `--help` của cả 12 script | chạy được |
| chạy lại `make_ledger` | 148 dòng, `match 81 / mismatch 26 / no_number 24 / missing 17` — **phân bố không đổi** |
| chạy lại `fig01_dataset_overview` | mọi file trong `results/` **giống từng byte** |
| chạy lại `probe_timestamp_axis --part probe` | `exp10-timestamp-shift.csv` **giống từng byte** sau khi đổi tên cột (phép gộp theo khoá `axis,year` hoạt động đúng) |

### Hệ quả không lường: 15 file PNG

Dịch nhãn trục và chú giải nghĩa là **mọi hình phải vẽ lại**, nếu không
`results/` sẽ lẫn 1 hình tiếng Anh với 14 hình tiếng Việt. 10 hình vẽ lại được
ngay vì script của chúng đọc kết quả đã cache (`run_cached`, hoặc chỉ đọc
JSON).

Bốn hình còn lại — `fig3-*`, `fig5-*` — thuộc về phép quét tốn hàng giờ, và
`fig12-drebin` phải huấn luyện lại mô hình ICE. Cả hai script đều **đã ghi đủ
số liệu ra CSV**; chỉ là không có đường nào vẽ lại từ đó. Đã thêm cờ
`--replot` cho cả hai:

```bash
python experiments/fig03_05_spatial_bias.py --model drebin --replot
python experiments/fig12_rejection.py --replot
```

Đây không phải tiện ích vặt. Không có nó thì **sửa một cái nhãn cũng buộc
phải sinh lại con số**, mà lần sinh lại nào cũng có thể lệch (xem độ bất ổn
của `φ*`). Tách "vẽ" khỏi "tính" là cách giữ cho hình và số không bao giờ đến
từ hai lần chạy khác nhau — đúng Lỗi 3 mà đồ án này theo đuổi.

Kiểm chứng: sau `--replot`, cả năm hình vẽ lại trong khi **không file CSV/JSON
số liệu nào thay đổi**, và các xu hướng in ra trùng khít số đã ghi từ trước
(Precision(mw) 0,692→0,995; F1(mw) 0,474→0,530; Recall(mw) 0,352→0,731).

## Giai đoạn 8 — cây thư mục cho `results/`

```
results/
├── LEDGER.csv        chỉ mục, ở gốc
├── LEDGER.md
├── runs/      44 JSON   một file = một lượt experiment.run()
├── tables/    27 CSV    bảng số đối chiếu với bài báo
└── figures/   15 PNG
```

### Vì sao gom theo loại file, không gom theo hiện vật

`figure06/`, `table03/`… là lựa chọn hiển nhiên và đọc dễ hơn, nhưng không
trụ được trước dữ liệu thật: riêng `exp01-drebin-top10000` nuôi Hình 2,
Hình 6, Bảng 2, đường 0 % của Hình 11, Hình 13 **và** đường cơ sở của Hình 12.
Gom theo hiện vật thì hoặc nhân sáu bản, hoặc chọn một chỗ tuỳ tiện — mà
"chọn tuỳ tiện rồi im lặng" đúng là thứ đồ án này phê bình.

Trong dự án này ba loại file trùng khít ba vai trò: JSON luôn là bản ghi máy
của một lượt chạy, CSV luôn là bảng số để đối chiếu, PNG luôn là hình. Quy
tắc vì thế chỉ cần một dòng theo đuôi file, không có chỗ cho tranh cãi.

### Chi phí: một hàm

`io.result_path` đã là nút thắt duy nhất từ Bước 6 — `plotting.save`,
`experiment.result_path`, `reporting.emit`, `ledger/row.py`, `make_ledger`
đều đi qua nó. Thêm `bucket_of()` vào đó là xong, **không script nào phải
sửa**. Đây là lợi tức trực tiếp của Bước 6; nếu 20 chỗ còn tự ghép
`config.RESULTS_DIR / …` thì lần đổi bố cục này đã là 20 chỗ sửa.

Sổ cái lưu **tên file trần** (`fig3-drebin.csv`) chứ không lưu đường dẫn, nên
148 dòng `source`/`command` không phải viết lại. `make_ledger` chạy lại cho
`LEDGER.csv` **không đổi một ký tự**.

### Hai test cũ tự mã hoá bố cục phẳng

Chúng đổ ngay khi di chuyển, và đó là điều tốt — nhưng cách sửa thì có hai, và
tôi chọn cách không lặp lại sai lầm:

| test | trước | sau |
|---|---|---|
| `test_run_id_prefixes_are_decoupled_from_script_names` | `(ROOT/"results").glob("exp*.json")` | `io.result_path("probe.json").parent.glob(...)` |
| `test_plotting_entry_points_actually_run` | `out.parent == config.RESULTS_DIR` | `out == io.result_path("_pytest_smoke.png")` |

Viết `results/figures` vào test là mã hoá bố cục lần thứ hai; hỏi
`io.result_path` thì lần đổi sau không phải sửa test nào.

### Nghiệm thu

| phép kiểm | kết quả |
|---|---|
| pytest | **151/151** (139 + 12 test bố cục) |
| pyflakes | sạch |
| `make_ledger` | `LEDGER.csv` không đổi một ký tự |
| `fig13_cumulative`, `fig03_05 --replot` | chạy được, ghi đúng `results/figures/` |
| di chuyển | 86 file bằng `git mv`, giữ lịch sử |

### Nợ còn lại, có tên

`results/tables/table1-drebin-seeds.csv` **không script nào sinh ra được** —
`grep` toàn `experiments/` và `src/` không ra. Tôi đã thử viết test "mọi file
phải tái sinh được" nhưng cột `source` của sổ cái dùng cả glob
(`exp05-drebin-tr2014-*.json`) lẫn chỗ trống `—`, và 34 file trung gian hợp lệ
cũng không được trích dẫn; test như vậy sẽ thành một danh sách miễn trừ dài,
tức là vô dụng. Ghi lại thành nợ, không giả vờ đã rào.

## Bảng 1 chứa số của hai phiên bản mã — Lỗi 3, trong file của chính tôi

Khi chạy lại `tab01_bias_settings.py --model drebin` bằng mã sau refactor:

| | kết quả |
|---|---|
| 12 ô của ba bố trí **tĩnh** | **đổi hết** |
| 4 ô **10-fold** | khớp tuyệt đối |
| chạy lần hai | **giống từng byte** lần một |

Mã hiện tại tất định, mà bản lưu lại khác ⇒ **bản lưu mới là bản không tái
lập được**.

### Nguyên nhân

`sampling.to_mw_rate` gieo **cả hai** RNG (`random.seed` + `np.random.seed`).
Đó là bản vá cho Phát hiện 8 — `tesseract/spatial.py` rút mẫu bằng
`random.sample` của thư viện chuẩn và dòng `random.seed(33)` ở dòng 257 bị
chú thích.

Các ô **tĩnh** trong file đã commit được tính **trước** bản vá ấy, nên chúng
là một lần rút ngẫu nhiên. Các ô **10-fold** được tính **sau**, nên tái lập
được. Hai nửa nằm chung một file vì `io.write_csv(..., keys=[...])` gộp theo
khoá qua nhiều lần chạy.

Điều mỉa mai đáng ghi: cơ chế gộp theo khoá được tôi thêm vào để **chống mất
dữ liệu** (sự cố `exp05` xoá mất hai hạt giống), và chính nó cho phép trộn hai
phiên bản mã vào một bảng mà không để lại dấu vết.

### Ba con số cho cùng một đại lượng

| nguồn | "số ô Bảng 1 khớp ±0,05 (Drebin)" |
|---|---|
| NOTES.md §"Bảng 1 hoàn tất…" (12-20) | 11/16 |
| `table1-drebin.csv` đã commit | 13/16 |
| **chạy lại tất định (12-23)** | **12/16** |

Chỉ con số cuối tái lập được. Hai con số kia được giữ lại trong tài liệu này
làm vật chứng, không xoá.

### Ô lật

`temporally_consistent, Ts=10%, Tr=90%`: 0,378 → **0,333** so với 0,39 của
bài. Lệch −0,012 → −0,057, vượt ngưỡng ±0,05.

### Phần kết luận cũ **vẫn đứng vững**

Ô `temporally_inconsistent, Ts=90%, Tr=90%`: ta được 0,936 (trước 0,947) so
với 0,49 của bài, lệch 0,446. Cả ba lý do cho thấy 0,49 là lỗi in đều không
phụ thuộc con số chính xác của ta.

### `table1-deepdrebin.csv` gần như chắc chắn dính cùng lỗi

Nhưng vì DeepDrebin bất định trên GPU nên **không phân biệt được** phần nào do
thiếu gieo hạt, phần nào do phần cứng. Một lý do nữa để bật
`enable_op_determinism()` trước khi đụng tới nó.

### Việc cần làm

Đóng dấu **hash phiên bản mã** vào từng file kết quả. Đây là lần thứ hai Lỗi 3
xuất hiện, và lần này nó im lặng suốt ba ngày. Git đã có từ 12-23 nên không
còn lý do hoãn.

## Ghi thiết bị vào `environment` (2026-12-23)

Trước bản vá này mỗi file kết quả chỉ ghi `{python, numpy, scipy,
scikit-learn, tensorflow}`. Không đủ, và dự án đã trả giá hai lần để biết:

* **DeepDrebin**: cùng mã, cùng hạt giống, cùng phiên bản thư viện, ra
  AUT(F1,48m) = 0,4662 trên CPU so với 0,4879 và 0,4922 trên Tesla T4 —
  khoảng cách **rộng hơn** khoảng cách giữa số của ta và số của bài báo.
* **Hình 2c**: chạy lại mất 5,5 giờ trong khi `duration_s` của bản lưu ghi
  2,30 giờ. Tôi **không chứng minh được** bản lưu chạy trên thiết bị nào, nên
  không phân biệt được "mã sai" với "phần cứng khác".

Hệ quả chung: một kết quả không khai thiết bị thì **không kiểm được bằng cách
chạy lại**, vì lệch thật và đổi phần cứng trông giống hệt nhau.

### Các trường mới

| trường | ghi khi nào |
|---|---|
| `device` | luôn luôn — `cpu` hoặc `gpu` |
| `cpu_count` | luôn luôn |
| `cuda_visible_devices` | khi biến môi trường có đặt, **kể cả chuỗi rỗng** |
| `omp_num_threads`, `mkl_num_threads`, … | khi được ghim |
| `op_determinism` | khi mô hình chạy qua TensorFlow |
| `gpu_count`, `gpu_name`, `compute_capability` | khi thực sự dùng GPU |

### Ba quyết định đáng ghi

**1. `device` nói run **đã dùng** gì, không nói máy **có** gì.** `_environment`
phải `import tensorflow` để lấy số phiên bản, mà việc import đó tự nó làm GPU
"hiện ra" với tiến trình. Nếu đọc "có GPU" thành "run này dùng GPU" thì mọi
kết quả LinearSVC đều bị đóng dấu `device: gpu` — một dòng provenance **tệ hơn
không có**, vì nó đọc như sự thật. Nên `models.uses_tensorflow()` khai báo rõ
mô hình nào đi qua TF, đặt ngay cạnh registry.

**2. Chuỗi rỗng của `CUDA_VISIBLE_DEVICES` phải sống sót.** `""` nghĩa là *có*
GPU nhưng bị giấu đi có chủ ý — khác hẳn máy không có GPU, và chính khác biệt
đó quyết định con số có tái lập được hay không. Dễ mất vì nó falsy.

**3. `op_determinism` thà nói `unknown` còn hơn nói sai.** TF 2.18 có hàm bật
nhưng **không có getter công khai**; phải đọc
`tensorflow.python.framework.config.is_op_determinism_enabled()`. Nếu TF dời
nó đi, trả `unknown`. Một chữ `false` sai sẽ che mất một bảo đảm có thật.

**4. Số thread nằm trong provenance** vì nó cố định **thứ tự cộng dồn dấu phẩy
động**. Cùng một run ghim 8 thread và trải trên 96 thread không có nghĩa vụ
khớp nhau ở các chữ số cuối. Đây cũng là lý do tôi **không** đặt
`OMP_NUM_THREADS` khi chạy lại Hình 2c, dù máy dùng chung: giới hạn thread là
tự tạo thêm một biến lạ.

### Giới hạn

Các file kết quả **đã có** không có những trường này và sẽ không có, trừ khi
chạy lại. Chúng vẫn là "không biết thiết bị". Bản vá chặn vết thương chứ không
chữa lành phần đã mất.

Còn nợ: **đóng dấu hash phiên bản mã** vào từng file kết quả — mảnh còn thiếu
của Lỗi 3.

## Đóng dấu phiên bản mã vào file kết quả (2026-12-23)

Nửa còn thiếu của Lỗi 3. Trường `environment` trả lời *chạy trên máy nào*;
trường `code` mới trả lời *chạy bằng mã nào*.

```json
"code": {"hash": "5bdbe2376d5b45cf", "git_commit": "595bf6cccaf3", "dirty": "false"}
```

### Băm file, không tin commit

`hash` là SHA-256 của **mọi `.py`** dưới `src/` và `experiments/`, cả đường
dẫn lẫn nội dung (nên đổi tên module cũng tính là đổi mã). Không dùng mã
commit làm gốc, vì commit **không nói gì về sửa đổi chưa commit** — và dự án
này đã chạy thực nghiệm trên cây làm việc đi trước HEAD rồi.

`dirty` là trường quan trọng nhất. Một mã commit gắn lên run chạy trên cây đã
sửa là **lời hứa giả**: không ai checkout lại được đúng mã đó. Nên nó được
ghi thẳng ra, và `survey()` **không bao giờ** xếp run `dirty` vào nhóm
"current" dù hash có trùng.

### `tests/` và `NOTES.md` cố tình nằm ngoài

Nếu sửa một đoạn văn mà mọi kết quả hoá "cũ" thì cờ staleness thành thứ không
ai đọc, và con dấu thành vô dụng. Có test giữ điều này.

### Phải có người đọc, nếu không chỉ là trang trí

`report/provenance.py` → `survey()` chia `results/runs/` làm ba nhóm:
*current* / *from other code* / *unstamped*. `make_ledger.py` in một dòng.
Hiện tại:

```
Code provenance (5bdbe2376d5b45cf): 0 current, 0 from other code, 44 unstamped, of 44 runs
```

Trung thực: **44/44 chưa đóng dấu**. Con dấu chặn Lỗi 3 từ đây về sau, không
hồi tố. Nhóm *stale* không có nghĩa là *sai* — phần lớn `results/` là mã cũ
và tái lập chính xác; nó có nghĩa là **chưa kiểm**, và phân biệt "sai" với
"chưa kiểm" chính là chủ đề của cả đồ án.

8 test mới. Toàn bộ 167/167 pass, pyflakes sạch.

## Probe: số luồng CPU có làm đổi kết quả không? (2026-12-23)

Sinh ra từ việc Hình 2c chạy lại không khớp: AUT 0,419376 → 0,413583, trong
khi bản gốc dùng **16 luồng** còn lần chạy lại dùng mặc định. Số luồng cố
định **thứ tự cộng dồn dấu phẩy động**, nên đó là lời giải thích đủ — nhưng
một cơ chế hợp lý **không phải là một phép đo**, và hôm nay dự án đã một lần
trả giá vì coi trí nhớ là bằng chứng.

### Thiết kế: phép đối chứng mới là điểm mấu chốt

Mỗi mức luồng chạy **hai lần**. Không có lần hai thì chênh lệch giữa 16 và 32
luồng **không quy được** cho số luồng, vì chưa biết hai lần chạy cùng cấu
hình có khác nhau hay không.

```
within = |run2 − run1| tại CÙNG mức luồng   → có tái lập không?
across = độ tản của run 1 qua các mức luồng → số luồng có ảnh hưởng không?
```

Mỗi phép đo chạy **tiến trình riêng**: kích thước thread pool đọc từ biến môi
trường lúc numpy/OpenBLAS/TF import lần đầu, đặt bên trong tiến trình đang
chạy là đã muộn. Đặt cả 5 biến, bỏ sót một cái là để thư viện đó tự chọn.

### Kết quả — Drebin, top-10k

| luồng | run 1 | run 2 |
|---|---|---|
| 1 | 0,495268 | 0,495268 |
| 8 | 0,495369 | 0,495369 |
| 16 | 0,495007 | 0,495007 |
| 32 | 0,495349 | 0,495349 |
| 64 | 0,496177 | 0,496177 |

```
within = 0,000000      across = 0,001170
```

**Mỗi mức luồng tái lập hoàn hảo; các mức khác nhau thì bất đồng.** Số luồng
là một phần cấu hình của thực nghiệm, không phải chi tiết vận hành.

### Phát hiện 15 — probe nhận diện được số luồng của một run không ghi số luồng

`exp01-drebin-top10000.json` đã lưu có AUT = **0,496177**, trùng **chính xác
đến chữ số cuối** với mức 64 luồng, lệch 0,000000. Bốn mức kia đều lệch.

Tức là: từ một con số duy nhất, ta **suy ngược ra được** tham số mà file
không hề ghi. Đây vừa là bằng chứng cơ chế, vừa là minh hoạ cho việc một bậc
tự do không được ghi lại vẫn để lại dấu vết trong kết quả — đúng khoảng cách
*As Designed* / *As Implemented Lineage* (DMBOK Ch12 §4.1).

### Đính chính một tuyên bố của tôi

Suốt phiên tôi nói "Drebin tất định". **Chính xác hơn: Drebin tất định *tại
một số luồng cố định*.** Mọi lượt xác minh Drebin hôm nay đều dùng cùng mức
mặc định, nên tất cả khớp tuyệt đối — các kết luận đó **vẫn đứng**, nhưng
chúng đứng trên một điều kiện mà lúc đó tôi không biết mình đang dựa vào.

### Độ lớn

0,00117 **nhỏ hơn** dung sai sổ cái (±0,05) và nhỏ hơn khoảng cách tới bài
báo, nên không lật đổ kết luận nào. Nhưng nó khác không, đo được, và là
**cùng một cơ chế** với độ lệch 0,0058 lớn gấp 5 lần của DeepDrebin ở Hình
2c — hợp lý, vì DeepDrebin là nhân ma trận dày float32, nhạy hơn hẳn đại số
thưa của liblinear.

### Còn thiếu

Nhánh DeepDrebin của probe. Chạy trên CPU nên sẽ tranh băng thông với Hình 2c
đang chạy — để sau.

## Probe số luồng — nhánh DeepDrebin (2026-12-24)

| luồng | run 1 | run 2 |
|---|---|---|
| 1 | 0,469801 | 0,469801 |
| 8 | 0,466837 | 0,466837 |
| 16 | 0,470842 | 0,470842 |
| 32 | 0,458847 | 0,458847 |
| 64 | 0,466232 | 0,466232 |

```
within = 0,000000      across = 0,011995
```

### DeepDrebin nhạy hơn Drebin **10,3 lần**

`across`: Drebin 0,001170 → DeepDrebin 0,011995. Khớp dự đoán: nhân ma trận
dày float32 chia cho nhiều luồng thì thứ tự cộng dồn thay đổi nhiều hơn hẳn
đại số thưa của liblinear.

### Phát hiện 16 — số luồng giải thích được độ lệch của Hình 2c

| phép so | chênh |
|---|---|
| top-10k: 16 luồng − 64 luồng | **+0,004610** |
| Hình 2c (toàn đặc trưng): 16 luồng − mặc định | **+0,005793** |

**Cùng dấu, cùng bậc độ lớn.** Bản lưu 16 luồng cao hơn bản chạy lại, đúng
chiều và đúng cỡ mà probe dự đoán ở một không gian đặc trưng hoàn toàn khác.
Hình 2c **không** phải bằng chứng mã sai: nó là bằng chứng một tham số cấu
hình không được ghi lại.

### Hai xác nhận chéo

1. Mức 64 luồng cho **0,466232**, trùng **chính xác** giá trị của phép thử
   tất định CPU làm trước đó (lúc ấy dùng mặc định). Vậy "mặc định" trên máy
   96 nhân hành xử như 64 luồng — khớp với Phát hiện 15 bên Drebin, nơi bản
   lưu `exp01-drebin-top10000` cũng trùng mức 64.
2. `within = 0` ở cả 5 mức **khẳng định lại** kết quả CPU cũ thay vì mâu
   thuẫn với nó. DeepDrebin tất định trên CPU; cái bất định là GPU.

### Thang bậc các nguồn sai khác, đo được hết

| nguồn | độ lớn AUT |
|---|---|
| chạy lại, cùng mọi thứ, trên CPU | **0** |
| đổi số luồng CPU (Drebin) | 0,0012 |
| đổi số luồng CPU (DeepDrebin) | 0,0120 |
| **đổi thiết bị CPU ↔ GPU (DeepDrebin)** | **~0,0260** |
| chạy lại trên GPU, cùng hạt giống | 0,0043 |
| *(tham chiếu)* khoảng cách tới bài báo | ~0,02–0,07 |

Hai dòng in đậm là điểm chính của cả đồ án: **thiết bị và số luồng — hai thứ
không bài báo nào trong lĩnh vực này báo cáo — gây sai khác cùng cỡ hoặc lớn
hơn chính đại lượng đang được công bố.**

---

## Hình 2c chạy lại ở đúng cấu hình đã ghi (24-12) — Phát hiện 17

### Lỗi 4 — launcher sống ngoài kho thì mục rữa cùng kho

`fig2c.sh` nằm ở thư mục tạm. Bước 6 đổi tên mọi script thực nghiệm; nó không
được đổi theo, nên vẫn trỏ tới `exp01_decay_and_tau.py` đã không còn. Tệ hơn,
lần chạy lại ngày 23-12 không dùng nó mà gõ tay lại biến môi trường từ trí
nhớ, và chỉ đặt **một** trong ba:

```
fig2c.sh gốc:  OMP_NUM_THREADS=16  TF_NUM_INTRAOP_THREADS=16  TF_NUM_INTEROP_THREADS=2
gõ lại:        OMP_NUM_THREADS=16  (hết)
```

TensorFlow **không** đọc `OMP_NUM_THREADS` cho pool intra-op của nó, nên nó
thả ~96 luồng trong khi OMP ghìm 16 — 619 thread tranh nhau. Chín giờ tính
toán rơi vào một cấu hình thứ ba, không so được với bản lưu lẫn lần chạy mặc
định. Đã huỷ, không dùng.

Bản vá: launcher vào kho thành `experiments/fig2c_cpu16.sh`, kèm hai test
chặn đúng hai nửa của sự cố — launcher chỉ được trỏ tới `.py` còn tồn tại, và
pin một biến luồng thì phải pin cả ba. Cả hai test đã được kiểm chứng bằng
cách dựng lại từng lỗi; cả hai đều đổ.

### Kết quả: tái lập bit-level ở toàn bộ 2.657.297 đặc trưng

| | bản lưu 21-12 02:03 | chạy lại 24-12 20:20 |
|---|---|---|
| AUT(F1,48m) | 0,419376 | **0,419376** |
| AUT(Pr,48m) | 0,736184 | **0,736184** |
| AUT(Rec,48m) | 0,307776 | **0,307776** |
| 29 chuỗi metrics | — | **0/29 khác** |
| F1 theo tháng | — | **48/48 trùng tuyệt đối** |

Ba trường duy nhất khác: `created`, `environment` (thêm các trường xuất xứ
mới), và `duration_s`.

### Phát hiện 17 — ghim thiết bị + ba pool luồng + seed + hash mã là **đủ**

Đây là nửa xây dựng của luận điểm. Trước đó ta chỉ chứng minh được *vấn đề*
có thật (đổi luồng → đổi số, 0,0120). Giờ chứng minh được *bản vá* hoạt động:
cùng ngần ấy trường xuất xứ, lớp đầu 531.459.400 tham số, cách nhau 3,5 ngày,
tái lập không sai một bit.

### Hệ quả phụ: `duration_s` không phải trường so sánh được

Hai lần chạy giống hệt nhau về số nhưng lệch **3,7 lần** thời gian:

| lần | cấu hình luồng | duration_s |
|---|---|---|
| bản lưu 21-12 (máy rảnh, gần nửa đêm) | 16/16/2 | 8.282 s — 2h18 |
| chạy lại 23-12 | mặc định ~64 | 20.268 s — 5h38 |
| chạy lại 24-12 (máy bận) | 16/16/2 | **30.807 s — 8h33** |

Sáng 24-12 tôi coi khoảng chênh 3,9 lần giữa dòng 1 và dòng 3 là "bất thường
chưa giải thích được" và ngờ rằng bản lưu có thể khác về cấu trúc, thậm chí
chạy trên GPU. **Giả thuyết đó sai.** Số trùng tuyệt đối chứng minh bản lưu
đúng là CPU 16/16/2 như ghi chú dòng 482 đã nói; toàn bộ khoảng chênh là tải
máy của hàng xóm.

Bài học cho phần quản lý dữ liệu: `duration_s` đo *máy*, không đo *thực
nghiệm*. Nó thuộc nhật ký vận hành, không thuộc xuất xứ dùng để đối chiếu.
Ngược lại, ghim số luồng cố định thứ tự chia shard của TF **bất kể** máy chạy
nhanh hay chậm — nên tốc độ không ảnh hưởng số học.

### Thang bậc các nguồn sai khác — bản chốt

| nguồn | độ lớn AUT | đo ở đâu |
|---|---|---|
| chạy lại, cùng cấu hình luồng, CPU | **0** | top-10k *và* toàn 2,66 triệu đặc trưng |
| tải máy khác nhau 3,7 lần | **0** | Hình 2c, 21-12 vs 24-12 |
| đổi số luồng CPU (Drebin) | 0,0012 | probe |
| đổi số luồng CPU (DeepDrebin) | 0,0120 | probe |
| chạy lại trên GPU, cùng hạt giống | 0,0043 | exp01 |
| **đổi thiết bị CPU ↔ GPU (DeepDrebin)** | **~0,0260** | exp01 |
| *(tham chiếu)* khoảng cách tới bài báo | ~0,02–0,07 | sổ cái |

---

## Hai probe chốt (25-12) — Phát hiện 18, 19, và một đính chính

### Phát hiện 18 — `enable_op_determinism()` thật sự cứu được GPU

`experiments/probe_gpu_determinism.py`, DeepDrebin top-10k, seed 0, T4:

| nhánh | lần 1 | lần 2 | \|lệch\| | thời gian |
|---|---|---|---|---|
| determinism **off** (đối chứng) | 0,485403 | 0,497632 | **0,012229** | 222 s |
| determinism **on** | 0,474533 | 0,474533 | **0,000000** | 336 s |

Nhánh `off` là thứ làm cho kết quả có nghĩa: nó chứng minh probe **nhìn thấy
được** tính bất định. Nếu thiếu nó, `within(on) = 0` không phân biệt được với
hai lần chạy tình cờ trùng nhau. TF tự báo `op_determinism=true` ở nhánh on
(đọc qua getter riêng, không tin cờ của chính ta).

Precision và recall cũng trùng tuyệt đối, không riêng F1.

**Giá của tính tất định: ×1,51 thời gian.** Đây là con số thực hành: kết luận
của đồ án không phải "đừng dùng GPU" mà là "bật cờ này, ghi lại nó, và trả
thêm 51% thời gian".

### Phát hiện 19 — hạt giống là nguồn sai khác **lớn nhất**, gấp 4 lần mọi thứ khác

`experiments/probe_seed_sensitivity.py`, CPU 16 luồng (cấu hình đã chứng minh
tất định bit-level), DeepDrebin top-10k:

| seed | AUT(F1,48m) sạch | bộ cũ trên GPU (19-12) |
|---|---|---|
| 0 | 0,470842 | 0,492203 |
| 1 | 0,473864 | 0,523890 |
| 2 | 0,524730 | 0,519425 |
| 3 | 0,524110 | 0,500526 |
| **biên độ** | **0,053888** | 0,031688 |

Đối chứng cài sẵn: seed 0 trả về **0,470842**, khớp probe luồng ở 16 luồng
**đúng từng chữ số** (gap 0,000000). Hai probe độc lập xác nhận lẫn nhau.

Phát hiện 2 trước đây phải rút lại một phần vì biên độ 0,0317 lẫn nhiễu GPU.
Đo sạch xong thì nó **không những được phục hồi mà còn mạnh hơn**: 0,0539.
Bỏ nhiễu GPU đi, biên độ *tăng* — hai bộ chỉ là hai lần rút thăm khác nhau,
và lần rút trên GPU tình cờ hẹp hơn.

**Hệ quả nặng nhất của cả đồ án.** P2 công bố DeepDrebin AUT(F1,48m) = 0,49
như một con số đơn. Biên độ do **riêng hạt giống** của ta là 0,054 — trải từ
0,47 tới 0,52. Con số công bố của bài báo nằm **lọt trong** dải nhiễu hạt
giống của chính nó. Không có khoảng tin cậy, không có số seed, không có số lần
lặp, nên không cách nào biết 0,49 là trung tâm của phân phối hay một lần rút
thăm may mắn.

(Bốn seed phân thành hai cụm: {0; 1} ≈ 0,471–0,474 và {2; 3} ≈ 0,524. Với
n = 4 thì đây là quan sát, không phải kết luận.)

### Đính chính — "lệch thiết bị ~0,0260" là tôi **nói quá**

Con số 0,0260 lấy từ CPU 0,466232 so với GPU 0,492203. Nhưng probe hôm nay
cho thấy GPU khi tắt determinism dao động trong **0,485403–0,497632**, và
0,492203 nằm **lọt trong** dải đó. Tức là tôi đã so một giá trị CPU cố định
với **một lần rút thăm** của GPU, rồi gọi hiệu số là "khoảng cách thiết bị".

Đo lại khi **cả hai phía đều tất định**:

| so sánh | lệch |
|---|---|
| GPU (determinism on) 0,474533 vs CPU 16 luồng 0,470842 | **0,003691** |
| GPU (determinism on) 0,474533 vs CPU 64 luồng 0,466232 | **0,008301** |

Khoảng cách thiết bị thật là **0,004–0,008**, nhỏ hơn con số tôi đưa ra
khoảng **3–7 lần**. Nó vẫn khác 0 — `device` vẫn phải nằm trong xuất xứ — và
nó vẫn phụ thuộc số luồng bên CPU, nên không tồn tại một "hiệu số thiết bị"
duy nhất. Nhưng nó **không** phải nguồn sai khác lớn như tôi đã trình bày.

### Thang bậc các nguồn sai khác — bản đã sửa

| hạng | nguồn | độ lớn AUT | đo ở đâu |
|---|---|---|---|
| 1 | **hạt giống** | **0,0539** | probe seed, CPU 16 luồng |
| 2 | GPU chạy lại, determinism off | 0,0122 | probe GPU det, nhánh đối chứng |
| 2 | số luồng CPU (DeepDrebin) | 0,0120 | probe luồng |
| 3 | thiết bị CPU ↔ GPU (cả hai tất định) | 0,0037–0,0083 | probe GPU det + probe luồng |
| 4 | số luồng CPU (Drebin) | 0,0012 | probe luồng |
| 5 | chạy lại, cùng cấu hình, CPU | **0** | top-10k và toàn 2,66 triệu đặc trưng |
| 5 | chạy lại, GPU, determinism **on** | **0** | probe GPU det |
| 5 | tải máy khác nhau 3,7 lần | **0** | Hình 2c, 21-12 vs 24-12 |
| — | *(tham chiếu)* khoảng cách tới bài báo | 0,02–0,07 | sổ cái |

Luận điểm trung tâm, phát biểu lại cho đúng với số liệu:

> **Nguồn sai khác lớn nhất không phải phần cứng mà là hạt giống — 0,054, cùng
> bậc với toàn bộ khoảng cách giữa bản tái lập của chúng tôi và bài báo. Ba
> nguồn còn lại (số luồng, nhiễu GPU, thiết bị) cộng lại vẫn nhỏ hơn nó. Cả
> bốn đều có thể đưa về 0 bằng những trường siêu dữ liệu mà không bài báo nào
> trong lĩnh vực này ghi lại, cộng một cờ TensorFlow và 51% thời gian.**

### Nợ đã biết — hash mã quá thô

`make_ledger.py` giờ báo `exp01-deepdrebin-full.json` là "from other code",
chỉ vì tôi thêm hai file probe mới. `_code_hash()` băm **toàn bộ** `src/` và
`experiments/`, nên một script không liên quan cũng làm mọi kết quả cũ trông
như đã cũ. Cách đúng là băm theo tập module mà run đó thực sự import. Ghi
nhận là nợ, không sửa trong phạm vi đồ án.

---

## EMBER §5.1 chạy trên toàn bộ dữ liệu công khai (25-12) — Phát hiện 20–25

Bài báo không công bố cách lấy mẫu tập con EMBER của nó. Thay vì bỏ Hình 8a/9a,
ta chạy trên **toàn bộ** phần công khai và nói rõ đây là thí nghiệm trên tập
cha, không phải tái lập con số.

### Dữ liệu — index và vector hoá

| | |
|---|---|
| index toàn bộ hai bản phát hành | 2.100.000 dòng, quét 20 GB trong **2 ph 14** |
| lọc nhãn ≠ −1 và `appeared` ∈ 2017–2018 | 725.652 benign / 800.000 malware |
| sau khử trùng lặp chéo bản | **700.000 / 800.000 = 1.500.000** |
| vector hoá 1.500.000 × 2.381 float32 | 14,29 GB, **175,6 giây**, 16 tiến trình |
| lưới thời gian | **24 tháng = 3 huấn luyện + 21 test** |

Index không parse JSON: chỉ khớp regex trong 512 byte đầu mỗi dòng, nơi cả
`sha256`, `appeared`, `label` đều nằm trước trường `histogram`.

### Phát hiện 20 — bộ trích đặc trưng EMBER không chạy trên sklearn hiện hành

`ember/features.py` dòng 192 truyền **một chuỗi** vào `FeatureHasher(
input_type="string")`, vốn đòi iterable *của các chuỗi*. Chính tác giả viết
đúng dạng `[[...]]` ở các dòng 381/383/385 ngay bên dưới.

sklearn < 1.0 **không báo lỗi** mà lặng lẽ duyệt từng **ký tự**; sklearn ≥ 1.2
ném `ValueError`. Ta chạy sklearn 1.7, nên không vá thì chết ở mẫu đầu tiên.

Hai bản vá hợp lý cho ra **hai tập đặc trưng khác nhau**:

| bản vá | hành vi | 50 chiều `entry_name_hashed` |
|---|---|---|
| `[list(entry)]` ← ta chọn | băm từng ký tự | trùng sklearn cũ, tức trùng vector EMBER đã sinh |
| `[[entry]]` | băm cả tên mục | khác hẳn |

> Tái lập §5.1 **bắt buộc** phải vá mã bên thứ ba; bản vá đó không được mô tả ở
> đâu; và việc chọn bản vá nào làm đổi định nghĩa đặc trưng. Đây đúng là khoảng
> cách *As Designed Lineage* ↔ *As Implemented Lineage* (DMBOK Ch12 §4.1).

### Phát hiện 21 — tập con của bài không đạt được từ dữ liệu công khai

Quét cạn **32 tổ hợp**: hợp của bốn split EMBER (2017v2/train, 2017v2/test,
2018/train, 2018/test) × có/không lọc năm × có/không khử trùng lặp.

| | benign | malware |
|---|---|---|
| bài công bố | 255.499 | 148.231 |
| tổ hợp gần nhất (hai tập test) | 200.000 | 200.000 |
| **khoảng cách L1 nhỏ nhất** | **107.268 mẫu** | |

Bài giữ 35,2 % benign nhưng chỉ 18,5 % malware — hai tỉ lệ khác nhau, nên cũng
không phải một phép cắt ngẫu nhiên đồng nhất.

Lưu ý loại trừ: câu *"labeled as having 40+ VirusTotal AV detections"* ở §5.1
**không** phải bộ lọc bổ sung — đó là định nghĩa nhãn `label=1` sẵn có của
EMBER, nên không giải thích được khoảng trống.

### Phát hiện 22 — 25.652 mẫu nằm trong cả hai bản phát hành

Tất cả đều benign, nhãn và `appeared` nhất quán. Bài §5.1 nói ghép EMBER 2017 v2
với EMBER 2018 và **không nhắc khử trùng lặp**. Ghép thẳng thì cùng một file nhị
phân vừa được huấn luyện vừa được kiểm thử, và mọi đếm theo tháng bị thổi lên.

### Thiết kế bốn nhánh

| nhánh | φ huấn luyện | δ test | vai trò |
|---|---|---|---|
| `natural` | 0,4913 (tự nhiên) | tự nhiên 33–66 % | xu hướng có tồn tại không |
| `sigma` | 0,4913 (tự nhiên) | 0,3672 | **đối chứng thật** của Thuật toán 1 |
| `paper-rate` | **0,25** | 0,3672 | đối chiếu trực tiếp với 0,80 |
| `tuned` | φ\* từ Thuật toán 1 | 0,3672 | sau tinh chỉnh |

`sigma` và `paper-rate` **không** thay thế được nhau. σ̂ của bài tình cờ bằng
0,25, nên hai con số 0,80/0,83 của bài là "σ̂" và "φ\*". Khối huấn luyện của ta
có σ̂ = 0,491, nên ép φ = 0,25 **là bắt chước điểm xuất phát của bài**, không
phải σ̂ của ta. Đo độ lợi của Thuật toán 1 so với nó là đo độ lợi của một bước
tinh chỉnh đã được áp sẵn.

### Kết quả — AUT(F1, 21 tháng)

| nhánh | AUT(F1) | AUT(Pr) | AUT(Rec) | bài báo |
|---|---|---|---|---|
| `natural` | 0,9133 | 0,9242 | 0,9052 | — |
| `sigma` | 0,8832 | 0,8678 | 0,9054 | — |
| `paper-rate` | **0,8744** | 0,8999 | 0,8539 | **0,80** |
| `tuned` (φ\*=0,25) | 0,8744 | 0,8999 | 0,8539 | 0,83 |

### Điều khớp — xu hướng của §5.1 tái lập chính xác

Cả bốn nhánh đều sụt mạnh ở **kỳ 10 = tháng 1/2018**, đúng tháng §5.1 gọi tên
("the F1-score decline post-January 2018"). Recall sụt sâu hơn Precision, cũng
đúng như bài mô tả. Trên tập lớn gấp 3,7 lần tập của bài, **luận điểm định tính
đứng vững**.

### Phát hiện 23 — khoảng trống lấy mẫu đáng 0,0744 AUT

Giao thức giống hệt (3 tháng huấn luyện, 21 kỳ, GBDT với tham số đọc từ chính
`ember_model_2018.txt`), cả hai tỉ lệ ép đúng hai con số §5.1 nêu. Biến duy nhất
còn khác là **thành phần mẫu**.

> `paper-rate` = 0,8744 so với 0,80 của bài. **+0,0744 chính là cái giá của việc
> không công bố danh sách mẫu, tính bằng AUT.**

Phụ: cưỡng chế C3 đáng **0,0301** (0,9133 → 0,8832). `natural` và `sigma` chỉ
khác nhau ở tỉ lệ test, nên khoảng cách này là C3 và không gì khác. Bài chỉ lập
luận bằng lời rằng EMBER "lend credence to its adherence to constraint C3".

### Phát hiện 24 — Thuật toán 1 chọn φ\* = 0,25, và làm **tệ đi** trên tập test

Lưới φ trên tháng 1/2017, kiểm trên tháng 2–3 (đã ép về σ̂):

| φ | AUT(F1) trên tập kiểm |
|---|---|
| 0,656 (σ̂ tháng 1) | 0,9238 ← xuất phát |
| 0,20 | 0,9583 |
| **0,25** | **0,9609 ← đỉnh** |
| 0,50 | 0,9438 ← giá trị bài công bố |
| 0,95 | 0,5767 |

Trên **tập kiểm**, tinh chỉnh có vẻ thắng lớn: 0,9238 → 0,9609, **+0,0371**.
Trên **tập test**, nó thua: 0,8832 → 0,8744, **−0,0088**, trong khi bài công bố
**+0,03**.

> Thuật toán 1 ở đây **khớp quá mức cửa sổ kiểm**. Độ lợi nó hứa trên hai tháng
> kiểm không chuyển được sang 21 tháng test, và dấu thì ngược.

Đây là lần thứ **ba** cùng một kiểu hỏng, ở ba chỗ độc lập:

| nơi đo | miền | bài công bố | ta đo |
|---|---|---|---|
| Hình 7, sáu bảng | Android | 6/6 cải thiện | 1 cải thiện, 2 vô hiệu, 3 xấu đi |
| Bảng 4, dòng Rejection | Android | +0,021 | **−0,0431** |
| Hình 9a | Windows PE | +0,03 | **−0,0088** |

Hai miền, hai bộ phân loại, hai họ đặc trưng hoàn toàn khác nhau. Không thể quy
cho một lỗi cài đặt ở một chỗ.

### Phát hiện 25 — "trước khi tinh chỉnh" của hai bên không cùng một thí nghiệm

σ̂ khối huấn luyện của ta là **0,491**; của bài là **0,25** (bài tự gọi 0,25 là
"the original φ on the training data"). Chênh gấp đôi, và nó lại là hệ quả của
Phát hiện 21. Nghĩa là ngay cả cột "before" trong bảng của bài cũng không so
sánh trực tiếp được với bất cứ thứ gì dựng từ dữ liệu công khai.

Trùng hợp đáng ghi: Thuật toán 1 chạy trên dữ liệu công khai hội tụ về **đúng
0,25** — con số bài lấy làm điểm xuất phát.

### Hai kiểm tra phụ, đều đạt

**Tất định.** `tuned` và `paper-rate` có cùng cấu hình (φ = 0,25, seed 0) và cho
kết quả **trùng khít 21/21 kỳ** ở cả bốn chỉ số. LightGBM với `deterministic` +
`force_row_wise` + seed ghim là tất định trên CPU.

**Căn hàng vector.** 25 dòng ngẫu nhiên, trích lại độc lập từ JSONL gốc:
**0/25 lệch**, không dòng nào toàn 0.

### Lỗi 5 lần này — launcher luôn thoát mã 0

Cả ba launcher kết thúc bằng `echo "---- end rc=$? ..."`, nên mã thoát của
script là mã thoát của `echo`. Lần chạy nhánh `tuned` đầu tiên in `rc=1` trong
log nhưng **báo thành công** cho bên gọi. Nếu không mở log ra đọc thì đã tưởng
nhánh đó chạy xong.

Đã sửa cả ba (`rc=$?` … `exit $rc`) và thêm test chặn tái phạm, đã
mutation-verify: gỡ `exit $rc` khỏi một launcher thì đúng test đó đỏ.

Đáng ghi vào báo cáo hơn lỗi datetime đi kèm: đây là một hệ thống *as-implemented*
**báo cáo sai về chính nó** — đúng chủ đề của đồ án.

### Sổ cái — thêm cột `sign_flip`

Dòng "gain from Algorithm 1" (−0,0088 so với +0,03) ban đầu được chấm `match`,
vì `TOL_AUT = 0,05` hiệu chỉnh cho **mức** AUT đang nuốt trọn một đại lượng vốn
đã là **hiệu**, và có dấu ngược. Đã thêm:

- `Row.tol` — dung sai riêng từng dòng; dòng độ lợi dùng 0,01
- `Row.sign_flips()` + cột `sign_flip` trong `LEDGER.csv` — dung sai chỉ nói được
  "xa bao nhiêu", không nói được "lệch về phía nào"

Cột mới lập tức lôi ra **một trường hợp thứ hai đã nằm sẵn trong sổ cái**:
Bảng 4 Drebin, −0,0431 so với +0,021.

### Độ phủ

**17/17 tạo tác của P2 đã có số.** Hình 8 và Hình 9 chuyển từ `missing` sang có
giá trị ở nhánh ember; nhánh hidost vẫn `missing` (Hidost không có bản tải công
khai, kiểm 2026-12-17). Sổ cái 198 dòng.

---

## Đổi tên: "sổ cái" → traceability matrix (2026-12-29)

Khi soạn quy ước thuật ngữ cho bài viết, phát hiện ba term trong bản nháp là
**vay mượn của chuyên ngành khác**, và "sổ cái" là chỗ nặng nhất:

| bản nháp | vay từ | term đúng |
|---|---|---|
| sổ cái | kế toán | **traceability matrix** |
| hiện vật / tạo tác *(dùng lẫn hai từ)* | khảo cổ, bảo tàng | **artifact** |
| độ đặc hiệu | chẩn đoán y khoa | **recall (gw)** |

Không chỉ sai ngành — "sổ cái" còn bỏ phí một term đúng. Thứ tạo tác này nối
mỗi con số bài báo công bố → giá trị ta đo → file nguồn → lệnh sinh ra nó.
Đó đúng định nghĩa *traceability matrix* trong software/requirements
engineering, và traceability cùng họ khái niệm với *lineage* (DMBOK Ch12 §4.1),
nên gọi đúng tên thì artifact tự neo vào khung lý thuyết của báo cáo thay vì
là một ẩn dụ đi mượn.

**Đã đổi trong mã, không chỉ trong bài viết.** Nếu tên trong văn bản lệch tên
trong repo thì đó chính là một lỗi lineage — đúng thứ báo cáo phê phán.

```
results/LEDGER.csv                  -> results/TRACEABILITY.csv
results/LEDGER.md                   -> results/TRACEABILITY.md
src/tesseract_repro/report/ledger/  -> .../report/traceability/
experiments/make_ledger.py          -> experiments/make_traceability.py
```

Kèm theo: fixture `ledger_df` → `traceability_df`, ba tên test, và toàn bộ
docstring/comment. `git mv` nên lịch sử từng file giữ nguyên.

Nghiệm thu: **201 test xanh**, pyflakes sạch trên `src/tesseract_repro/`,
`tests/`, `experiments/`; dựng lại matrix cho **đúng 200 dòng, 17/17 artifact,
90 khớp / 40 lệch / 65 no_number / 5 missing** — không ô nào đổi.

**Các mục nhật ký phía trên vẫn dùng tên cũ.** Đó là chủ ý: chúng ghi việc đã
xảy ra vào thời điểm đó. Sửa lại thành tên mới sẽ làm bản ghi nói sai về quá
khứ của chính nó.

### Một lỗi môi trường lộ ra nhân tiện

`pytest` báo một lỗi **không liên quan đến việc đổi tên**:
`ModuleNotFoundError: No module named 'hypercube'`. Nguyên nhân: thư mục
`midterm-project/` đã được đổi tên thành `brainstorm/`, trong khi hai gói cài
chế độ editable (`hypercube-ml`, `android_malware_detectors`) vẫn giữ đường dẫn
tuyệt đối cũ trong `__editable___*_finder.py` ở site-packages.

Đáng ghi lại vì nó đúng chủ đề: **một liên kết trỏ tới đường dẫn tuyệt đối,
không ai kiểm, mục đi lúc nào không biết** — cùng một lớp lỗi với hai URL 404
trong mục Availability của P2, chỉ khác là lần này xảy ra trong chính repo của
người đi phê phán.
