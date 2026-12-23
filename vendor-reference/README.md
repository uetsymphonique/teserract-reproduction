# Mã bên thứ ba giữ để **tham khảo**, không để chạy

Thư mục này **không nằm trên đường import**. Đó là chủ ý, không phải sơ suất:
mọi thứ ở đây là vật chứng cho lập luận về khả năng tái lập của P2, không
phải phụ thuộc của thực nghiệm. Mã chạy thật nằm ở `src/vendor/`.

`tests/test_vendor_boundary.py` cưỡng chế ranh giới này: nếu một ngày nào đó
mã trong `src/` import thứ gì ở đây, test sẽ đổ.

## `transcend/`

| | |
|---|---|
| Nguồn | `s2labres/transcendent-release`, commit `dc62d501`, 2023-12-08 |
| Kích thước | 1.863 dòng, 5 file `.py` |
| Được import bởi mã của ta | **không, một lần nào** |

### Vì sao giữ

Nó gần như trùng nội dung với `src/vendor/tesseract/transcendent.py` — hai bản
phát hành khác nhau của cùng một phòng lab. Thứ đáng giá là **cả hai bản đều
gieo hạt RNG từ `os.urandom`**:

```
vendor-reference/transcend/thresholding.py:419   for l in os.urandom(10): seed += l
src/vendor/tesseract/transcendent.py:1129        for l in os.urandom(10): seed += l
```

Trong `find_random_search_thresholds_with_constraints_discrete` (bắt đầu ở
dòng 358 của `thresholding.py`), chú thích ngay trên dòng ấy nói rõ lý do:
"as this method is called from multiprocessing, we want to make sure each
process has a different seed".

Nghĩa là ngưỡng từ chối của TRANSCENDENT **không tái lập được theo thiết kế**,
và điều đó đúng ở *hai* bản phát hành độc lập chứ không phải một sơ suất lẻ.
Xoá thư mục này là xoá vế thứ hai của bằng chứng.

### Vì sao không để chung với `src/vendor/`

Đặt nó cạnh `tesseract/` và `ember/` khiến `import transcend` chạy được. Một
gói không bao giờ nên được thực thi mà lại sẵn sàng để import là cái bẫy: lần
sau có người dùng nhầm nó thay cho `tesseract.transcendent` thì không gì cản.
