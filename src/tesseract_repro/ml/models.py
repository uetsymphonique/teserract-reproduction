"""P2's two classifiers, hyper-parameters taken verbatim from Appendix A.1.

`DeepDrebin` is re-implemented in Keras rather than PyTorch (the original uses
PyTorch). The architecture and hyper-parameters are kept detail for detail;
PyTorch is not installed because TensorFlow was already needed for the P3 work
and adding torch is an unnecessary ~2.5 GB. For a two-layer MLP the two
frameworks are mathematically equivalent — but their default weight
initialisation differs, so **no bit-for-bit match with the paper is expected**.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.svm import LinearSVC

from tesseract_repro.settings import Settings, resolve

__all__ = ["drebin_svm", "DeepDrebin", "EmberGBDT", "build"]


def drebin_svm(*, settings: Settings | None = None, **overrides) -> LinearSVC:
    """Drebin (Arp et al. 2014): linear SVM, C=1, max_iter=5000."""
    st = resolve(settings)
    params = {**st.drebin_params, "random_state": st.seed}
    params.update(overrides)
    return LinearSVC(**params)


class _BatchSequence:
    """Yields batches, densifying sparse rows one batch at a time.

    Needed because the Drebin matrix is sparse, 259K x ~1M: densifying all of
    it blows up RAM, yet Keras needs dense input.
    """

    def __init__(self, X, y, batch_size, shuffle, rng):
        self.X, self.y = X, y
        self.bs, self.shuffle, self.rng = batch_size, shuffle, rng
        self.idx = np.arange(X.shape[0])

    def __len__(self):
        return int(np.ceil(self.X.shape[0] / self.bs))

    def __iter__(self):
        if self.shuffle:
            self.rng.shuffle(self.idx)
        for s in range(0, len(self.idx), self.bs):
            sel = self.idx[s:s + self.bs]
            xb = self.X[sel]
            if sp.issparse(xb):
                xb = xb.toarray()
            yield np.asarray(xb, dtype=np.float32), self.y[sel]


class DeepDrebin(BaseEstimator, ClassifierMixin):
    """The MLP of Grosse et al. 2017, as described in P2 Appendix A.1.

    input -> 200 -> ReLU -> Dropout(0.5) -> 200 -> ReLU -> Dropout(0.5) -> 2
    SGD, lr=0.05, batch=64, 10 epochs.
    """

    def __init__(self, hidden_units=(200, 200), dropout=0.5, epochs=10,
                 batch_size=64, learning_rate=0.05, seed=None,
                 verbose=0):
        # `seed=None` -> resolved from `Settings` at `fit` time, not at class
        # definition time. sklearn requires `__init__` to store parameters
        # **verbatim** (get_params/clone), so nothing may be resolved here.
        self.hidden_units = hidden_units
        self.dropout = dropout
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.seed = seed
        self.verbose = verbose

    @property
    def seed_(self) -> int:
        """The resolved seed. Use this, never `self.seed` directly."""
        return resolve(None).seed if self.seed is None else self.seed

    def _build(self, n_features: int):
        import tensorflow as tf
        from tensorflow import keras

        tf.keras.utils.set_random_seed(self.seed_)
        layers = [keras.layers.Input(shape=(n_features,))]
        for units in self.hidden_units:
            layers += [keras.layers.Dense(units, activation="relu"),
                       keras.layers.Dropout(self.dropout)]
        layers.append(keras.layers.Dense(2))          # 2 outputs, as described
        model = keras.Sequential(layers)
        model.compile(
            optimizer=keras.optimizers.SGD(learning_rate=self.learning_rate),
            loss=keras.losses.SparseCategoricalCrossentropy(from_logits=True))
        return model

    def fit(self, X, y):
        import tensorflow as tf

        self.classes_ = np.unique(y)
        self.n_features_in_ = X.shape[1]
        self.model_ = self._build(self.n_features_in_)
        rng = np.random.default_rng(self.seed_)
        y = np.asarray(y, dtype=np.int32)

        def gen():
            yield from _BatchSequence(X, y, self.batch_size, True, rng)

        ds = tf.data.Dataset.from_generator(
            gen,
            output_signature=(
                tf.TensorSpec(shape=(None, self.n_features_in_), dtype=tf.float32),
                tf.TensorSpec(shape=(None,), dtype=tf.int32)),
        ).prefetch(tf.data.AUTOTUNE)

        self.model_.fit(ds, epochs=self.epochs, verbose=self.verbose)
        return self

    # Memory budget for ONE densified prediction batch. 4096 rows x 10,000
    # features = 164 MB, comfortably under this, so every top-k experiment
    # keeps a batch of 4096 and earlier results are unchanged. But Figure 2c
    # runs on all 2,657,297 features: 4096 rows there is **43.5 GB** per pass.
    PREDICT_BUDGET_BYTES = 1 << 30            # 1 GiB

    def _predict_batch_size(self, n_features: int) -> int:
        fit = self.PREDICT_BUDGET_BYTES // max(1, n_features * 4)
        return int(min(4096, max(8, fit)))

    def _logits(self, X) -> np.ndarray:
        rng = np.random.default_rng(self.seed_)
        bs = self._predict_batch_size(X.shape[1])
        out = [self.model_(xb, training=False).numpy()
               for xb, _ in _BatchSequence(X, np.zeros(X.shape[0], np.int32),
                                           bs, False, rng)]
        return np.concatenate(out)

    def predict_proba(self, X) -> np.ndarray:
        z = self._logits(X)
        z = z - z.max(axis=1, keepdims=True)
        e = np.exp(z)
        return e / e.sum(axis=1, keepdims=True)

    def predict(self, X) -> np.ndarray:
        return self._logits(X).argmax(axis=1).astype(np.int8)

    def decision_function(self, X) -> np.ndarray:
        """Decision margin (class-1 logit minus class-0 logit), for TRANSCENDENT."""
        z = self._logits(X)
        return z[:, 1] - z[:, 0]


class EmberGBDT(BaseEstimator, ClassifierMixin):
    """Gradient-boosted trees for the EMBER case study (P2 §5.1).

    P2 says only that it uses GBDT "in line with the EMBER study's methods",
    so the hyper-parameters come from `Settings.ember_params`, which reads
    them off the model EMBER published. See that field for the two places
    where we had to decide something P2 left open.

    Why a wrapper at all: `experiment.run` speaks the sklearn protocol
    (`fit`, `predict`, `predict_proba`, `decision_function`), and a raw
    `lgb.Booster` speaks none of it.
    """

    def __init__(self, params=None, seed=None, num_threads=None, verbose=0):
        # sklearn's contract: `__init__` stores arguments verbatim. Anything
        # resolved from `Settings` is resolved in `fit`, not here.
        self.params = params
        self.seed = seed
        self.num_threads = num_threads
        self.verbose = verbose

    def _resolved_params(self) -> dict:
        st = resolve(None)
        p = dict(st.ember_params if self.params is None else self.params)
        p["seed"] = st.seed if self.seed is None else self.seed
        if self.num_threads is not None:
            p["num_threads"] = self.num_threads
        return p

    def fit(self, X, y):
        import lightgbm as lgb

        y = np.asarray(y)
        self.classes_ = np.unique(y)
        self.n_features_in_ = X.shape[1]
        self.params_ = self._resolved_params()
        rounds = int(self.params_.pop("num_iterations"))
        # A memmap slice is already a materialised array; `lgb.Dataset` bins
        # it once and the float copy is released with this frame.
        self.booster_ = lgb.train(self.params_,
                                  lgb.Dataset(np.asarray(X), label=y),
                                  num_boost_round=rounds)
        return self

    def _p1(self, X) -> np.ndarray:
        """P(class = 1), the only thing a binary LightGBM booster returns."""
        return np.asarray(self.booster_.predict(np.asarray(X)),
                          dtype=np.float64)

    def predict_proba(self, X) -> np.ndarray:
        p = self._p1(X)
        return np.column_stack([1.0 - p, p])

    def predict(self, X) -> np.ndarray:
        return (self._p1(X) >= 0.5).astype(np.int8)

    def decision_function(self, X) -> np.ndarray:
        """The raw margin, for anything that needs a signed score."""
        return np.asarray(
            self.booster_.predict(np.asarray(X), raw_score=True),
            dtype=np.float64)


_REGISTRY = {"drebin": drebin_svm, "deepdrebin": DeepDrebin,
             "ember-gbdt": EmberGBDT}

#: Which models compute through TensorFlow, and therefore land on a GPU when
#: one is visible. Declared here, beside the registry, rather than sniffed at
#: runtime: importing TensorFlow makes a GPU visible to the *process* even for
#: a run that never touches it, so "is a GPU present" is not the same question
#: as "did this run use one", and recording the first as if it were the second
#: would put `device: gpu` on every LinearSVC result.
_USES_TENSORFLOW = frozenset({"deepdrebin"})


def uses_tensorflow(name: str) -> bool:
    """Whether model `name` computes through TensorFlow."""
    return name in _USES_TENSORFLOW


def build(name: str, **overrides):
    """Build a classifier by name, so scripts can take it from the command line."""
    try:
        return _REGISTRY[name](**overrides)
    except KeyError:
        raise ValueError(
            f"unknown model: {name!r}. Available: {sorted(_REGISTRY)}") from None
