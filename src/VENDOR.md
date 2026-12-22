# Mã nguồn bên thứ ba (vendored)

Ba package dưới đây **không phải tôi viết** — chép nguyên trạng từ upstream để
`codespace/` tự chứa, không phụ thuộc vào `midterm-project/`.

| Package | Nguồn | Commit | Ngày |
|---|---|---|---|
| `tesseract/` | `s2labres/tesseract-ml` (bản release kèm P2) | `05132c83` | 2024-04-25 |
| `transcend/` | `s2labres/transcendent-release` | `dc62d501` | 2023-12-08 |
| `ember/` | `elastic/ember` | `d97a0b52` | 2022-08-23 |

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

Ngoài ra **không đụng gì khác**. Mọi thay đổi hành vi đều nằm ở `p2/`, không ở đây —
để con số sinh ra còn so được với bài báo.

## Cảnh báo `ember/`

`ember/features.py` `import lief` ở cấp module. Ta chạy lief 0.16.6 (upstream ghim
0.9.0, không có wheel cho Python 3.12). Đường `.jsonl → vector` không đụng lief nên
chạy tốt; đường trích đặc trưng từ **file PE thô** thì hỏng (`lief.not_found` đã bị
gỡ từ lief 0.15). Ta chỉ dùng đường thứ nhất.
