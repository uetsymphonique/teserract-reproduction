"""Bộ chạy thực nghiệm nhận biết thời gian.

Gói trọn chuỗi: chia theo thời gian → (chọn đặc trưng) → huấn luyện/dự đoán cuốn
chiếu → tính AUT → ghi kết quả, kèm đủ siêu dữ liệu để biết kết quả đó sinh ra
từ đâu.

Mọi lần chạy đều ghi ra `results/<tên>.json` gồm cả cấu hình lẫn phiên bản thư
viện — không có file này thì một con số AUT chỉ là con số không truy nguyên được.
"""
from __future__ import annotations

import json
import logging
import platform
import time
from dataclasses import InitVar, asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)


# --------------------------------------------------------------------------
@dataclass
class RunConfig:
    """Mô tả đầy đủ MỘT lần chạy, đủ để tái tạo lại nó.

    Mọi trường để `None`/`UNSET` đều được `__post_init__` phân giải thành giá
    trị cụ thể **ngay lúc tạo**, nên đối tượng này không bao giờ mang một ẩn
    số. Điều đó quan trọng vì nó được ghi thẳng vào `results/<name>.json`:
    một cấu hình ghi lại "mặc định" thì không truy nguyên được, vì mặc định
    có thể đã đổi từ lúc chạy đến lúc đọc.
    """

    name: str
    model: str
    train_months: int | None = None
    test_months: int | None = None
    granularity: str | None = None
    # UNSET -> lấy §2.4 (10.000). None -> KHÔNG chọn đặc trưng, do người gọi
    # cố ý (nhánh "all features" của Hình 2). Xem `tesseract_repro.settings.Unset`.
    top_k_features: int | None | Unset = UNSET
    start_date: str | None = None
    model_overrides: dict[str, Any] = field(default_factory=dict)
    # Thuật toán 1 (§4.3): ép tỉ lệ mw của tập train về φ trước khi huấn luyện.
    # None = giữ tỉ lệ tự nhiên σ̂.
    train_mw_rate: float | None = None
    seed: int | None = None
    # Chiến lược trì hoãn suy giảm (§6.1). None = không huấn luyện lại (Hình 6);
    # "full_retrain" = Hình 10; "al:1%" … "al:25%" = Hình 11.
    strategy: str | None = None
    # Không serialise: cấu hình nguồn dùng để phân giải các trường trên.
    settings: InitVar[Settings | None] = None

    def __post_init__(self, settings: Settings | None) -> None:
        st = resolve(settings)
        if self.train_months is None:
            self.train_months = st.train_months
        if self.test_months is None:
            self.test_months = st.test_months
        if self.granularity is None:
            self.granularity = st.granularity
        if self.seed is None:
            self.seed = st.seed
        if self.top_k_features is UNSET:
            self.top_k_features = st.top_k_features


@dataclass
class Results:
    run: RunConfig
    metrics: dict[str, list[float]]
    n_train: int
    n_test_periods: int
    train_malware_rate: float
    duration_s: float
    environment: dict[str, str]
    created: str

    # -- dẫn xuất ----------------------------------------------------------
    def aut(self, metric: str = "f1") -> float:
        from tesseract import metrics as tm
        return float(tm.aut(self.metrics, metric))

    def aut_windows(self, metric: str = "f1", tau: int = 12) -> list[float]:
        """AUT theo cửa sổ quan sát τ — chính là các dòng của Bảng 2 trong P2."""
        from tesseract import metrics as tm
        n = len(self.metrics[metric])
        if n % tau:
            raise ValueError(
                f"số kỳ test ({n}) không chia hết cho τ={tau}")
        return [float(v) for v in
                tm.aut_with_observation_window(self.metrics, metric, tau)]

    # -- lưu trữ -----------------------------------------------------------
    def save(self, path: Path | None = None) -> Path:
        from tesseract_repro.core import io
        path = io._ensure_parent(
            Path(path or io.result_path(f"{self.run.name}.json")))
        payload = {**asdict(self), "run": asdict(self.run)}
        path.write_text(json.dumps(payload, indent=2, default=_jsonable),
                        encoding="utf-8")
        log.info("đã ghi %s", path)
        return path

    @classmethod
    def load(cls, path: Path) -> "Results":
        d = json.loads(Path(path).read_text(encoding="utf-8"))
        d["run"] = RunConfig(**d["run"])
        return cls(**d)


