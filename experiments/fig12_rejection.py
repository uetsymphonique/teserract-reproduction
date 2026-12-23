#!/usr/bin/env python
"""Hình 12 — phân lớp có TỪ CHỐI bằng TRANSCENDENT/ICE (P2 §6.1).

Thay vì buộc phải quyết định mọi mẫu, bộ phân lớp đưa các dự đoán "ít tin cậy"
vào khu cách ly chờ người xem xét. Ngưỡng tin cậy được đặt bằng lý thuyết đánh
giá bảo giác: bộ đánh giá bảo giác quy nạp (ICE).

Các chuỗi trong Hình 12 của P2:
  * F1 (no rejection) — không từ chối ai
  * F1 (keep)         — F1 trên phần GIỮ LẠI
  * F1 (rejection)    — F1 trên phần BỊ TỪ CHỐI
  * Rate of drifting malware / goodware — tỉ lệ mỗi lớp bị cách ly
  * (nền) số mẫu bị cách ly mỗi tháng

HAI ĐIỂM KHÁC BÀI BÁO, CÓ CHỦ Ý
--------------------------------
1. **Ngưỡng bằng phân vị, không bằng tìm kiếm ngẫu nhiên.** P2 không công bố
   con số ngưỡng. Mã phát hành tìm ngưỡng bằng random search gieo hạt từ
   `os.urandom` (transcendent.py:1127) — không tái lập được *theo thiết kế*.
   Ta dùng phân vị trên p-value của tập hiệu chuẩn: một tham số duy nhất là
   tỉ lệ từ chối mục tiêu, tất định, và quét được. `--sweep` quét nhiều mức.

2. **Đường cơ sở lấy từ CÙNG mô hình ICE.** ICE phải cắt một phần tập train
   ra làm tập hiệu chuẩn, nên mô hình yếu hơn mô hình của Hình 6 (vốn dùng cả
   12 tháng). So "có từ chối" với Hình 6 là so hai mô hình khác nhau. Ta in cả
   hai để thấy rõ khoảng cách đó.

    python experiments/fig12_rejection.py --model drebin --sweep 0.05 0.1 0.2 0.3
"""
from __future__ import annotations
import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import conformal, experiment, features, models
from tesseract_repro.ml.datasets import android
from tesseract_repro.settings import defaults

TRAIN_YEAR, PROPER_MONTHS = 2014, 8        # 8 tháng train + 4 tháng hiệu chuẩn


def _f1(y_true, y_pred) -> float:
    from sklearn.metrics import f1_score
    if len(y_true) == 0:
        return float("nan")
    return float(f1_score(y_true, y_pred, pos_label=1, zero_division=0))


def build_ice(ds, model: str, top_k: int | None):
    """Chia ICE, huấn luyện, trả về mô hình + điểm bảo giác của tập hiệu chuẩn."""
    from tesseract import temporal

    X_tr, X_tests, y_tr, y_tests, t_tr, t_tests = \
        temporal.time_aware_train_test_split(
            ds.X, ds.y, ds.t, train_size=defaults().train_months,
            test_size=defaults().test_months, granularity=defaults().granularity)

    if top_k:
        idx = features.fit_selector(X_tr, y_tr, top_k)
        X_tr = X_tr[:, idx]
        X_tests = [x[:, idx] for x in X_tests]

    # chia ProperTr / Cal theo THỜI GIAN (giữ C1), không phải ngẫu nhiên
    Xp, Xc, yp, yc, tp, tc = temporal.time_aware_train_test_split(
        X_tr, y_tr, t_tr, train_size=PROPER_MONTHS,
        test_size=defaults().train_months - PROPER_MONTHS,
        granularity=defaults().granularity)
    Xc, yc, tc = Xc[0], yc[0], tc[0]
    print(f"  ICE: ProperTr={len(yp):,} mẫu (mw {100*yp.mean():.1f}%) | "
          f"Cal={len(yc):,} mẫu (mw {100*yc.mean():.1f}%)")

    clf = models.build(model)
    clf.fit(Xp, yp)

    # Hiệu chuẩn: NCM dùng nhãn THẬT; p-value của tập hiệu chuẩn so với chính nó
    cal_ncms = conformal.svm_ncm(clf.decision_function(Xc), yc)
    cal_p = conformal.cred_p_values(cal_ncms, yc, cal_ncms, yc)
    return clf, (cal_ncms, yc, cal_p), (X_tests, y_tests, t_tests)


def run_rejection(clf, cal, tests, reject_rate: float) -> pd.DataFrame:
    cal_ncms, cal_y, cal_p = cal
    X_tests, y_tests, _ = tests
    thr = conformal.quantile_thresholds(cal_p, cal_y, reject_rate)

    rows = []
    for i, (Xt, yt) in enumerate(zip(X_tests, y_tests), start=1):
        y_pred = clf.predict(Xt)
        # NCM lúc test dùng nhãn DỰ ĐOÁN — nhãn thật chưa biết
        ncms = conformal.svm_ncm(clf.decision_function(Xt), y_pred)
        p = conformal.cred_p_values(cal_ncms, cal_y, ncms, y_pred)
        keep = conformal.keep_mask(p, y_pred, thr)

        n_rej = int((~keep).sum())
        mw, gw = yt == 1, yt == 0
        rows.append({
            "period": i, "n": len(yt),
            "f1_norej": _f1(yt, y_pred),
            "f1_keep": _f1(yt[keep], y_pred[keep]),
            "f1_rej": _f1(yt[~keep], y_pred[~keep]),
            "n_rejected": n_rej,
            "reject_frac": n_rej / len(yt),
            # "tỉ lệ trôi dạt": phần mỗi lớp (nhãn thật) bị cách ly
            "drift_mw": float((~keep)[mw].mean()) if mw.any() else np.nan,
            "drift_gw": float((~keep)[gw].mean()) if gw.any() else np.nan,
        })
    return pd.DataFrame(rows)


