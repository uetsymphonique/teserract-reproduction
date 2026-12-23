"""Tập Android 259,230 mẫu của P2 (không gian đặc trưng Drebin).

Nguồn: `data/android-259k/extended-features-{X,y,meta}.json`.

Vì sao có lớp này thay vì gọi thẳng `tesseract.loader.load_features`:

1. **Parse theo luồng.** Bản gốc gọi `json.load()` trên file X 1,68 GB, dựng
   259.230 dict chứa ~27 triệu mục rồi mới đưa vào `DictVectorizer` — toàn bộ
   cây đối tượng Python nằm trong RAM cùng lúc. Ở đây ta duyệt từng bản ghi một
   và dựng thẳng mảng CSR, nên bộ nhớ đỉnh chỉ còn phần từ điển + CSR.
2. **Cache.** Làm một lần rồi ghi ra `cache/` dạng sparse `.npz`; các lần sau nạp
   trong vài giây. Đây là điểm nghẽn lớn nhất khi chạy lặp nhiều thực nghiệm.
3. **Tên đặc trưng nạp trễ.** Xem `_read_feature_names` — chỗ này từng là lỗi
   nổ 120 GB.
4. **Kiểm tra bất biến.** Khẳng định đúng 259.230 / 26.387 mẫu ngay lúc nạp, nên
   dữ liệu hỏng bị phát hiện ở đây chứ không phải sau ba tiếng huấn luyện.
"""
from __future__ import annotations

import gzip
import json
import logging
import shutil
import time
from array import array
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Iterator

import numpy as np
import scipy.sparse as sp

from tesseract_repro.paper import reference
from tesseract_repro.core import config

log = logging.getLogger(__name__)

# Tăng số này khi đổi cách vector hoá, để cache cũ tự động bị bỏ qua.
CACHE_VERSION = 1

_CHUNK = 1 << 22          # 4 MiB mỗi lần đọc
_SEPARATORS = " \t\r\n,"


@dataclass
class Dataset:
    """Một tập dữ liệu nhận biết thời gian, đã vector hoá.

    `feature_names` nạp trễ: 2,66 triệu tên, ~150 MB chuỗi, mà hầu hết thực
    nghiệm không đụng tới. Chỉ đọc khi thực sự được truy cập.
    """

    X: sp.csr_matrix          # (n_samples, n_features), float32, nhị phân 0/1
    y: np.ndarray             # (n_samples,) int8 — 1 = malware
    t: np.ndarray             # (n_samples,) object — datetime.datetime
    name: str = "android-259k"
    _names: np.ndarray | None = field(default=None, repr=False)
    _names_path: Path | None = field(default=None, repr=False)

    def __len__(self) -> int:
        return self.X.shape[0]

    @property
    def feature_names(self) -> np.ndarray:
        if self._names is None:
            if self._names_path is None:
                raise AttributeError("tập dữ liệu này không kèm tên đặc trưng")
            self._names = _read_feature_names(self._names_path)
        return self._names

    @property
    def n_malware(self) -> int:
        return int((self.y == 1).sum())

    def summary(self) -> str:
        yrs = sorted({d.year for d in self.t})
        return (
            f"{self.name}: {len(self):,} mẫu × {self.X.shape[1]:,} đặc trưng "
            f"(nnz={self.X.nnz:,})\n"
            f"  malware={self.n_malware:,} "
            f"({self.n_malware / len(self):.1%})  "
            f"goodware={len(self) - self.n_malware:,}\n"
            f"  thời gian: {min(self.t):%Y-%m} → {max(self.t):%Y-%m} "
            f"({len(yrs)} năm: {yrs})"
        )


def load(*, force_rebuild: bool = False, verify: bool = True) -> Dataset:
    """Nạp tập 259K, ưu tiên cache.

    Args:
        force_rebuild: bỏ qua cache, parse lại từ JSON gốc.
        verify: khẳng định số mẫu/malware khớp con số P2 công bố.
    """
    cache = config.CACHE_DIR / f"android-259k-v{CACHE_VERSION}"
    if cache.is_dir() and not force_rebuild:
        log.info("nạp từ cache %s", cache)
        ds = _read_cache(cache)
    else:
        log.info("chưa có cache — dựng từ JSON gốc (chạy một lần, vài phút)")
        ds = _build()
        _write_cache(ds, cache)

    if verify:
        _verify(ds)
    return ds


