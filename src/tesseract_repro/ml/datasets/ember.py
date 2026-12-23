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
    X: np.ndarray        # (n, 2381) float32
    y: np.ndarray        # (n,) int8
    t: np.ndarray        # (n,) datetime64[M] — the `appeared` column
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