def _plot(df: pd.DataFrame, model: str, reject_rate: float):
    fig, (ax,) = plotting.panel(1, width=8.2, height=3.8, sharey=False)
    # nền: số mẫu bị cách ly mỗi tháng (trục phải — ĐẾM, không phải tỉ lệ, nên
    # không vi phạm quy tắc "một trục": đây là histogram nền, không phải chuỗi
    # cùng thang với các đường tỉ lệ)
    bg = ax.twinx()
    bg.bar(df.period, df.n_rejected, color=theme.GRID, width=0.85, zorder=0)
    bg.set_ylabel("Số mẫu bị cách ly / tháng", color="#8a8a8a", fontsize=8.5)
    bg.tick_params(colors="#8a8a8a", labelsize=8)
    bg.grid(False)
    bg.set_zorder(0)
    ax.set_zorder(1)
    ax.patch.set_visible(False)

    ax.plot(df.period, df.f1_norej, color="#6f6f6f", lw=2,
            label="F1 — không từ chối")
    ax.plot(df.period, df.f1_keep, color="#257de0", lw=2,
            label="F1 — phần giữ lại")
    ax.plot(df.period, df.f1_rej, color="#00b894", lw=1.6, ls="--",
            label="F1 — phần bị từ chối")
    ax.plot(df.period, df.drift_mw, color="#f47230", lw=0, marker="x",
            ms=5, label="tỉ lệ mw bị cách ly")
    ax.plot(df.period, df.drift_gw, color="#f47230", lw=0, marker="o",
            ms=4, mfc="none", label="tỉ lệ gw bị cách ly")
    ax.set_xlabel("Kỳ kiểm thử (tháng)")
    ax.set_ylabel("Điểm số / tỉ lệ")
    ax.set_ylim(0, 1.02)
    ax.legend(ncols=3, fontsize=7.5, loc="upper center")
    fig.suptitle(f"Hình 12 — {model}: từ chối bằng ICE "
                 f"(ngưỡng phân vị {reject_rate:.0%} trên tập hiệu chuẩn)",
                 x=0.01, ha="left", fontsize=10.5)
    return plotting.save(fig, f"fig12-{model}")


def main() -> None:
    # DeepDrebin cần NCM dựa trên SoftMax, chưa hiện thực -> chỉ Drebin.
    ap = cli.standard_parser(__doc__, model=["drebin"], top_k=True)
    ap.add_argument("--reject-rate", type=float, default=0.10,
                    help="tỉ lệ từ chối mục tiêu, đặt trên TẬP HIỆU CHUẨN")
    ap.add_argument("--sweep", nargs="*", type=float,
                    default=[0.05, 0.10, 0.20, 0.30])
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    ds = android.load()
    print(ds.summary())
    print(f"\n### Hình 12 — từ chối bảo giác ({args.model})")

    clf, cal, tests = build_ice(ds, args.model, args.top_k)

    main_df = run_rejection(clf, cal, tests, args.reject_rate)
    io.write_csv(main_df, io.result_path(f"fig12-{args.model}.csv"),
                 keys=["period"])
    print(f"  -> {_plot(main_df, args.model, args.reject_rate)}")

    # --- quét tỉ lệ từ chối: đánh đổi hiệu năng / chi phí cách ly ---------
    print(f"\n  {'từ chối':>9} {'AUT F1 giữ lại':>16} {'AUT F1 gốc':>12} "
          f"{'% thực loại':>12} {'mw bị loại':>11} {'gw bị loại':>11}")
    rows = []
    for q in sorted(set(args.sweep) | {args.reject_rate}):
        d = main_df if q == args.reject_rate else run_rejection(clf, cal, tests, q)
        aut_keep = float(tm.aut(list(d.f1_keep.fillna(0)), "f1"))
        aut_base = float(tm.aut(list(d.f1_norej), "f1"))
        rows.append({"reject_rate": q, "aut_f1_keep": round(aut_keep, 4),
                     "aut_f1_norej": round(aut_base, 4),
                     "actual_reject": round(float(d.reject_frac.mean()), 4),
                     "drift_mw": round(float(d.drift_mw.mean()), 4),
                     "drift_gw": round(float(d.drift_gw.mean()), 4)})
        r = rows[-1]
        print(f"  {q:>8.0%} {aut_keep:>16.4f} {aut_base:>12.4f} "
              f"{r['actual_reject']:>11.1%} {r['drift_mw']:>10.1%} "
              f"{r['drift_gw']:>10.1%}")
    io.write_csv(pd.DataFrame(rows),
                 io.result_path(f"fig12-{args.model}-sweep.csv"),
                 keys=["reject_rate"])

    # --- so với Hình 6 (mô hình dùng CẢ 12 tháng, không cắt hiệu chuẩn) ---
    ref = experiment.Results.load(
        io.result_path("exp01-drebin-top10000.json"))
    print("\n  Đường cơ sở:")
    print(f"    mô hình ICE (8 tháng train):  AUT(F1,48m) = "
          f"{float(tm.aut(list(main_df.f1_norej), 'f1')):.4f}")
    print(f"    Hình 6 (12 tháng train):      AUT(F1,48m) = "
          f"{ref.aut('f1'):.4f}")
    print("    (chênh lệch là CÁI GIÁ của việc cắt tập hiệu chuẩn, "
          "không phải tác dụng của từ chối)")


if __name__ == "__main__":
    main()