# --------------------------------------------------------------------------
# duyệt JSON theo luồng
# --------------------------------------------------------------------------
def iter_json_array(path: Path, chunk_size: int = _CHUNK) -> Iterator[dict]:
    """Duyệt từng phần tử của một mảng JSON mà không nạp cả file vào RAM.

    Dùng `json.JSONDecoder.raw_decode` trên một buffer trượt: tại mỗi thời điểm
    chỉ giữ phần chưa tiêu thụ cộng một chunk. Không phụ thuộc vào cách file
    được xuống dòng hay thụt lề, và vẫn là parser JSON đúng chuẩn — khác với
    việc tự đếm dấu ngoặc.
    """
    decoder = json.JSONDecoder()
    with open(path, encoding="utf-8") as fh:
        buf = fh.read(chunk_size)
        start = buf.find("[")
        if start < 0:
            raise ValueError(f"{path}: không tìm thấy mảng JSON ở đầu file")
        pos = start + 1
        at_eof = False

        while True:
            while pos < len(buf) and buf[pos] in _SEPARATORS:
                pos += 1

            if pos < len(buf) and buf[pos] == "]":
                return

            if pos >= len(buf) or not at_eof:
                try:
                    obj, pos = decoder.raw_decode(buf, pos)
                except ValueError:
                    if at_eof:
                        raise ValueError(
                            f"{path}: JSON hỏng gần {buf[pos:pos + 60]!r}"
                        ) from None
                    more = fh.read(chunk_size)
                    at_eof = not more
                    buf = buf[pos:] + more      # nén: bỏ phần đã tiêu thụ
                    pos = 0
                    continue
            else:
                raise ValueError(f"{path}: hết file khi đang chờ ']'")

            yield obj

            if pos >= chunk_size:               # nén định kỳ
                buf = buf[pos:]
                pos = 0


def _stream_vectorize(path: Path) -> tuple[sp.csr_matrix, np.ndarray]:
    """Đọc X.json theo luồng, dựng thẳng CSR.

    Tái hiện đúng hành vi của `DictVectorizer(sort=True)`: cột được đánh số theo
    thứ tự từ điển của tên đặc trưng, nên ma trận sinh ra trùng khít bản cũ.
    """
    vocab: dict[str, int] = {}
    indices = array("i")
    values = array("f")
    indptr = array("q", [0])

    get = vocab.get
    for n_rows, record in enumerate(iter_json_array(path), start=1):
        for key, val in record.items():
            col = get(key)
            if col is None:
                col = len(vocab)
                vocab[key] = col
            indices.append(col)
            values.append(val)
        indptr.append(len(indices))
        if n_rows % 50_000 == 0:
            log.info("    %d bản ghi, %d đặc trưng, %d phần tử khác 0",
                     n_rows, len(vocab), len(indices))

    # DictVectorizer sắp xếp tên đặc trưng rồi mới đánh số cột.
    ordered = sorted(vocab)
    remap = np.empty(len(vocab), dtype=np.int32)
    for new_col, key in enumerate(ordered):
        remap[vocab[key]] = new_col

    cols = remap[np.frombuffer(indices, dtype=np.int32)]
    del indices, remap, vocab

    X = sp.csr_matrix(
        (np.frombuffer(values, dtype=np.float32).copy(),
         cols,
         np.frombuffer(indptr, dtype=np.int64).astype(np.int32)),
        shape=(n_rows, len(ordered)),
    )
    X.sort_indices()        # CSR chuẩn tắc: chỉ số tăng dần trong mỗi hàng
    return X, np.asarray(ordered, dtype=object)


