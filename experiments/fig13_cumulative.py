#!/usr/bin/env python
"""Hình 13 — ước lượng TÍCH LUỸ của suy giảm theo thời gian (P2 Phụ lục A.3).

Bản tích luỹ của Hình 6: giá trị tại kỳ k tính trên toàn bộ khoảng [W, W+k∆)
thay vì riêng [W+(k−1)∆, W+k∆). P2 §4.2 nói rõ ước lượng điểm luôn được ưu
tiên, còn tích luỹ "can be misleading if reported on their own".

Script này KHÔNG huấn luyện gì — nó đọc lại kết quả exp01 đã lưu, vì số đếm
tích luỹ (`tp_cumu`, …) đã được `tesseract.metrics` ghi sẵn ở mỗi kỳ.

    python experiments/fig13_cumulative.py
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import config, plotting, theme
from tesseract_repro.ml import experiment
from tesseract_repro.report import reporting

SOURCES = {"drebin": "exp01-drebin-top10000",
           "deepdrebin": "exp01-deepdrebin-top10000"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=list(SOURCES),
                    choices=list(SOURCES))
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    from tesseract import metrics as tm

    fig, axes = plotting.panel(len(args.models))
    rows = []

    for ax, model in zip(axes, args.models):
        path = config.RESULTS_DIR / f"{SOURCES[model]}.json"
        if not path.exists():
            raise SystemExit(f"thiếu {path}; chạy exp01 cho {model} trước")
        m = experiment.Results.load(path).metrics
        n = len(m["f1"])
        x = np.arange(1, n + 1)

        for col, label in plotting.METRICS:
            cml = reporting.cumulative(m, col)
            ax.plot(x, cml, color=theme.SERIES_COLORS[col], linewidth=2,
                    label=f"{label} (mw)")
            ax.plot(x, reporting.cumulative(m, f"{col}_n"),
                    color=theme.SERIES_COLORS[col], linewidth=2,
                    linestyle="--", alpha=0.75, label=f"{label} (gw)")
            rows.append({"model": model, "metric": col,
                         "aut_pnt": round(float(tm.aut(m, col)), 4),
                         "aut_cml": round(reporting.aut_cml(m, col), 4),
                         "last_pnt": round(float(m[col][-1]), 4),
                         "last_cml": round(cml[-1], 4)})

        ax.set_title(f"{model} — Tr 2014, Ts 2015–2018", fontsize=9.5)
        ax.set_xlabel("Kỳ kiểm thử (tháng)")
        ax.set_ylim(0, 1.02)

    axes[0].set_ylabel("Ước lượng tích luỹ")
    out = plotting.finish(
        fig, "fig13-cumulative", legend_from=axes[0],
        title="Hình 13 — ước lượng tích luỹ (so với Hình 6 là ước lượng điểm)")

    df = pd.DataFrame(rows)
    reporting.emit(df, "fig13-cumulative", keys=["model", "metric"])
    print(f"-> {out}")

    print("\n=== Vì sao P2 cảnh báo không nên báo cáo riêng ước lượng tích luỹ ===")
    for model in args.models:
        s = df[df.model == model]
        f1 = s[s.metric == "f1"].iloc[0]
        print(f"  {model:<11} AUT={f1['aut_pnt']:.4f}  AUT_cml={f1['aut_cml']:.4f}"
              f"  (+{f1['aut_cml'] - f1['aut_pnt']:.4f})"
              f" | F1 kỳ cuối: điểm {f1['last_pnt']:.4f} vs tích luỹ"
              f" {f1['last_cml']:.4f}")


if __name__ == "__main__":
    main()
