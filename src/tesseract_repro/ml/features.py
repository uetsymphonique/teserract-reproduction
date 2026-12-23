"""Feature selection (P2 §2.4).

P2 reduces the Drebin feature space to the **top 10,000** features by largest
absolute value of the weight vector w of a linear SVM, and shows that this
barely affects performance while cutting the computational cost sharply.

The methodological care that matters: the first-pass SVM is fitted **on the
training set only**. Fitting on the whole dataset and splitting afterwards
would leak future information into feature selection — exactly the kind of
bias the paper argues against.
"""
from __future__ import annotations

import logging

import numpy as np

from tesseract_repro.ml import models
from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)


def top_k_indices(clf, k: int) -> np.ndarray:
    """Indices of the k features with the largest |w|."""
    if not hasattr(clf, "coef_"):
        raise TypeError(f"{type(clf).__name__} has no coef_")
    w = np.abs(np.asarray(clf.coef_).ravel())
    if k >= w.size:
        return np.arange(w.size)
    return np.argpartition(w, -k)[-k:]


def fit_selector(X_train, y_train, k: int | Unset = UNSET, *,
                 settings: Settings | None = None) -> np.ndarray:
    """Fit the first-pass SVM on the *training set only*; return top-k indices.

    Leaving `k` out takes it from `Settings` (10,000, §2.4). Resolution happens
    here, **at call time**; the old version wrote `k = config.TOP_K_FEATURES`
    on the `def` line, which froze the value at import and made any later edit
    to `config` useless.
    """
    if k is UNSET:
        k = resolve(settings).top_k_features
    log.info("feature selection: fitting first-pass SVM on %d samples …",
             X_train.shape[0])
    probe = models.drebin_svm(settings=settings).fit(X_train, y_train)
    idx = np.sort(top_k_indices(probe, k))
    log.info("  keeping %d / %d features", idx.size, X_train.shape[1])
    return idx
