#!/usr/bin/env python
"""Hình 1 — phân bố tập dữ liệu Android theo tháng.

Histogram chồng goodware/malware từ 01/2014 đến 12/2018, kèm đường đứt dọc đánh
dấu ranh giới train (2014) / test (2015–2018).

    python experiments/fig01_dataset_overview.py
"""
from __future__ import annotations

import collections

import pandas as pd

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml.datasets import android


def main() -> None:
    cli.standard_parser(__doc__).parse_args()   # để `--help` trả lời đồng nhất
    tesseract_repro.setup_logging()
    ds = android.load()
    print(ds.summary(), end="\n\n")

    counts: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for date, label in zip(ds.t, ds.y):
        counts[f"{date.year}-{date.month:02d}"][int(label)] += 1

    df = (pd.DataFrame
          .from_dict({k: {"goodware": v[0], "malware": v[1]}
                      for k, v in counts.items()}, orient="index")
          .sort_index())
    df.index.name = "month"
    df["total"] = df.sum(axis=1)
    df["mw_rate"] = (df["malware"] / df["total"]).round(4)

    csv = io.result_path("fig1-distribution.csv")
    df.to_csv(csv)

    # --- đối chiếu với con số P2 công bố ---
    print(f"tháng          : {len(df)} (kỳ vọng 60)")
    print(f"tổng mẫu       : {df['total'].sum():,} "
          f"(P2: {reference.EXPECTED_N_SAMPLES:,})")
    print(f"malware        : {df['malware'].sum():,} "
          f"(P2: {reference.EXPECTED_N_MALWARE:,})")
    print(f"goodware       : {df['goodware'].sum():,} "
          f"(P2: {reference.EXPECTED_N_GOODWARE:,})")
    print(f"tỉ lệ mw/tháng : TB {df['mw_rate'].mean():.1%}  "
          f"[{df['mw_rate'].min():.1%} – {df['mw_rate'].max():.1%}]  "
          f"(P2 nói 'khoảng 10% mỗi tháng')")

    # --- hình ---
    fig, (ax,) = plotting.panel(1, width=10, height=3.4, sharey=False)
    x = range(len(df))
    ax.bar(x, df["goodware"], width=0.82, color="#9dc8f7",
           label="Goodware", linewidth=0)
    ax.bar(x, df["malware"], width=0.82, bottom=df["goodware"],
           color="#1b64be", label="Malware", linewidth=0)

    split = 12                       # 01/2015
    ax.axvline(split - 0.5, color=theme.INK, linestyle="--", linewidth=1.2)
    ax.annotate("train 2014  |  test 2015–2018",
                xy=(split - 0.5, ax.get_ylim()[1] * 0.93),
                xytext=(4, 0), textcoords="offset points",
                fontsize=8.5, color=theme.INK)

    ticks = [i for i, m in enumerate(df.index) if m.endswith("-01")]
    ax.set_xticks(ticks)
    ax.set_xticklabels([df.index[i][:4] for i in ticks])
    ax.set_xlabel("Tháng")
    ax.set_ylabel("Số ứng dụng")
    ax.set_title(f"Hình 1 — phân bố {df['total'].sum():,} ứng dụng Android "
                 f"theo tháng", loc="left", fontsize=10)
    ax.legend(loc="upper right", ncols=2)
    ax.set_axisbelow(True)
    ax.grid(axis="x", visible=False)

    png = plotting.save(fig, "fig1-distribution")
    print(f"\nđã ghi {png}\n        {csv}")


if __name__ == "__main__":
    main()
