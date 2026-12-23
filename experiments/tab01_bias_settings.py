#!/usr/bin/env python
"""Bảng 1 — thiên lệch không gian (cột) × thiên lệch thời gian (dòng).

Bốn bố trí thực nghiệm, mỗi bố trí đo ở 4 tổ hợp (%mw train, %mw test).
Bố trí khung thời gian đọc từ các ô đen/xám của bảng gốc (xem
`config.TABLE1_SETTINGS`); `pdftotext` làm mất màu nên phải render trang ra ảnh.

Giá trị báo cáo là **F1 của lớp malware**.

    python experiments/tab01_bias_settings.py --model drebin
"""
from __future__ import annotations

import argparse
import itertools

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import config, io
from tesseract_repro.ml import experiment, sampling
from tesseract_repro.ml.datasets import android

RATES = (10, 90)


def _cell_static(ds, spec, model, tr, ts) -> float:
    tr_mask = sampling.class_year_mask(ds.y, ds.t,
                                       spec["train_gw"], spec["train_mw"])
    te_mask = sampling.class_year_mask(ds.y, ds.t,
                                       spec["test_gw"], spec["test_mw"])
    Xtr, ytr, ttr = ds.X[tr_mask], ds.y[tr_mask], ds.t[tr_mask]
    Xte, yte, tte = ds.X[te_mask], ds.y[te_mask], ds.t[te_mask]
    Xtr, ytr, _ = sampling.to_mw_rate(Xtr, ytr, ttr, tr / 100)
    Xte, yte, _ = sampling.to_mw_rate(Xte, yte, tte, ts / 100)
    return experiment.run_static(model, Xtr, ytr, Xte, yte)["f1"]


def _cell_kfold(ds, model, tr, ts, n_splits=10) -> float:
    """10-fold CV, hạ mẫu train/test về tỉ lệ yêu cầu bên trong từng fold."""
    skf = StratifiedKFold(n_splits=n_splits, shuffle=True,
                          random_state=config.SEED)
    scores = []
    for k, (i_tr, i_te) in enumerate(skf.split(np.zeros(len(ds.y)), ds.y), 1):
        Xtr, ytr, _ = sampling.to_mw_rate(
            ds.X[i_tr], ds.y[i_tr], ds.t[i_tr], tr / 100)
        Xte, yte, _ = sampling.to_mw_rate(
            ds.X[i_te], ds.y[i_te], ds.t[i_te], ts / 100)
        f1 = experiment.run_static(model, Xtr, ytr, Xte, yte)["f1"]
        scores.append(f1)
        print(f"      fold {k:>2}/{n_splits}: F1={f1:.3f}", flush=True)
    return float(np.mean(scores))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="drebin",
                    choices=["drebin", "deepdrebin"])
    ap.add_argument("--settings", nargs="*", default=None,
                    help="chỉ chạy một số dòng, mặc định chạy hết")
    ap.add_argument("--folds", type=int, default=10)
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = android.load()
    print(ds.summary(), end="\n\n")

    settings = args.settings or list(config.TABLE1_SETTINGS)
    rows = []
    for name in settings:
        spec = config.TABLE1_SETTINGS[name]
        print(f"--- {config.TABLE1_ROW_LABELS[name]} ---", flush=True)
        for ts, tr in itertools.product(RATES, RATES):
            print(f"  Ts={ts}% Tr={tr}%", flush=True)
            f1 = (_cell_kfold(ds, args.model, tr, ts, args.folds)
                  if spec is None else _cell_static(ds, spec, args.model, tr, ts))
            paper = reference.PAPER_TABLE1[(name, args.model, ts, tr)]
            rows.append({"setting": name, "ts": ts, "tr": tr,
                         "ours": round(f1, 3), "paper": paper,
                         "diff": round(f1 - paper, 3),
                         "ok": abs(f1 - paper) <= 0.05})
            print(f"    -> F1={f1:.3f}  (bài báo {paper:.2f}, "
                  f"lệch {f1 - paper:+.3f})", flush=True)

    df = pd.DataFrame(rows)
    out = config.RESULTS_DIR / f"table1-{args.model}.csv"

    # HỢP NHẤT, không ghi đè. Lỗi cũ: chạy `--settings 10fold` xoá sạch kết quả
    # của ba setting kia vì cùng ghi vào một tên file. Mất 12 ô đã tốn hàng giờ
    # tính toán — đúng loại lỗi quản lý dữ liệu mà đồ án này đang phê bình.
    n_new = len(df)
    df = io.merge_rows(df, out, keys=["setting", "ts", "tr"])
    if len(df) > n_new:
        print(f"  (giữ lại {len(df) - n_new} ô đã có từ lần chạy trước)")
    order = {k: i for i, k in enumerate(config.TABLE1_SETTINGS)}
    df = df.sort_values(["setting", "ts", "tr"],
                        key=lambda c: c.map(order) if c.name == "setting" else c)
    io.write_csv(df, out)

    print("\n" + "=" * 70)
    print(f"BẢNG 1 — {args.model}  (F1 lớp malware)")
    piv = df.pivot_table(index="setting", columns=["ts", "tr"],
                         values=["ours", "paper"])
    print(piv.to_string())
    print(f"\nsố ô khớp trong ±0.05: {int(df['ok'].sum())}/{len(df)}")
    print(f"sai số tuyệt đối TB  : {df['diff'].abs().mean():.3f}"
          f"  |  lớn nhất: {df['diff'].abs().max():.3f}")
    print(f"đã ghi {out}")


if __name__ == "__main__":
    main()
