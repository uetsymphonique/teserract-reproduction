#!/usr/bin/env python
"""Hình 3 & Hình 5 — thiên lệch không gian trong kiểm thử và trong huấn luyện.

Hình 3: cố định tập train (2014, tỉ lệ mw tự nhiên), quét %mw của tập **test**.
        P2: tăng %mw trong test làm Precision(mw) tăng giả tạo → F1 phồng lên.

Hình 5: quét %mw của tập **train**, đo ở hai điều kiện test (10% và 90% mw).
        P2: tăng %mw trong train làm Recall(mw) tăng, Precision(mw) giảm.

Cả hai đều train trên 2014 và test trên 2015–2018, dùng không gian đặc trưng
top-10k (§2.4 nói mọi thực nghiệm sau đó đều dùng bản rút gọn này).

    python experiments/fig03_05_spatial_bias.py --model drebin
"""
from __future__ import annotations

import json

import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, config, io, plotting, theme
from tesseract_repro.ml import experiment, sampling
from tesseract_repro.ml.datasets import android

TRAIN_YEARS = [2014]
TEST_YEARS = [2015, 2016, 2017, 2018]


def _slice(ds, years):
    m = sampling.years_mask(ds.t, years)
    return ds.X[m], ds.y[m], ds.t[m]


def figure3(ds, model: str) -> pd.DataFrame:
    """Train cố định; quét %mw trong test."""
    Xtr, ytr, ttr = _slice(ds, TRAIN_YEARS)
    Xte, yte, tte = _slice(ds, TEST_YEARS)
    print(f"  train: {sampling.describe(ytr)}")

    rows = []
    for rate in config.MW_RATES:
        Xs, ys, _ = sampling.to_mw_rate(Xte, yte, tte, rate)
        m = experiment.run_static(model, Xtr, ytr, Xs, ys)
        rows.append({"mw_rate_test": rate, "n_test": len(ys), **m})
        print(f"    test %mw={rate:>4.0%} ({len(ys):>7,} mẫu) -> "
              f"F1(mw)={m['f1']:.3f}  P(mw)={m['precision']:.3f}  "
              f"R(mw)={m['recall']:.3f}  F1(gw)={m['f1_n']:.3f}")
    return pd.DataFrame(rows)


def figure5(ds, model: str) -> pd.DataFrame:
    """Quét %mw trong train; đo ở test 10% và test 90%."""
    Xtr0, ytr0, ttr0 = _slice(ds, TRAIN_YEARS)
    Xte0, yte0, tte0 = _slice(ds, TEST_YEARS)

    tests = {}
    for ts in (0.10, 0.90):
        tests[ts] = sampling.to_mw_rate(Xte0, yte0, tte0, ts)

    rows = []
    for rate in config.MW_RATES:
        Xtr, ytr, _ = sampling.to_mw_rate(Xtr0, ytr0, ttr0, rate)
        for ts, (Xte, yte, _) in tests.items():
            m = experiment.run_static(model, Xtr, ytr, Xte, yte)
            rows.append({"mw_rate_train": rate, "mw_rate_test": ts,
                         "n_train": len(ytr), **m})
            print(f"    train %mw={rate:>4.0%} ({len(ytr):>6,}) | "
                  f"test %mw={ts:>4.0%} -> F1(mw)={m['f1']:.3f}  "
                  f"P(mw)={m['precision']:.3f}  R(mw)={m['recall']:.3f}")
    return pd.DataFrame(rows)


def _plot(df, xcol, title, name, panels=None):
    groups = [(None, df)] if panels is None else list(df.groupby(panels))
    fig, axes = plotting.panel(len(groups), width=5.2, height=3.6)
    for ax, (key, sub) in zip(axes, groups):
        sub = sub.sort_values(xcol)
        x = sub[xcol] * 100
        for col, label in plotting.METRICS:
            ax.plot(x, sub[col], color=theme.SERIES_COLORS[col],
                    linewidth=2, marker="o", markersize=5,
                    label=f"{label} (mw)")
            ax.plot(x, sub[f"{col}_n"], color=theme.SERIES_COLORS[col],
                    linewidth=2, linestyle="--", marker="s", markersize=4,
                    alpha=0.75, label=f"{label} (gw)")
        ax.set_xticks([r * 100 for r in config.MW_RATES])
        ax.set_xlabel(f"%mw ({'test' if 'test' in xcol else 'train'})")
        ax.set_ylim(0, 1.02)
        if key is not None:
            ax.set_title(f"test %mw = {key:.0%}", fontsize=9.5)
    axes[0].set_ylabel("Điểm số")
    axes[0].legend(ncols=3, fontsize=7.5, loc="lower left")
    return plotting.finish(fig, name, title=title)


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True)
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = android.load()
    print(ds.summary(), end="\n\n")

    print("Hình 3 — thiên lệch không gian trong KIỂM THỬ")
    f3 = figure3(ds, args.model)
    io.write_csv(f3, config.RESULTS_DIR / f"fig3-{args.model}.csv",
                 keys=["mw_rate_test"])
    p = _plot(f3, "mw_rate_test",
              f"Hình 3 — {args.model}: quét %mw trong tập test",
              f"fig3-{args.model}")
    print(f"  -> {p}\n")

    print("Hình 5 — thiên lệch không gian trong HUẤN LUYỆN")
    f5 = figure5(ds, args.model)
    io.write_csv(f5, config.RESULTS_DIR / f"fig5-{args.model}.csv",
                 keys=["mw_rate_train", "mw_rate_test"])
    p = _plot(f5, "mw_rate_train",
              f"Hình 5 — {args.model}: quét %mw trong tập train",
              f"fig5-{args.model}", panels="mw_rate_test")
    print(f"  -> {p}")

    # --- kiểm chứng xu hướng mà P2 khẳng định ---
    print("\n=== Kiểm chứng xu hướng P2 tuyên bố ===")
    a = f3.sort_values("mw_rate_test")
    print(f"Hình 3: %mw test 10%->90%  Precision(mw) {a['precision'].iloc[0]:.3f}"
          f" -> {a['precision'].iloc[-1]:.3f}  "
          f"{'TĂNG ✔' if a['precision'].iloc[-1] > a['precision'].iloc[0] else 'KHÔNG tăng ✘'}")
    print(f"        F1(mw) {a['f1'].iloc[0]:.3f} -> {a['f1'].iloc[-1]:.3f}  "
          f"{'phồng lên ✔' if a['f1'].iloc[-1] > a['f1'].iloc[0] else 'KHÔNG ✘'}")
    print(f"        Precision(gw) {a['precision_n'].iloc[0]:.3f} -> "
          f"{a['precision_n'].iloc[-1]:.3f}  "
          f"{'GIẢM ✔' if a['precision_n'].iloc[-1] < a['precision_n'].iloc[0] else 'KHÔNG ✘'}")
    for ts, sub in f5.groupby("mw_rate_test"):
        sub = sub.sort_values("mw_rate_train")
        print(f"Hình 5 (test {ts:.0%}): %mw train 10%->90%  "
              f"Recall(mw) {sub['recall'].iloc[0]:.3f}->{sub['recall'].iloc[-1]:.3f} "
              f"{'TĂNG ✔' if sub['recall'].iloc[-1] > sub['recall'].iloc[0] else '✘'}"
              f" | Precision(mw) {sub['precision'].iloc[0]:.3f}->"
              f"{sub['precision'].iloc[-1]:.3f} "
              f"{'GIẢM ✔' if sub['precision'].iloc[-1] < sub['precision'].iloc[0] else '✘'}")


if __name__ == "__main__":
    main()
