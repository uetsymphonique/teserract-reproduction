#!/usr/bin/env python
"""Thực nghiệm 1 — suy giảm hiệu năng theo thời gian và cửa sổ quan sát τ.

Tái lập Hình 6 và Bảng 2 của P2: huấn luyện trên dữ liệu 2014, kiểm thử từng
tháng suốt 2015–2018 (48 kỳ), rồi tính AUT(F1) ở các cửa sổ τ ∈ {3,6,12,24,48}.

Số đích của bài báo: AUT(F1,48m) = 0.50 (Drebin) và 0.49 (DeepDrebin).

Ví dụ
-----
    python experiments/fig06_decay_and_tau.py                   # Drebin, đủ đặc trưng
    python experiments/fig06_decay_and_tau.py --top-k 10000     # sau chọn đặc trưng (§2.4)
    python experiments/fig06_decay_and_tau.py --model deepdrebin
"""
from __future__ import annotations

import argparse

import tesseract_repro
from tesseract_repro.ml import experiment
from tesseract_repro.report import reporting
from tesseract_repro.ml.datasets import android


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="drebin",
                    choices=["drebin", "deepdrebin"])
    ap.add_argument("--top-k", type=int, default=None,
                    help="giảm còn k đặc trưng theo |w| (P2 dùng 10000)")
    ap.add_argument("--seed", type=int, default=None,
                    help="seed của mô hình (chỉ có tác dụng với deepdrebin)")
    ap.add_argument("--name", default=None, help="tên file kết quả")
    ap.add_argument("--rebuild-cache", action="store_true")
    args = ap.parse_args()

    tesseract_repro.setup_logging()

    ds = android.load(force_rebuild=args.rebuild_cache)
    print(ds.summary(), end="\n\n")

    name = args.name or (
        f"exp01-{args.model}" + (f"-top{args.top_k}" if args.top_k else "-full")
        + (f"-seed{args.seed}" if args.seed is not None else ""))
    cfg = experiment.RunConfig(
        name=name, model=args.model, top_k_features=args.top_k,
        model_overrides={} if args.seed is None else {"seed": args.seed})
    res = experiment.run(ds, cfg)

    print("\n" + "=" * 62)
    print(reporting.summarise(res, args.model))
    print("=" * 62)

    df = reporting.table2(res, args.model)
    if not df.empty:
        print("\nBảng 2 — AUT(F1) theo cửa sổ quan sát τ")
        print(df.to_string(index=False))

    print("\nHình 6 — F1 theo từng tháng kiểm thử")
    print(reporting.per_period(res).round(3).to_string())


if __name__ == "__main__":
    main()
