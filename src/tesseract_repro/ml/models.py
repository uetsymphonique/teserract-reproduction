"""Hai bộ phân lớp của P2, siêu tham số lấy nguyên từ Phụ lục A.1.

`DeepDrebin` được hiện thực lại bằng Keras thay vì PyTorch (bản gốc dùng PyTorch).
Kiến trúc và siêu tham số giữ nguyên từng chi tiết; PyTorch không được cài vì
TensorFlow đã có sẵn cho phần P3 và thêm torch là ~2.5 GB không cần thiết. Với một
MLP hai lớp thì hai framework tương đương về mặt toán học — nhưng khác nhau ở cách
khởi tạo trọng số mặc định, nên **không kỳ vọng khớp bit-by-bit** với bài báo.
"""
from __future__ import annotations

import numpy as np
import scipy.sparse as sp
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.svm import LinearSVC

from tesseract_repro.settings import Settings, resolve

__all__ = ["drebin_svm", "DeepDrebin", "build"]


def drebin_svm(*, settings: Settings | None = None, **overrides) -> LinearSVC:
    """Drebin (Arp et al. 2014): SVM tuyến tính, C=1, max_iter=5000."""
    st = resolve(settings)
    params = {**st.drebin_params, "random_state": st.seed}
    params.update(overrides)
    return LinearSVC(**params)


class _BatchSequence:
    """Sinh batch, giải nén sparse → dense theo từng batch.

    Cần thiết vì ma trận Drebin là sparse 259K × ~1M: ép dense toàn bộ sẽ nổ RAM,
    nhưng Keras thì cần dense.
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
    """MLP của Grosse et al. 2017, theo mô tả ở P2 Phụ lục A.1.

    input → 200 → ReLU → Dropout(0.5) → 200 → ReLU → Dropout(0.5) → 2
    SGD, lr=0.05, batch=64, 10 epoch.
    """

    def __init__(self, hidden_units=(200, 200), dropout=0.5, epochs=10,
                 batch_size=64, learning_rate=0.05, seed=None,
                 verbose=0):
        # `seed=None` -> phân giải từ `Settings` lúc `fit`, không phải lúc
        # định nghĩa lớp. sklearn đòi `__init__` lưu tham số **nguyên trạng**
        # (get_params/clone), nên không được phân giải ở đây.
        self.hidden_units = hidden_units
        self.dropout = dropout
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.seed = seed
        self.verbose = verbose

    @property
    def seed_(self) -> int:
        """Seed đã phân giải. Dùng cái này, đừng dùng `self.seed` trực tiếp."""
        return resolve(None).seed if self.seed is None else self.seed

    def _build(self, n_features: int):
        import tensorflow as tf
        from tensorflow import keras

        tf.keras.utils.set_random_seed(self.seed_)
        layers = [keras.layers.Input(shape=(n_features,))]
        for units in self.hidden_units:
            layers += [keras.layers.Dense(units, activation="relu"),
                       keras.layers.Dropout(self.dropout)]
        layers.append(keras.layers.Dense(2))          # 2 đầu ra, như bài mô tả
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

    # Ngân sách bộ nhớ cho MỘT batch dự đoán đã làm dày. 4096 hàng × 10.000
    # đặc trưng = 164 MB, nằm gọn dưới mức này nên mọi thực nghiệm top-k giữ
    # nguyên batch 4096 và kết quả cũ không đổi. Nhưng Hình 2c chạy trên toàn
    # bộ 2.657.297 đặc trưng: 4096 hàng ở đó là **43,5 GB** cho một lượt.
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
        """Biên độ quyết định (logit lớp 1 − logit lớp 0), cho TRANSCENDENT."""
        z = self._logits(X)
        return z[:, 1] - z[:, 0]


_REGISTRY = {"drebin": drebin_svm, "deepdrebin": DeepDrebin}


def build(name: str, **overrides):
    """Tạo bộ phân lớp theo tên, để script thực nghiệm nhận tham số dòng lệnh."""
    try:
        return _REGISTRY[name](**overrides)
    except KeyError:
        raise ValueError(
            f"model không rõ: {name!r}. Có: {sorted(_REGISTRY)}") from None
