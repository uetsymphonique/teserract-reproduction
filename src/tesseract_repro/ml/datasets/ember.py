"""The EMBER dataset (Windows PE) — P2's §5.1 case study.

Wraps Elastic's `ember` library and adds three things the original lacks but
P2 needs:

1. **Timestamps.** `read_vectorized_features` returns only X, y — no dates.
   Time-aware evaluation requires them, so we join the `appeared` column from
   `metadata.csv`.
2. **Merging two releases.** P2 uses EMBER 2017 v2 and 2018 together.
3. **Label filtering.** EMBER contains label -1 (unlabelled, 500K samples);
   supervised evaluation must drop those.

A REPRODUCIBILITY WARNING
-------------------------
P2 §5.1 says it uses "255,499 benign and 148,231 malicious" after restricting
to 2017-2018, but it **states no filtering recipe**. Counting the public data
for that span gives **725,652 benign / 800,000 malicious** — so P2 uses only
~26% of it, and their ratio (63/37) differs sharply from EMBER's balanced
50/50. There is no way to derive that subset from the public data. Figures
8a/9a therefore reproduce only the **trend**, never the **numbers**. See
NOTES.md.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from tesseract_repro.core import config

log = logging.getLogger(__name__)

RELEASES = {"2017v2": config.EMBER_DIR / "2017v2",
            "2018":   config.EMBER_DIR / "2018"}

FEATURE_VERSION = 2
FEATURE_DIM = 2381


@dataclass(frozen=True)
class EmberData:
    X: np.ndarray        # (n, 2381) float32, usually a memmap
    y: np.ndarray        # (n,) int8
    # (n,) OBJECT array of datetime.datetime — not datetime64. That is the
    # contract `tesseract.temporal` relies on: it does `start_date + relative
    # delta`, and numpy refuses to add a dateutil offset to a datetime64.
    # `android.Dataset` already satisfies it; this one did not, which is why
    # nothing here had ever run through `experiment.run`.
    t: np.ndarray
    release: str

    def __len__(self) -> int:
        return self.X.shape[0]

    @property
    def name(self) -> str:
        """Satisfies `datasets.base.TimeAwareDataset`; derived from `release`."""
        return f"ember-{self.release}"

    def summary(self) -> str:
        return (f"EMBER {self.release}: {len(self):,} samples x "
                f"{self.X.shape[1]} features "
                f"| malware={int((self.y == 1).sum()):,} "
                f"| {self.t.min()} -> {self.t.max()}")


# ---------------------------------------------------------------------------
# SUPERSEDED: the three functions below drive Elastic's own vectoriser.
#
# They are kept because they document what the original tooling does, but
# nothing calls them, and they should not be called:
#   * `ensure_vectorized` writes `.dat` files INTO `data/ember/<release>/`,
#     which holds extracted third-party content and stays read-only;
#   * `load` concatenates the memmaps, so it reads ~27 GB into RAM;
#   * neither produces the object-dtype timestamps `experiment.run` needs.
#
# Use `build_index` -> `select` -> `vectorize_selection` -> `load_selection`.
# ---------------------------------------------------------------------------
def ensure_vectorized(release: str) -> Path:
    """Run EMBER's vectorisation step if it has not run yet (slow, one-off).

    Produces `X_train.dat` / `y_train.dat` / `X_test.dat` / `y_test.dat` and
    `metadata.csv` inside the release's own directory.
    """
    import ember

    d = RELEASES[release]
    if not (d / "X_train.dat").exists():
        log.info("vectorising EMBER %s (one-off, slow) …", release)
        ember.create_vectorized_features(str(d), feature_version=FEATURE_VERSION)
    if not (d / "metadata.csv").exists():
        log.info("generating EMBER %s metadata …", release)
        ember.create_metadata(str(d))
    return d


def load(release: str, *, labelled_only: bool = True) -> EmberData:
    """Load one EMBER release together with its timestamps."""
    import ember

    d = ensure_vectorized(release)
    X_train, y_train, X_test, y_test = ember.read_vectorized_features(
        str(d), feature_version=FEATURE_VERSION)

    meta = ember.read_metadata(str(d))
    X = np.concatenate([X_train, X_test])
    y = np.concatenate([y_train, y_test]).astype(np.int8)
    # metadata.csv keeps the same train-then-test order as the .dat files
    t = pd.to_datetime(meta["appeared"]).to_numpy().astype("datetime64[M]")

    if not (len(X) == len(y) == len(t)):
        raise ValueError(f"row counts differ: X={len(X)} y={len(y)} t={len(t)}")

    if labelled_only:
        keep = y != -1
        X, y, t = X[keep], y[keep], t[keep]

    return EmberData(X=X, y=y, t=t, release=release)


def load_combined(*, years: tuple[int, ...] = (2017, 2018)) -> EmberData:
    """Merge both releases and filter by year, as P2 §5.1 describes.

    See the REPRODUCIBILITY WARNING at the top of this module: this returns a
    **larger** set than P2 used, because their subsetting recipe was never
    published.
    """
    parts = [load(r) for r in RELEASES]
    X = np.concatenate([p.X for p in parts])
    y = np.concatenate([p.y for p in parts])
    t = np.concatenate([p.t for p in parts])

    keep = np.isin(t.astype("datetime64[Y]").astype(int) + 1970, years)
    return EmberData(X=X[keep], y=y[keep], t=t[keep],
                     release="+".join(RELEASES))


# ===========================================================================
# A row index over the raw JSONL
# ===========================================================================
# Why this exists, and why it does not use `ember.create_metadata`.
#
# Elastic's helper parses every line with `json.loads` and vectorises every
# row of both releases: 2.9 million samples, ~27 GB of `.dat`, written INTO
# the dataset directory. For P2's §5.1 we need roughly half of those rows
# (labelled, and `appeared` inside 2017-2018), so vectorising everything
# wastes most of the work and all of the disk.
#
# Worse, the helper's `multiprocessing.Pool()` takes a worker per core, and
# `vectorize()` re-opens both memmaps once PER SAMPLE. On a shared machine
# that is not acceptable.
#
# So: first build a cheap index of (sha256, appeared, label) for all 2.9M
# rows, then vectorise only the rows that the index selects.

import re                                              # noqa: E402
from tesseract_repro.settings import Settings, resolve  # noqa: E402

TRAIN_SHARDS = 6

#: `sha256`, `appeared` and `label` all sit in the first ~200 bytes of a line,
#: before `histogram` — the first bulky field — begins. Matching inside this
#: prefix turns a 16 GB JSON parse into a 16 GB scan, and also removes any
#: chance of matching a same-named key nested deeper in the record.
HEAD_BYTES = 512

_RE_SHA = re.compile(rb'"sha256":\s*"([0-9a-f]{64})"')
_RE_APP = re.compile(rb'"appeared":\s*"(\d{4}-\d{2})"')
_RE_LAB = re.compile(rb'"label":\s*(-?\d+)')

#: Column order of the index, and the dtype each column is stored with ON
#: DISK. `appeared` is a month and nothing finer, so month resolution is the
#: honest storage type -- but pandas cannot hold `datetime64[M]` in a column
#: (it normalises every datetime to nanoseconds), so the in-memory frame uses
#: `datetime64[ns]` pinned to the first of the month instead. The conversion
#: happens at the file boundary, in both directions.
INDEX_DTYPES = {
    "release":  "U8",
    "source":   "U24",
    "line":     "i4",
    "sha256":   "S64",
    "appeared": "datetime64[M]",
    "label":    "i1",
}

#: The same columns as pandas can actually represent them.
_FRAME_DTYPES = {k: ("datetime64[ns]" if k == "appeared" else v)
                 for k, v in INDEX_DTYPES.items()}


def release_dir(release: str, settings: Settings | None = None) -> Path:
    """The directory of one EMBER release, resolved through `Settings`."""
    if release not in ("2017v2", "2018"):
        raise ValueError(f"unknown EMBER release {release!r}")
    return resolve(settings).ember_dir / release


def release_files(release: str, settings: Settings | None = None) -> list[Path]:
    """The seven JSONL files of a release, in the order EMBER itself uses.

    Order matters: it is the row order of the `.dat` files Elastic's own
    tooling produces, so keeping it lets our index stay comparable with
    anything built the original way.
    """
    d = release_dir(release, settings)
    files = [d / f"train_features_{i}.jsonl" for i in range(TRAIN_SHARDS)]
    files.append(d / "test_features.jsonl")
    missing = [str(f) for f in files if not f.is_file()]
    if missing:
        raise FileNotFoundError(f"EMBER {release} is incomplete: {missing}")
    return files


def _scan_file(path: Path, release: str) -> dict[str, list]:
    """Pull the three index fields out of one JSONL file without parsing it."""
    sha: list[bytes] = []
    app: list[str] = []
    lab: list[int] = []
    with path.open("rb") as fh:
        for lineno, line in enumerate(fh):
            head = line[:HEAD_BYTES]
            m_s, m_a, m_l = (_RE_SHA.search(head), _RE_APP.search(head),
                             _RE_LAB.search(head))
            if not (m_s and m_a and m_l):
                # Fail loudly: a silent skip here would quietly change N.
                raise ValueError(
                    f"{path.name}:{lineno}: sha256/appeared/label not all "
                    f"within the first {HEAD_BYTES} bytes")
            sha.append(m_s.group(1))
            app.append(m_a.group(1).decode())
            lab.append(int(m_l.group(1)))
    n = len(sha)
    return {"release": [release] * n, "source": [path.name] * n,
            "line": list(range(n)), "sha256": sha,
            "appeared": app, "label": lab}


def index_path(settings: Settings | None = None) -> Path:
    """Where the index is cached. Derived data, so it lives under `cache/`."""
    return resolve(settings).cache_dir / "ember" / "index.npz"


def build_index(settings: Settings | None = None, *,
                force: bool = False) -> pd.DataFrame:
    """Index every row of both releases: (release, source, line, sha256,
    appeared, label).

    The result is cached as an `.npz`; pass `force=True` to rescan.
    """
    out = index_path(settings)
    if out.is_file() and not force:
        with np.load(out, allow_pickle=False) as z:
            cols = {k: z[k] for k in INDEX_DTYPES}
        cols["appeared"] = cols["appeared"].astype("datetime64[ns]")
        return pd.DataFrame(cols)

    frames = []
    for release in ("2017v2", "2018"):
        for path in release_files(release, settings):
            log.info("indexing %s/%s", release, path.name)
            frames.append(pd.DataFrame(_scan_file(path, release)))
    df = pd.concat(frames, ignore_index=True)
    df["appeared"] = pd.to_datetime(df["appeared"], format="%Y-%m")
    for col, dt in _FRAME_DTYPES.items():
        df[col] = df[col].astype(dt)

    out.parent.mkdir(parents=True, exist_ok=True)
    # Write to a temporary file, then swap it in, so an interrupted run never
    # leaves a half-written index that a later run would happily load.
    #
    # The temporary name must itself end in `.npz`, and it must be handed to
    # `np.savez` as an OPEN FILE: given a path without that suffix, numpy
    # silently appends one and writes somewhere else, which is how the first
    # version of this function failed (and how `--rebuild-cache` failed
    # before it -- see Error 5 in NOTES.md).
    tmp = out.with_name(out.stem + ".tmp.npz")
    with tmp.open("wb") as fh:
        np.savez(fh, **{c: df[c].to_numpy().astype(dt)
                        for c, dt in INDEX_DTYPES.items()})
    tmp.replace(out)
    return df


# ===========================================================================
# Selecting rows, and vectorising only those
# ===========================================================================

import hashlib                        # noqa: E402
import json as _json                  # noqa: E402
import multiprocessing as _mp         # noqa: E402
from collections import deque         # noqa: E402

#: P2 §5.1 restricts EMBER to these two calendar years.
P2_YEARS = (2017, 2018)

#: How many rows one worker vectorises per task. Large enough that the cost
#: of shipping the task dominates neither side, small enough that a wave of
#: `workers x chunk` raw JSON lines (~10 KB each) stays well under a GB.
CHUNK = 512


def select(index: pd.DataFrame, *, years: tuple[int, ...] = P2_YEARS,
           labelled_only: bool = True, dedup: bool = True) -> pd.DataFrame:
    """Apply P2 §5.1's stated filters to the index.

    `dedup` is OURS, not P2's: 25,652 sha256 occur in BOTH releases (all of
    them benign, with identical label and `appeared`). Keeping both copies
    would train and test on the same binary and would inflate every monthly
    count, so the default is to keep the first occurrence. The flag exists so
    the choice stays visible and reversible rather than baked in.

    Row order is the index's own order, which is the order EMBER's tooling
    reads its files in.
    """
    df = index
    if labelled_only:
        df = df[df["label"] != -1]
    if years:
        df = df[df["appeared"].dt.year.isin(years)]
    if dedup:
        df = df.drop_duplicates("sha256", keep="first")
    return df.reset_index(drop=True)


def selection_dir(name: str, settings: Settings | None = None) -> Path:
    return resolve(settings).cache_dir / "ember" / name


def selection_id(sel: pd.DataFrame) -> str:
    """A short, order-independent fingerprint of WHICH samples were selected.

    Two runs that pick the same set of binaries get the same id even if they
    read the files in a different order, so a result file can name the exact
    population it was computed on.
    """
    h = hashlib.sha256()
    for s in np.sort(sel["sha256"].to_numpy()):
        h.update(s)
    return h.hexdigest()[:16]


# -- the worker side --------------------------------------------------------
_WORKER: dict = {}


def _init_worker(x_path: str, nrows: int, dim: int) -> None:
    from ember.features import PEFeatureExtractor
    _WORKER["X"] = np.memmap(x_path, dtype=np.float32, mode="r+",
                             shape=(nrows, dim))
    _WORKER["extractor"] = PEFeatureExtractor(FEATURE_VERSION)


def _vectorize_chunk(task: tuple[int, list[bytes]]) -> int:
    """Vectorise one contiguous run of rows straight into the memmap.

    Writing from the worker keeps the 9.5 KB feature vectors off the return
    pipe; only the row count comes back. Upstream's `vectorize()` instead
    re-opens BOTH memmaps once per sample, which is the single biggest reason
    `create_vectorized_features` is slow.
    """
    start, lines = task
    X, ex = _WORKER["X"], _WORKER["extractor"]
    for i, line in enumerate(lines):
        X[start + i] = ex.process_raw_features(_json.loads(line))
    return len(lines)


def vectorize_selection(sel: pd.DataFrame, *, name: str = "p2-full",
                        settings: Settings | None = None,
                        workers: int = 16, chunk: int = CHUNK,
                        force: bool = False) -> Path:
    """Vectorise exactly the rows of `sel`, in `sel`'s order, into `cache/`.

    Writes `X.dat` (float32, n x 2381), `meta.npz` and `manifest.json`. The
    output goes under `cache/`, never into the dataset directory: `data/` is
    extracted third-party content and stays read-only.
    """
    out = selection_dir(name, settings)
    manifest_path = out / "manifest.json"
    if manifest_path.is_file() and not force:
        log.info("EMBER selection %r already vectorised at %s", name, out)
        return out

    nrows = len(sel)
    if nrows == 0:
        raise ValueError("selection is empty")
    out.mkdir(parents=True, exist_ok=True)
    x_path = out / "X.dat"

    # Allocate first, then let every worker map the same file.
    np.memmap(x_path, dtype=np.float32, mode="w+",
              shape=(nrows, FEATURE_DIM)).flush()

    pool = _mp.Pool(workers, initializer=_init_worker,
                    initargs=(str(x_path), nrows, FEATURE_DIM))
    pending: deque = deque()
    done = 0
    try:
        offset = 0
        # `sel` is in index order, so each (release, source) file owns one
        # contiguous block of destination rows.
        for (release, source), grp in sel.groupby(["release", "source"],
                                                  sort=False):
            path = release_dir(release, settings) / source
            wanted = np.zeros(int(grp["line"].max()) + 1, dtype=bool)
            wanted[grp["line"].to_numpy()] = True
            log.info("vectorising %s/%s: %d of %d rows",
                     release, source, len(grp), len(wanted))

            dest, buf = offset, []
            with path.open("rb") as fh:
                for lineno, line in enumerate(fh):
                    if lineno >= len(wanted) or not wanted[lineno]:
                        continue
                    buf.append(line)
                    if len(buf) == chunk:
                        pending.append(pool.apply_async(_vectorize_chunk,
                                                        ((dest, buf),)))
                        dest += chunk
                        buf = []
                        # Bound the queue, or the parent races ahead and holds
                        # every raw line of the file in memory at once.
                        while len(pending) >= workers * 2:
                            done += pending.popleft().get()
            if buf:
                pending.append(pool.apply_async(_vectorize_chunk, ((dest, buf),)))
                dest += len(buf)
            if dest - offset != len(grp):
                raise ValueError(
                    f"{release}/{source}: wrote {dest - offset} rows but the "
                    f"index selected {len(grp)} — the file changed under us")
            offset = dest

        while pending:
            done += pending.popleft().get()
        pool.close()
    finally:
        pool.terminate()
        pool.join()

    if done != nrows:
        raise ValueError(f"vectorised {done} rows, expected {nrows}")

    np.savez(out / "meta.npz",
             y=sel["label"].to_numpy().astype(np.int8),
             t=sel["appeared"].to_numpy().astype("datetime64[M]"),
             sha256=sel["sha256"].to_numpy(),
             release=sel["release"].to_numpy(),
             source=sel["source"].to_numpy(),
             line=sel["line"].to_numpy().astype(np.int32))

    manifest = {
        "name": name,
        "rows": int(nrows),
        "dim": FEATURE_DIM,
        "dtype": "float32",
        "feature_version": FEATURE_VERSION,
        "selection_id": selection_id(sel),
        "benign": int((sel["label"] == 0).sum()),
        "malware": int((sel["label"] == 1).sum()),
        "months": sorted(pd.unique(sel["appeared"].dt.strftime("%Y-%m")).tolist()),
        "bytes": int(x_path.stat().st_size),
    }
    (manifest_path).write_text(_json.dumps(manifest, indent=2), encoding="utf-8")
    log.info("wrote %s (%.2f GB)", x_path, manifest["bytes"] / 1e9)
    return out


def load_selection(name: str = "p2-full",
                   settings: Settings | None = None) -> EmberData:
    """Memory-MAP a vectorised selection. X is never read into RAM here."""
    out = selection_dir(name, settings)
    manifest = _json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    n, dim = manifest["rows"], manifest["dim"]
    X = np.memmap(out / "X.dat", dtype=np.float32, mode="r", shape=(n, dim))
    with np.load(out / "meta.npz", allow_pickle=False) as z:
        y, t = z["y"], z["t"]
    # Month -> second -> object. Going straight from `datetime64[M]` to
    # object yields `datetime.date`, which has no time component and
    # compares unequal to the `datetime.datetime` everything else uses.
    t = np.asarray(t.astype("datetime64[s]").astype(object), dtype=object)
    return EmberData(X=X, y=y, t=t, release=name)