# --------------------------------------------------------------------------
# dựng từ nguồn
# --------------------------------------------------------------------------
def _build() -> Dataset:
    d = config.ANDROID_DIR
    t0 = time.time()

    log.info("  parse + vector hoá X theo luồng …")
    X, names = _stream_vectorize(d / "extended-features-X.json")
    log.info("  X = %s, nnz=%d (%.0fs)", X.shape, X.nnz, time.time() - t0)

    y = np.asarray(json.loads((d / "extended-features-y.json").read_text()),
                   dtype=np.int8)
    t = _read_dates(d / "extended-features-meta.json")

    if not (X.shape[0] == len(y) == len(t)):
        raise ValueError(f"lệch số dòng: X={X.shape[0]} y={len(y)} t={len(t)}")

    log.info("  xong trong %.0fs", time.time() - t0)
    return Dataset(X=X, y=y, t=t, _names=names)


def _read_dates(path: Path) -> np.ndarray:
    """Lấy `dex_date` làm dấu thời gian.

    Lưu ý phương pháp luận: P2 dùng `dex_date` (Creation Timestamp). P3 chứng
    minh lựa chọn này sai lệch so với ngày phát hành thực tế — xem NOTES.md.
    """
    out: list[datetime] = []
    for o in iter_json_array(path):
        s = o["dex_date"]
        fmt = "%Y-%m-%dT%H:%M:%S" if "T" in s else "%Y-%m-%d %H:%M:%S"
        out.append(datetime.strptime(s, fmt))
    arr = np.empty(len(out), dtype=object)
    arr[:] = out
    return arr


# --------------------------------------------------------------------------
# cache
# --------------------------------------------------------------------------
def _write_cache(ds: Dataset, cache: Path) -> None:
    """Ghi cache theo kiểu thay thế nguyên tử.

    Ghi vào `<cache>.tmp` rồi mới hoán đổi, nên một lần chạy bị ngắt giữa chừng
    không để lại cache dở dang. Phải dời thư mục cũ đi trước: `Path.rename`
    KHÔNG ghi đè được lên một thư mục không rỗng (OSError 39) — đó chính là lý
    do `--rebuild-cache` từng hỏng âm thầm.
    """
    tmp = cache.with_name(cache.name + ".tmp")
    old = cache.with_name(cache.name + ".old")
    for stale in (tmp, old):
        if stale.exists():
            shutil.rmtree(stale)

    tmp.mkdir(parents=True)
    sp.save_npz(tmp / "X.npz", ds.X)
    np.save(tmp / "y.npy", ds.y)
    np.save(tmp / "t.npy", np.asarray(
        [d.isoformat() for d in ds.t], dtype="datetime64[s]"))
    with gzip.open(tmp / "features.json.gz", "wt", encoding="utf-8") as f:
        json.dump(list(ds.feature_names), f)

    if cache.exists():
        cache.rename(old)
    tmp.rename(cache)
    if old.exists():
        shutil.rmtree(old)
    log.info("  đã ghi cache %s", cache)


def _read_cache(cache: Path) -> Dataset:
    X = sp.load_npz(cache / "X.npz").tocsr()
    y = np.load(cache / "y.npy")
    t = np.load(cache / "t.npy").astype("datetime64[s]").astype(object)
    return Dataset(X=X, y=y, t=np.asarray(t, dtype=object),
                   _names_path=cache / "features.json.gz")


def _read_feature_names(path: Path) -> np.ndarray:
    """Đọc tên đặc trưng.

    `dtype=object` là BẮT BUỘC, không phải tuỳ chọn. Thiếu nó, numpy suy ra
    dtype rộng cố định `<U12036` (tên dài nhất là một URL 12.036 ký tự) rồi đệm
    cả 2.657.297 tên lên độ rộng ấy: 2.657.297 × 12.036 × 4 byte = **119 GB**.
    Đây từng là lỗi thật, đo được 120 GB RSS. Xem test_feature_names_are_object_dtype.
    """
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return np.asarray(json.load(f), dtype=object)


def _verify(ds: Dataset) -> None:
    n, m = len(ds), ds.n_malware
    if n != reference.EXPECTED_N_SAMPLES or m != reference.EXPECTED_N_MALWARE:
        raise ValueError(
            f"thành phần tập dữ liệu không khớp P2: có {n:,} mẫu / {m:,} malware, "
            f"cần {reference.EXPECTED_N_SAMPLES:,} / {reference.EXPECTED_N_MALWARE:,}")
