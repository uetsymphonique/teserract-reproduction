"""Thuật toán 1 của P2 (§4.3) — dò tỉ lệ malware φ trong tập huấn luyện.

Bài toán tối ưu (P2, công thức 5):

    maximise_φ {P}   với ràng buộc   E ≤ E_max

trong đó P ∈ {F1, Precision, Recall} của **lớp malware**, và mỗi mục tiêu có một
định nghĩa sai số riêng (§4.3):

    P = F1        → E = 1 − Accuracy      (phạt cả FP lẫn FN)
    P = Precision → E = FNR               (lỗi là mw bị bỏ sót)
    P = Recall    → E = FPR               (lỗi là gw bị báo nhầm)

`tesseract.metrics.error_rate` đã hiện thực đúng ba định nghĩa này, nên ta dùng lại.

TẠI SAO KHÔNG DÙNG `tesseract.spatial.search_optimal_train_ratio`
------------------------------------------------------------------
Mã nguồn tác giả phát hành có một hàm cùng mục đích, nhưng nó hiện thực **bản
hội nghị (P1)** chứ không phải Thuật toán 1 như P2 mô tả. Năm điểm lệch, đã đối
chiếu từng dòng:

1.  **Miền dò.** P2 §4.3 nói rõ: "we relax the constraint on line 6 from
    (σ̂ ≤ φ ≤ 0.5) to a broader range of (µ ≤ φ ≤ 1.0)". Nhưng hàm phát hành để
    mặc định `end_tr_rate=0.6`, và `tr_proportions = np.arange(start, end+step,
    step)` → lưới dừng ở 0.60. **Với tham số mặc định, hàm này không thể tìm ra
    φ*_Rec = 0.95 mà chính Bảng 3 của P2 công bố.**

2.  **Ưu tiên điểm bất định.** P2 §4.3: "we prioritize the most uncertain points
    (e.g., points close to the decision boundary of the SVM)" khi hạ mẫu goodware.
    Nhưng `downsample_to_rate(y, ...)` chỉ nhận **mảng nhãn** — không có X, không
    có bộ phân lớp. Nó *không thể* ưu tiên theo khoảng cách tới siêu phẳng. Thực
    tế nó lấy mẫu đều ngẫu nhiên.

3.  **Không gian đặc trưng.** Hàm phát hành huấn luyện trên toàn bộ ~2,66 triệu
    đặc trưng, trong khi §2.4 nói mọi thực nghiệm sau đó dùng top-10k.

4.  **RNG không gieo hạt.** Lấy mẫu bằng `random.sample` của Python, dòng
    `random.seed(33)` bị comment ở `spatial.py:257`. Xem `tesseract_repro.sampling`.

5.  **Luật chọn.** `find_optimal_train_ratio` sắp xếp AUT giảm dần rồi trả về
    điểm đầu tiên thoả sai số — nó bỏ qua bước khởi tạo φ* = σ̂ ở dòng 5 và điều
    kiện "chỉ thay nếu *tốt hơn*" ở dòng 11 của Thuật toán 1.

Nên module này chép thẳng từ mã giả của Thuật toán 1, có gieo hạt, có top-k.
Điểm 2 (ưu tiên điểm bất định) **chúng tôi cũng không hiện thực** — và nói rõ
điều đó, vì bài báo không mô tả đủ chi tiết để tái lập: không nêu lấy khoảng
cách từ bộ phân lớp nào, huấn luyện ở vòng nào, hay xử lý ra sao khi φ thay đổi
làm siêu phẳng dịch. Ta dùng lấy mẫu đều, giống hệt mã phát hành.

MỘT LƯỢT LƯỚI, BA CÂU TRẢ LỜI
------------------------------
Mã phát hành chạy lại toàn bộ lưới cho mỗi mục tiêu (3 × 19 lần huấn luyện).
Không cần: với mỗi φ, một lần huấn luyện cho ra đủ tp/fp/tn/fn, từ đó suy ra cả
ba AUT và cả ba sai số. Ta huấn luyện 19 lần thay vì 57.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

import numpy as np

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

log = logging.getLogger(__name__)

__all__ = ["TARGETS", "EMAX", "GridPoint", "search_phi", "pick_phi"]

TARGETS = ("f1", "precision", "recall")

# P2 §4.4: "Emax = 5% cho φ*_Rec, 10% cho φ*_F1, 15% cho φ*_Prec".
EMAX: dict[str, float] = {"f1": 0.10, "precision": 0.15, "recall": 0.05}


@dataclass
class GridPoint:
    """Một điểm trên lưới φ, kèm cả ba chỉ số và cả ba sai số."""
    phi: float                      # tỉ lệ mw yêu cầu
    phi_actual: float               # tỉ lệ mw thực sự đạt được
    n_train: int
    n_mw: int
    n_gw: int
    aut: dict[str, float] = field(default_factory=dict)
    error: dict[str, float] = field(default_factory=dict)
    is_baseline: bool = False       # True cho điểm khởi tạo φ = σ̂ (dòng 5)

    def row(self) -> dict:
        return {"phi": self.phi, "phi_actual": round(self.phi_actual, 4),
                "n_train": self.n_train, "n_mw": self.n_mw, "n_gw": self.n_gw,
                "is_baseline": self.is_baseline,
                **{f"aut_{m}": round(self.aut[m], 4) for m in TARGETS},
                **{f"err_{m}": round(self.error[m], 4) for m in TARGETS}}


def _evaluate(model: str, X_tr, y_tr, t_tr, X_vals, y_vals, t_vals,
              model_overrides: dict | None = None) -> tuple[dict, dict]:
    """Huấn luyện một lần, trả về (AUT, sai số) cho cả ba mục tiêu."""
    from tesseract import evaluation, metrics as tm

    from tesseract_repro.ml import models

    clf = models.build(model, **(model_overrides or {}))
    res = evaluation.fit_predict_update(
        clf, X_tr, list(X_vals), y_tr, list(y_vals), t_tr, list(t_vals))
    return ({m: float(tm.aut(res, m)) for m in TARGETS},
            {m: float(tm.error_rate(res, m)) for m in TARGETS})


def search_phi(X, y, t, *, model: str,
               proper_train_size: int = 8,
               validation_size: int = 1,
               granularity: str | None = None,
               mu: float = 0.05,
               phi_max: float = 1.0,
               top_k: int | None | Unset = UNSET,
               seed: int | None = None,
               model_overrides: dict | None = None,
               settings: Settings | None = None) -> list[GridPoint]:
    """Pha khởi tạo + dò lưới của Thuật toán 1 (dòng 1–10).

    `X, y, t` là **toàn bộ tập huấn luyện** Tr (ví dụ 12 tháng của 2014). Hàm tự
    chia thành ProperTr (`proper_train_size` tháng đầu) và Val (phần còn lại, cắt
    thành các lát `validation_size` tháng) — đúng dòng 1–2.

    Mặc định 8 + 4 tháng, khớp chú thích Hình 7 của P2: "the final four months of
    data in the training set are utilized as the validation set".

    Trả về danh sách điểm lưới; phần tử đầu là điểm khởi tạo φ = σ̂ (dòng 5).
    """
    from tesseract import temporal

    from tesseract_repro.ml import features, sampling

    st = resolve(settings)
    if granularity is None:
        granularity = st.granularity
    if seed is None:
        seed = st.seed
    if top_k is UNSET:
        top_k = st.top_k_features

    # --- dòng 1–2: chia ProperTr / Val theo thời gian ---------------------
    Xp, X_vals, yp, y_vals, tp, t_vals = temporal.time_aware_train_test_split(
        X, y, t, train_size=proper_train_size, test_size=validation_size,
        granularity=granularity)

    if not temporal.assert_train_test_temporal_consistency(tp, t_vals[0]):
        raise AssertionError("vi phạm C1 giữa ProperTr và Val")

    # --- dòng 1: ép δ = σ̂ trên Val (ràng buộc C3) -------------------------
    # Tỉ lệ tự nhiên đã ~10% nên bước này thường là no-op, nhưng Thuật toán 1
    # yêu cầu rõ ràng nên ta làm, và ghi lại nếu nó thực sự cắt mẫu.
    for i in range(len(y_vals)):
        before = len(y_vals[i])
        X_vals[i], y_vals[i], t_vals[i] = sampling.to_mw_rate(
            X_vals[i], y_vals[i], t_vals[i], st.malware_rate, seed=seed)
        if len(y_vals[i]) != before:
            log.info("  Val[%d]: %d -> %d mẫu để đạt δ=σ̂", i, before,
                     len(y_vals[i]))

    log.info("ProperTr=%d mẫu (mw %.1f%%) | Val=%d lát, %d mẫu (mw %.1f%%)",
             len(yp), 100 * yp.mean(), len(y_vals),
             sum(len(v) for v in y_vals),
             100 * np.mean([v.mean() for v in y_vals]))

    # --- chọn đặc trưng MỘT LẦN trên ProperTr -----------------------------
    # Có chủ ý: nếu chọn lại cho từng φ thì φ thay đổi đồng thời cả không gian
    # đặc trưng lẫn phân phối lớp, không còn tách được ảnh hưởng của φ.
    if top_k:
        idx = features.fit_selector(Xp, yp, top_k)
        Xp = Xp[:, idx]
        X_vals = [v[:, idx] for v in X_vals]

    points: list[GridPoint] = []

    # --- dòng 3–5: khởi tạo bằng tỉ lệ tự nhiên σ̂ -------------------------
    aut, err = _evaluate(model, Xp, yp, tp, X_vals, y_vals, t_vals,
                         model_overrides)
    points.append(GridPoint(
        phi=float(yp.mean()), phi_actual=float(yp.mean()), n_train=len(yp),
        n_mw=int(yp.sum()), n_gw=int((yp == 0).sum()),
        aut=aut, error=err, is_baseline=True))
    log.info("  σ̂ = %.3f -> AUT(F1)=%.4f  E(F1)=%.4f",
             yp.mean(), aut["f1"], err["f1"])

    # --- dòng 6–10: dò lưới ----------------------------------------------
    grid = np.arange(mu, phi_max, mu)
    for phi in grid:
        phi = round(float(phi), 10)
        Xg, yg, tg = sampling.to_mw_rate(Xp, yp, tp, phi, seed=seed)
        if int(yg.sum()) != int(yp.sum()):
            # Thuật toán 1 dòng 7 chỉ hạ mẫu *goodware*. Nếu mw cũng bị cắt thì
            # φ đã vượt quá khả năng của tập; ghi lại thay vì im lặng.
            log.warning("  φ=%.2f: mw bị cắt %d -> %d (không chỉ hạ gw)",
                        phi, int(yp.sum()), int(yg.sum()))
        aut, err = _evaluate(model, Xg, yg, tg, X_vals, y_vals, t_vals,
                             model_overrides)
        points.append(GridPoint(
            phi=phi, phi_actual=float(yg.mean()), n_train=len(yg),
            n_mw=int(yg.sum()), n_gw=int((yg == 0).sum()),
            aut=aut, error=err))
        log.info("  φ=%.2f (n=%6d, mw %.1f%%) -> AUT F1=%.4f Pr=%.4f Rec=%.4f"
                 " | E F1=%.4f Pr=%.4f Rec=%.4f", phi, len(yg),
                 100 * yg.mean(), aut["f1"], aut["precision"], aut["recall"],
                 err["f1"], err["precision"], err["recall"])
    return points


def pick_phi(points: list[GridPoint], target: str,
             emax: float | None = None) -> tuple[float, float, float]:
    """Dòng 5 và 11–14 của Thuật toán 1: chọn φ* cho một mục tiêu.

    Khởi tạo bằng điểm σ̂, rồi chỉ thay khi điểm lưới **tốt hơn thật sự** và
    thoả ràng buộc sai số. Đây là chỗ khác `find_optimal_train_ratio` của mã
    phát hành, vốn chỉ sắp xếp AUT giảm dần rồi lấy điểm hợp lệ đầu tiên.

    Trả về (φ*, AUT tại φ*, sai số tại φ*).
    """
    if target not in TARGETS:
        raise ValueError(f"mục tiêu không hợp lệ: {target}")
    emax = EMAX[target] if emax is None else emax

    base = next(p for p in points if p.is_baseline)
    best_phi, best_p, best_e = base.phi, base.aut[target], base.error[target]

    for p in points:
        if p.is_baseline:
            continue
        if p.aut[target] > best_p and p.error[target] <= emax:
            best_phi, best_p, best_e = p.phi, p.aut[target], p.error[target]
    return best_phi, best_p, best_e
