"""Reading and writing experiment results — one place, with a guard rail.

WHY THIS FILE EXISTS. Three times in this project a script **wiped out its own
results**:

  1. `tab01_bias_settings.py` run for DeepDrebin overwrote the 12 Drebin cells
     of Table 1.
  2. `fig07_algorithm1.py` run with defaults (1 seed) overwrote the 3-seed
     grid — 60 rows down to 20, and that was precisely the data behind the
     "phi* is unstable" finding.
  3. (same mechanism, found while reviewing) every other `df.to_csv(path)` in
     `experiments/` could have done the same.

The common cause: each result is a **part** of a table, but `to_csv` writes as
if it were the **whole** table. The fix is to make the caller state the key
that identifies a row; with a key we merge, and only without one may we
overwrite.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from tesseract_repro.settings import Settings, resolve


def merge_rows(df: pd.DataFrame, path: Path,
               keys: list[str]) -> pd.DataFrame:
    """Merge `df` into the table already at `path` on `keys`; return the merge.

    Old rows whose key does NOT collide are kept; colliding rows are replaced
    by `df`. Kept separate from `write_csv` so the caller can still reorder
    before writing (Table 1 has its own setting order, not alphabetical).
    """
    path = Path(path)
    if path.exists():
        # `float_precision='round_trip'` is MANDATORY: pandas' default float
        # parser does not round-trip, so 0.10222747059368344 reads back as
        # 0.1022274705936834. The merge key is a float (phi), so a one-ULP
        # error turns "replace the old row" into "append a duplicate".
        old = pd.read_csv(path, float_precision="round_trip")
        missing = [k for k in keys if k not in old.columns or k not in df.columns]
        if missing:
            raise ValueError(
                f"{path.name}: key columns {missing} are missing; "
                "fix `keys` or delete the old file, do not overwrite silently")
        oi, ni = old.set_index(keys), df.set_index(keys)
        kept = oi[~oi.index.isin(ni.index)]
        # Preserve ordering: new rows first, surviving old rows after. Do NOT
        # sort by key — that would change the bytes of every existing file
        # without changing a single number, which destroys the value of a
        # before/after comparison.
        df = pd.concat([ni, kept]).reset_index()
    return df


def _ensure_parent(path: Path) -> Path:
    """Create the containing directory if needed, then return `path` itself.

    Needed since `tesseract_repro.core.config` stopped calling `mkdir()` at
    module level. Creating directories at **write** time is the right place;
    doing it at **import** time is not — then even `--help` or a test
    collection pass touches the filesystem.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


#: Where a result file lives, by what KIND of file it is. The three kinds do
#: not overlap in this project: a JSON is always a machine-written record of
#: one run, a CSV is always a table of numbers meant to be read against the
#: paper, a PNG is always a figure.
#:
#: Grouping by kind, not by paper artifact. Grouping by artifact
#: (`figure06/`, `table03/`, …) reads better at first and was the obvious
#: choice, but it does not survive contact with the data: a single run such as
#: `exp01-drebin-top10000` feeds Figure 2, Figure 6, Table 2, Figure 11's 0%
#: curve, Figure 13 and Figure 12's baseline. Grouping by artifact would force
#: either six copies of it or one arbitrary home — and an arbitrary home is
#: exactly the kind of silent decision this project is about.
_BUCKETS = {".json": "runs", ".csv": "tables", ".png": "figures", ".pdf": "figures",
            ".pdf": "figures", ".svg": "figures"}

#: The traceability matrix is the index of everything else, so it stays at the top where
#: someone opening `results/` sees it first.
_AT_ROOT = frozenset({"TRACEABILITY.csv", "TRACEABILITY.md"})


def bucket_of(filename: str) -> str:
    """The subdirectory `filename` belongs in, or `""` for the top level."""
    if filename in _AT_ROOT:
        return ""
    return _BUCKETS.get(Path(filename).suffix.lower(), "")


def result_path(filename: str, settings: Settings | None = None) -> Path:
    """`results/<kind>/<filename>` — the ONLY place that knows where results live.

    Twenty places in `experiments/` used to build `config.RESULTS_DIR / …` by
    hand. `config` captures the path **at import time**, so there was no way
    to change the results directory while running; this function resolves **at
    call time**, which is what makes `settings.set_defaults(...)` actually
    take effect.

    Callers pass a bare file name and never a directory: that is what let the
    layout change here, in one function, instead of in every script.
    """
    root = resolve(settings).results_dir
    sub = bucket_of(filename)
    return (root / sub / filename) if sub else (root / filename)


def write_csv(df: pd.DataFrame, path: Path, *, keys: list[str] | None = None,
              index: bool = False) -> Path:
    """Write `df` to `path`, merging on `keys` when they are given.

    Passing no `keys` is the caller asserting that `df` is the whole table —
    and then overwriting is correct.
    """
    path = Path(path)
    if keys:
        df = merge_rows(df, path, keys)
    df.to_csv(_ensure_parent(path), index=index)
    return path


def read_json(path: Path):
    return json.loads(Path(path).read_text())


def write_json(obj, path: Path) -> Path:
    path = _ensure_parent(Path(path))
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False))
    return path


def cached_json(path: Path, build, *, force: bool = False, label: str = ""):
    """Return the contents of `path`; call `build()` only if absent or `force`.

    The "if the file is already there, read it back" pattern was copied by
    hand into six scripts.
    """
    path = Path(path)
    if path.exists() and not force:
        if label:
            print(f"    [cache] {label}")
        return read_json(path)
    return write_json(build(), path) and read_json(path)
