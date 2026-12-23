# Mã nguồn bên thứ ba (vendored)

Ba package dưới đây **không phải tôi viết** — chép nguyên trạng từ upstream để
`codespace/` tự chứa, không phụ thuộc vào `midterm-project/`.

| Package | Nguồn | Commit | Ngày | Số chỗ mã ta import |
|---|---|---|---|---|
| `tesseract/` | `s2labres/tesseract-ml` (bản release kèm P2) | `05132c83` | 2024-04-25 | **25** |
| `ember/` | `elastic/ember` | `d97a0b52` | 2022-08-23 | 2 |

`transcend/` (`s2labres/transcendent-release`, `dc62d501`) **đã chuyển ra
`vendor-reference/`**: không một dòng nào trong dự án import nó. Để nó ở đây
đồng nghĩa với việc nó import được — một gói không bao giờ chạy mà lại sẵn
sàng để import là cái bẫy. Lý do giữ nó ghi ở `vendor-reference/README.md`;
ranh giới do `tests/test_vendor_boundary.py` cưỡng chế.

## `tesseract/` — module nào thực sự được dùng

| module | số lần | dùng để |
|---|---|---|
| `metrics` | 15 | AUT, AUT có cửa sổ τ, `error_rate` — mọi con số chính |
| `temporal` | 4 | chia train/test theo thời gian, kiểm C1 |
| `transcendent` | 2 | đối chiếu bộ đánh giá conformal |
| `spatial` | 1 | `downsample_to_rate` (Hình 3, 5, Bảng 1) |
| `selection` | 1 | học chủ động, huấn luyện lại (Hình 10, 11) |
| `evaluation` | 1 | `fit_predict_update` — vòng chạy cuốn chiếu |
| `mock` | 1 | dữ liệu giả cho test |

Bảy trên mười bốn module. Sáu module còn lại (`loader`, `plot_utils`,
`rebalancing`, `rejection`, `utils`, `viz`) không dùng nhưng **giữ nguyên
gói**: đây là bản phát hành của tác giả, cắt bớt là mất khả năng đối chiếu
"ta chạy đúng mã họ phát hành".

## Sửa đổi duy nhất so với upstream

`tesseract/metrics.py` — 3 dòng, cho numpy 2:

```python
_trapz = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
```
thay cho `np.trapz(...)` ở hàm `aut()` (dòng ~61) và
`aut_with_observation_window()` (dòng ~113).

`np.trapz` ở numpy 2.0.2 vẫn chạy nhưng phát `DeprecationWarning`; bản numpy sau
sẽ gỡ hẳn. Đã kiểm chứng: sau khi sửa, `tesseract.metrics.aut` cho kết quả
**trùng khít** `hypercube.temporal_luck.aut.aut` (dùng `np.trapezoid`), sai khác
< 1e-12.

Ngoài ra **không đụng gì khác**. Mọi thay đổi hành vi đều nằm ở `tesseract_repro/`, không ở đây —
để con số sinh ra còn so được với bài báo.

## Cảnh báo `ember/`

`ember/features.py` `import lief` ở cấp module. Ta chạy lief 0.16.6 (upstream ghim
0.9.0, không có wheel cho Python 3.12). Đường `.jsonl → vector` không đụng lief nên
chạy tốt; đường trích đặc trưng từ **file PE thô** thì hỏng (`lief.not_found` đã bị
gỡ từ lief 0.15). Ta chỉ dùng đường thứ nhất.
