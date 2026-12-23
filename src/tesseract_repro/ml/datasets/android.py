"""P2's 259,230-sample Android dataset (Drebin feature space).

Source: `data/android-259k/extended-features-{X,y,meta}.json`.

Why this class exists instead of calling `tesseract.loader.load_features`:

1. **Streaming parse.** The original calls `json.load()` on the 1.68 GB X
   file, builds 259,230 dicts holding ~27 million entries, and only then feeds
   them to `DictVectorizer` — the whole Python object tree sits in RAM at
   once. Here we walk one record at a time and build the CSR array directly,
   so peak memory is just the vocabulary plus the CSR.
2. **Cache.** Done once and written to `cache/` as a sparse `.npz`; later
   loads take seconds. This is the biggest bottleneck when running many
   experiments in a row.
3. **Lazily loaded feature names.** See `_read_feature_names` — this is where
   the 120 GB blow-up happened.
4. **Invariant checks.** Asserts exactly 259,230 / 26,387 samples at load
   time, so corrupt data is caught here and not after three hours of training.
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

# Bump this when the vectorisation changes, so old caches are skipped.
CACHE_VERSION = 1

_CHUNK = 1 << 22          # 4 MiB per read
_SEPARATORS = " \t\r\n,"


@dataclass
class Dataset:
    """A vectorised, time-aware dataset.

    `feature_names` is loaded lazily: 2.66 million names, ~150 MB of strings,
    that most experiments never touch. Read only when actually accessed.
    """

    X: sp.csr_matrix          # (n_samples, n_features), float32, binary 0/1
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
                raise AttributeError("this dataset carries no feature names")
            self._names = _read_feature_names(self._names_path)
        return self._names

    @property
    def n_malware(self) -> int:
        return int((self.y == 1).sum())

    def summary(self) -> str:
        yrs = sorted({d.year for d in self.t})
        return (
            f"{self.name}: {len(self):,} samples x {self.X.shape[1]:,} features "
            f"(nnz={self.X.nnz:,})\n"
            f"  malware={self.n_malware:,} "
            f"({self.n_malware / len(self):.1%})  "
            f"goodware={len(self) - self.n_malware:,}\n"
            f"  time span: {min(self.t):%Y-%m} -> {max(self.t):%Y-%m} "
            f"({len(yrs)} years: {yrs})"
        )


def load(*, force_rebuild: bool = False, verify: bool = True) -> Dataset:
    """Load the 259K dataset, preferring the cache.

    Args:
        force_rebuild: ignore the cache and re-parse the source JSON.
        verify: assert the sample/malware counts match what P2 publishes.
    """
    cache = config.CACHE_DIR / f"android-259k-v{CACHE_VERSION}"
    if cache.is_dir() and not force_rebuild:
        log.info("loading from cache %s", cache)
        ds = _read_cache(cache)
    else:
        log.info("no cache yet — building from source JSON (one-off, a few minutes)")
        ds = _build()
        _write_cache(ds, cache)

    if verify:
        _verify(ds)
    return ds


# --------------------------------------------------------------------------
# streaming JSON walk
# --------------------------------------------------------------------------
def iter_json_array(path: Path, chunk_size: int = _CHUNK) -> Iterator[dict]:
    """Walk a JSON array element by element without loading the file into RAM.

    Uses `json.JSONDecoder.raw_decode` over a sliding buffer: at any moment it
    holds only the unconsumed remainder plus one chunk. It does not depend on
    how the file is line-broken or indented, and it is still a conforming JSON
    parser — unlike counting brackets by hand.
    """
    decoder = json.JSONDecoder()
    with open(path, encoding="utf-8") as fh:
        buf = fh.read(chunk_size)
        start = buf.find("[")
        if start < 0:
            raise ValueError(f"{path}: no JSON array found at the start of the file")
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
                            f"{path}: malformed JSON near {buf[pos:pos + 60]!r}"
                        ) from None
                    more = fh.read(chunk_size)
                    at_eof = not more
                    buf = buf[pos:] + more      # compact: drop what was consumed
                    pos = 0
                    continue
            else:
                raise ValueError(f"{path}: end of file while waiting for ']'")

            yield obj

            if pos >= chunk_size:               # compact periodically
                buf = buf[pos:]
                pos = 0


def _stream_vectorize(path: Path) -> tuple[sp.csr_matrix, np.ndarray]:
    """Stream X.json and build the CSR directly.

    Reproduces `DictVectorizer(sort=True)` exactly: columns are numbered in
    lexicographic order of feature name, so the resulting matrix matches the
    old one cell for cell.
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
            log.info("    %d records, %d features, %d non-zero entries",
                     n_rows, len(vocab), len(indices))

    # DictVectorizer sorts the feature names before numbering the columns.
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
    X.sort_indices()        # canonical CSR: ascending indices within each row
    return X, np.asarray(ordered, dtype=object)


# --------------------------------------------------------------------------
# build from source
# --------------------------------------------------------------------------
def _build() -> Dataset:
    d = config.ANDROID_DIR
    t0 = time.time()

    log.info("  streaming parse + vectorisation of X …")
    X, names = _stream_vectorize(d / "extended-features-X.json")
    log.info("  X = %s, nnz=%d (%.0fs)", X.shape, X.nnz, time.time() - t0)

    y = np.asarray(json.loads((d / "extended-features-y.json").read_text()),
                   dtype=np.int8)
    t = _read_dates(d / "extended-features-meta.json")

    if not (X.shape[0] == len(y) == len(t)):
        raise ValueError(f"row counts differ: X={X.shape[0]} y={len(y)} t={len(t)}")

    log.info("  done in %.0fs", time.time() - t0)
    return Dataset(X=X, y=y, t=t, _names=names)


def _read_dates(path: Path) -> np.ndarray:
    """Take `dex_date` as the timestamp.

    A methodological note: P2 uses `dex_date` (the creation timestamp). P3
    shows this choice is skewed relative to actual release dates — see
    NOTES.md.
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
    """Write the cache as an atomic replacement.

    Writes to `<cache>.tmp` and only then swaps, so an interrupted run leaves
    no half-written cache. The old directory must be moved aside first:
    `Path.rename` CANNOT overwrite a non-empty directory (OSError 39) — which
    is exactly why `--rebuild-cache` used to fail silently.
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
    log.info("  wrote cache %s", cache)


def _read_cache(cache: Path) -> Dataset:
    X = sp.load_npz(cache / "X.npz").tocsr()
    y = np.load(cache / "y.npy")
    t = np.load(cache / "t.npy").astype("datetime64[s]").astype(object)
    return Dataset(X=X, y=y, t=np.asarray(t, dtype=object),
                   _names_path=cache / "features.json.gz")


def _read_feature_names(path: Path) -> np.ndarray:
    """Read the feature names.

    `dtype=object` is MANDATORY, not optional. Without it numpy infers the
    fixed-width dtype `<U12036` (the longest name is a 12,036-character URL)
    and pads all 2,657,297 names to that width:
    2,657,297 x 12,036 x 4 bytes = **119 GB**. This was a real failure,
    measured at 120 GB RSS. See test_feature_names_are_object_dtype.
    """
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return np.asarray(json.load(f), dtype=object)


def _verify(ds: Dataset) -> None:
    n, m = len(ds), ds.n_malware
    if n != reference.EXPECTED_N_SAMPLES or m != reference.EXPECTED_N_MALWARE:
        raise ValueError(
            f"dataset composition does not match P2: got {n:,} samples / "
            f"{m:,} malware, expected {reference.EXPECTED_N_SAMPLES:,} / "
            f"{reference.EXPECTED_N_MALWARE:,}")