def _jsonable(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(f"không serialise được: {type(o)}")


def _environment() -> dict[str, str]:
    import sklearn
    import scipy
    mods = {"python": platform.python_version(),
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "scikit-learn": sklearn.__version__}
    try:
        import tensorflow as tf
        mods["tensorflow"] = tf.__version__
    except Exception:          # TF là tuỳ chọn với Drebin SVM
        pass
    return mods


# --------------------------------------------------------------------------
def build_selectors(strategy: str | None) -> list:
    """Dịch tên chiến lược thành các Selector của tesseract.

    Giữ ở dạng chuỗi (thay vì truyền thẳng object) để RunConfig còn
    serialise được vào JSON — một lần chạy không ghi lại được chiến lược của
    chính nó thì con số AUT mất nghĩa.
    """
    if not strategy:
        return []
    from tesseract import selection

    if strategy == "full_retrain":
        # Hình 10: mỗi tháng gắn TOÀN BỘ dữ liệu test của tháng đó vào train.
        return [selection.FullRetrainingSelector()]
    if strategy.startswith("al:"):
        # Hình 11: lấy mẫu theo độ bất định — n% điểm gần siêu phẳng nhất
        # (Drebin, có decision_function) hoặc xác suất bất định nhất
        # (DeepDrebin, có predict_proba).
        rate = strategy.split(":", 1)[1]
        if rate in ("0%", "0"):
            return []                      # 0% = không huấn luyện lại
        return [selection.UncertaintySamplingSelector(n=rate)]
    raise ValueError(f"chiến lược không rõ: {strategy!r}")


def run(dataset, cfg: RunConfig, *, save: bool = True,
        settings: Settings | None = None) -> Results:
    """Chạy một thực nghiệm nhận biết thời gian đầu-cuối."""
    from tesseract import evaluation, temporal

    from tesseract_repro.ml import features, models

    t0 = time.time()
    log.info("=== %s | model=%s ===", cfg.name, cfg.model)

    splits = temporal.time_aware_train_test_split(
        dataset.X, dataset.y, dataset.t,
        train_size=cfg.train_months, test_size=cfg.test_months,
        granularity=cfg.granularity, start_date=cfg.start_date)
    X_train, X_tests, y_train, y_tests, t_train, t_tests = splits

    log.info("train=%d mẫu (malware %.1f%%) | %d kỳ test",
             len(y_train), 100 * y_train.mean(), len(y_tests))

    # C1: không mẫu train nào được muộn hơn mẫu test đầu tiên.
    if not temporal.assert_train_test_temporal_consistency(t_train, t_tests[0]):
        raise AssertionError("vi phạm ràng buộc C1")

    # Hạ mẫu train về φ TRƯỚC khi chọn đặc trưng: bộ chọn phải nhìn thấy đúng
    # tập sẽ được huấn luyện, nếu không top-k lại đến từ một phân phối khác.
    if cfg.train_mw_rate is not None:
        from tesseract_repro.ml import sampling
        n0 = len(y_train)
        X_train, y_train, t_train = sampling.to_mw_rate(
            X_train, y_train, t_train, cfg.train_mw_rate, seed=cfg.seed,
            settings=settings)
        log.info("ép φ=%.2f: train %d -> %d mẫu (mw %.1f%%)",
                 cfg.train_mw_rate, n0, len(y_train), 100 * y_train.mean())

    if cfg.top_k_features:
        idx = features.fit_selector(X_train, y_train, cfg.top_k_features,
                                    settings=settings)
        X_train = X_train[:, idx]
        X_tests = [x[:, idx] for x in X_tests]

    clf = models.build(cfg.model, **cfg.model_overrides)
    selectors = build_selectors(cfg.strategy)
    if selectors:
        log.info("chiến lược: %s", cfg.strategy)
    results = evaluation.fit_predict_update(
        clf, X_train, X_tests, y_train, y_tests, t_train, t_tests,
        selectors=selectors)

    metrics = {k: [float(x) for x in v]
               for k, v in results.items()
               if isinstance(v, list) and v and isinstance(v[0], (int, float,
                                                                  np.number))}

    out = Results(
        run=cfg,
        metrics=metrics,
        n_train=int(len(y_train)),
        n_test_periods=len(y_tests),
        train_malware_rate=float(y_train.mean()),
        duration_s=round(time.time() - t0, 1),
        environment=_environment(),
        created=datetime.now().isoformat(timespec="seconds"),
    )
    log.info("xong sau %.0fs — AUT(F1,%dm) = %.4f",
             out.duration_s, out.n_test_periods, out.aut("f1"))
    if save:
        out.save(result_path(cfg.name, settings))
    return out


# --------------------------------------------------------------------------
def result_path(name: str, settings: Settings | None = None) -> Path:
    """Đường dẫn file kết quả của một lượt chạy tên `name`.

    Quy tắc đặt tên chỉ tồn tại ở ĐÂY. Trước đây mỗi script tự ghép
    `config.RESULTS_DIR / f"{tag}.json"`, nên không có nơi nào trả lời được
    câu "kết quả này do lượt chạy nào sinh ra" — chính là gốc của Lỗi 3.
    """
    from tesseract_repro.core import io
    return io.result_path(f"{name}.json", settings)


def run_cached(dataset, cfg: RunConfig, *, force: bool = False,
               save: bool = True,
               settings: Settings | None = None) -> Results:
    """Nạp lại kết quả cũ nếu đã có trên đĩa, nếu không thì chạy `cfg`.

    Gộp hai bản `_run_or_load` từng nằm riêng trong `fig07_algorithm1` và
    `fig10_11_delay` với hai lược đồ đặt tên khác nhau.
    """
    path = result_path(cfg.name, settings)
    if path.exists() and not force:
        log.info("[cache] %s", cfg.name)
        return Results.load(path)
    return run(dataset, cfg, save=save, settings=settings)


# --------------------------------------------------------------------------
def run_static(model_name: str, X_train, y_train, X_test, y_test, *,
               top_k: int | None | Unset = UNSET,
               model_overrides: dict | None = None,
               settings: Settings | None = None) -> dict[str, float]:
    """Một lần huấn luyện/kiểm thử tĩnh (không cuốn chiếu theo thời gian).

    Dùng cho Bảng 1 và các hình thiên lệch không gian, nơi câu hỏi là "F1 bằng
    bao nhiêu dưới bố trí này" chứ không phải "hiệu năng suy giảm ra sao".

    Trả về dict phẳng: f1/precision/recall cho lớp malware, và
    f1_n/precision_n/recall_n cho lớp goodware.
    """
    from tesseract import metrics as tm

    from tesseract_repro.ml import features, models

    # Cùng một quy tắc với `run()`: UNSET -> §2.4 (10.000); None -> toàn bộ.
    # Trước đây hàm này mặc định 10.000 còn `run()` mặc định None, nên cùng
    # một cờ `--top-k` mang hai nghĩa tuỳ script. Giờ chỉ còn một quy tắc.
    if top_k is UNSET:
        top_k = resolve(settings).top_k_features
    if top_k:
        idx = features.fit_selector(X_train, y_train, top_k,
                                    settings=settings)
        X_train, X_test = X_train[:, idx], X_test[:, idx]

    clf = models.build(model_name, **(model_overrides or {}))
    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    res = tm.calculate_metrics(np.asarray(y_test), np.asarray(y_pred))
    return {k: float(v[0]) for k, v in res.items()
            if isinstance(v, list) and v and isinstance(v[0], (int, float,
                                                               np.number))}
