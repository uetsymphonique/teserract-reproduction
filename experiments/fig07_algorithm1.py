#!/usr/bin/env python
"""Hình 7 & Bảng 3 — Thuật toán 1 của P2: tinh chỉnh tỉ lệ malware φ.

Đây là **đóng góp quy phạm** của P2: không chỉ chỉ ra thiên lệch, mà kê một liều
thuốc. Thuật toán 1 (§4.3) dò φ — tỉ lệ mw trong tập huấn luyện — để tối đa hoá
một chỉ số mục tiêu P, với ràng buộc sai số E ≤ E_max. Điểm mấu chốt về phương
pháp: φ* chỉ được chọn từ **thông tin huấn luyện** (4 tháng validation cắt ra từ
12 tháng train), không hề nhìn vào tập test.

Script sinh ra:
  * `results/alg1-grid-{model}-tr{year}.csv`  — toàn bộ lưới φ, cả 3 mục tiêu
  * `results/table3-{model}.csv`              — Bảng 3, đối chiếu với bài báo
  * `results/fig7-{model}.png`                — Hình 7 (các panel a–c hoặc d–f)

Ba kịch bản của Hình 7 (chú thích panel a–f trong P2):
  a/d: Tr 2014 (12 tháng) -> Ts 2015–2018 (48 tháng)
  b/e: Tr 2015            -> Ts 2016–2017 (24 tháng)
  c/f: Tr 2016            -> Ts 2017–2018 (24 tháng)

Chạy theo giai đoạn để tiện xếp hàng trên máy dùng chung:

    python experiments/fig07_algorithm1.py --model drebin --part tune
    python experiments/fig07_algorithm1.py --model drebin --part table3 fig7
    python experiments/fig07_algorithm1.py --model drebin --part tune --seeds 0 1 2

`--seeds` chạy lại toàn bộ lưới với nhiều hạt giống. Đây không phải trang trí:
`downsample_to_rate` lấy mẫu ngẫu nhiên, nên mỗi AUT trên lưới mang nhiễu lấy
mẫu ~0,01–0,03 (đo được ở Bảng 1), trong khi bước lưới chỉ là µ=0,05. Nếu φ*
đổi theo hạt giống thì chính liều thuốc của bài báo không tái lập được.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import config, io, plotting, theme
from tesseract_repro.ml import experiment, sampling, tuning
from tesseract_repro.ml.datasets import android

# nhãn φ -> cách lấy giá trị; thứ tự này cũng là thứ tự dòng trong Bảng 3
PHI_LABELS = [("sigma", "σ̂"), ("phi_f1", "φ*_F1"),
              ("phi_pr", "φ*_Pr"), ("phi_rec", "φ*_Rec")]
LABEL_TARGET = {"phi_f1": "f1", "phi_pr": "precision", "phi_rec": "recall"}

SCENARIOS = {
    "a": {"train_year": 2014, "n_test": 48, "panels": ("a", "d")},
    "b": {"train_year": 2015, "n_test": 24, "panels": ("b", "e")},
    "c": {"train_year": 2016, "n_test": 24, "panels": ("c", "f")},
}


# ---------------------------------------------------------------- tiện ích
def _slice_year(ds, year: int):
    m = sampling.years_mask(ds.t, [year])
    return ds.X[m], ds.y[m], ds.t[m]


def _aut_over(metrics: dict, metric: str, n: int) -> float:
    """AUT của `metric` trên n kỳ test đầu tiên."""
    from tesseract import metrics as tm
    sub = {k: list(v)[:n] for k, v in metrics.items()}
    return float(tm.aut(sub, metric))


def _run_tag(model: str, year: int, label: str) -> str:
    return f"exp05-{model}-tr{year}-{label}"


def _run_or_load(ds, model: str, year: int, label: str, phi: float | None,
                 top_k: int | None, force: bool):
    """Chạy một lượt 'train 1 năm -> test các tháng còn lại', có nhớ kết quả."""
    tag = _run_tag(model, year, label)
    path = config.RESULTS_DIR / f"{tag}.json"
    if path.exists() and not force:
        print(f"    [cache] {tag}")
        return experiment.Results.load(path)

    cfg = experiment.RunConfig(
        name=tag, model=model, top_k_features=top_k,
        start_date=f"{year}-01-01", train_mw_rate=phi)
    return experiment.run(ds, cfg)


# ------------------------------------------------------------------- tune
def tune(ds, model: str, year: int, seeds: list[int], mu: float,
         phi_max: float, top_k: int | None) -> dict[str, float]:
    """Dò lưới φ trên dữ liệu huấn luyện của `year`. Trả về φ* (hạt giống đầu)."""
    X, y, t = _slice_year(ds, year)
    print(f"\n### Thuật toán 1 — {model}, Tr={year} "
          f"({len(y):,} mẫu, mw {100 * y.mean():.1f}%)")

    frames, stars = [], {}
    for seed in seeds:
        print(f"  -- seed {seed} --")
        pts = tuning.search_phi(X, y, t, model=model, mu=mu, phi_max=phi_max,
                                top_k=top_k, seed=seed)
        df = pd.DataFrame(p.row() for p in pts)
        df.insert(0, "seed", seed)
        frames.append(df)
        stars[seed] = {tgt: tuning.pick_phi(pts, tgt) for tgt in tuning.TARGETS}

    grid = pd.concat(frames, ignore_index=True)
    out = config.RESULTS_DIR / f"alg1-grid-{model}-tr{year}.csv"
    # GỘP theo (seed, phi): chạy `--seeds 0` sau khi đã chạy `--seeds 0 1 2`
    # từng xoá mất 40 dòng của hai hạt giống kia — chính là dữ liệu chứng minh
    # φ* bất ổn. Xem `tesseract_repro/io.py`.
    io.write_csv(grid, out, keys=["seed", "phi"])
    print(f"  -> {out}")

    # --- φ* theo từng mục tiêu, từng hạt giống ---------------------------
    print(f"\n  φ* tìm được (E_max: F1={tuning.EMAX['f1']:.0%}, "
          f"Pr={tuning.EMAX['precision']:.0%}, Rec={tuning.EMAX['recall']:.0%})")
    paper = reference.PAPER_PHI_STAR.get(model, {}).get(year)
    for tgt in tuning.TARGETS:
        vals = [stars[s][tgt][0] for s in seeds]
        auts = [stars[s][tgt][1] for s in seeds]
        line = (f"    φ*_{tgt:<9} = " +
                "  ".join(f"{v:.2f}" for v in vals) +
                f"   (AUT {np.mean(auts):.4f})")
        if len(set(vals)) > 1:
            line += f"   ⚠ KHÔNG ỔN ĐỊNH: {len(set(vals))} giá trị khác nhau"
        if tgt == "f1" and paper is not None:
            line += f"   | bài báo: {paper:.2f}"
        print(line)

    return {tgt: stars[seeds[0]][tgt][0] for tgt in tuning.TARGETS}


def _phi_map(model: str, year: int, tuned: dict[str, float] | None
             ) -> dict[str, float | None]:
    """Ánh xạ nhãn -> φ. Thiếu kết quả dò thì lấy φ* mà bài báo công bố."""
    if tuned is None:
        p = reference.PAPER_PHI_STAR[model][year]
        print(f"  (chưa dò lưới; dùng φ*_F1={p:.2f} của bài báo, "
              f"φ*_Pr=0.05, φ*_Rec=0.95)")
        tuned = {"f1": p, "precision": 0.05, "recall": 0.95}
    return {"sigma": None,
            "phi_f1": tuned["f1"],
            "phi_pr": tuned["precision"],
            "phi_rec": tuned["recall"]}


# ----------------------------------------------------------------- Bảng 3
def table3(ds, model: str, tuned: dict[str, float] | None, top_k: int | None,
           force: bool) -> pd.DataFrame:
    print(f"\n### Bảng 3 — {model} (Tr 2014 -> Ts 2015–2018)")
    phis = _phi_map(model, 2014, tuned)

    rows = []
    for label, pretty in PHI_LABELS:
        res = _run_or_load(ds, model, 2014, label, phis[label], top_k, force)
        m = res.metrics
        row = {"label": pretty, "phi": phis[label] if phis[label] is not None
               else round(res.train_malware_rate, 3),
               "n_train": res.n_train,
               "fp48": int(np.sum(m["fp"])), "fn48": int(np.sum(m["fn"])),
               "f1_48": _aut_over(m, "f1", 48),
               "pr_48": _aut_over(m, "precision", 48),
               "rec_48": _aut_over(m, "recall", 48),
               "fp24": int(np.sum(m["fp"][:24])),
               "fn24": int(np.sum(m["fn"][:24])),
               "f1_24": _aut_over(m, "f1", 24),
               "pr_24": _aut_over(m, "precision", 24),
               "rec_24": _aut_over(m, "recall", 24)}
        ref = reference.PAPER_TABLE3.get((model, label), {})
        for k in ("f1_48", "pr_48", "rec_48", "f1_24", "pr_24", "rec_24"):
            row[k] = round(row[k], 4)
            row[f"{k}_paper"] = ref.get(k)
        for k in ("fp48", "fn48", "fp24", "fn24"):
            row[f"{k}_paper"] = ref.get(k)
        rows.append(row)

    df = pd.DataFrame(rows)
    out = config.RESULTS_DIR / f"table3-{model}.csv"
    io.write_csv(df, out, keys=["label"])

    # --- in ra dạng đọc được --------------------------------------------
    print(f"\n  {'φ':<8} {'n_train':>8} {'FP48':>8} {'FN48':>8} "
          f"{'AUT F1':>14} {'AUT Pr':>14} {'AUT Rec':>14}")
    for r in rows:
        def cmp(k):
            p = r[f"{k}_paper"]
            return f"{r[k]:.2f}/{p:.2f}" if p is not None else f"{r[k]:.2f}/  –"
        print(f"  {r['label']:<8} {r['n_train']:>8,} "
              f"{r['fp48']:>8,} {r['fn48']:>8,} "
              f"{cmp('f1_48'):>14} {cmp('pr_48'):>14} {cmp('rec_48'):>14}")
    print("  (định dạng: của ta / bài báo)")

    # --- kiểm chứng điều P2 khẳng định -----------------------------------
    print("\n  Kiểm chứng tuyên bố của P2:")
    g = {r["label"]: r for r in rows}
    for tgt, lbl, key in (("F1", "φ*_F1", "f1_48"),
                          ("Precision", "φ*_Pr", "pr_48"),
                          ("Recall", "φ*_Rec", "rec_48")):
        base, tun = g["σ̂"][key], g[lbl][key]
        ok = "✔" if tun > base else "✘"
        print(f"    AUT({tgt},48m) với {lbl} ({tun:.3f}) vượt σ̂ ({base:.3f})"
              f"? {ok}  Δ={tun - base:+.3f}")
    print(f"    FP tăng khi φ tăng? "
          f"{'✔' if g['φ*_F1']['fp48'] > g['σ̂']['fp48'] else '✘'}  "
          f"FN giảm? {'✔' if g['φ*_F1']['fn48'] < g['σ̂']['fn48'] else '✘'}")
    print(f"  -> {out}")
    return df


# ----------------------------------------------------------------- Hình 7
def fig7(ds, model: str, scenarios: list[str], tuned_by_year: dict,
         top_k: int | None, force: bool) -> Path:
    import matplotlib.pyplot as plt
    plotting.base_style()

    print(f"\n### Hình 7 — {model}")
    fig, axes = plt.subplots(1, len(scenarios),
                             figsize=(4.6 * len(scenarios), 3.4),
                             sharey=True, squeeze=False)

    for ax, key in zip(axes[0], scenarios):
        sc = SCENARIOS[key]
        year, n = sc["train_year"], sc["n_test"]
        phis = _phi_map(model, year, tuned_by_year.get(year))
        panel = sc["panels"][0 if model == "drebin" else 1]
        print(f"  panel {panel}: Tr {year}, φ*_F1={phis['phi_f1']:.2f}, "
              f"Ts {n} tháng")

        for label, colour, name in (("sigma", "baseline", "trước (σ̂)"),
                                    ("phi_f1", "tuned", "sau (φ*)")):
            res = _run_or_load(ds, model, year, label, phis[label], top_k,
                               force)
            f1_mw = list(res.metrics["f1"])[:n]
            f1_gw = list(res.metrics.get("f1_n", []))[:n]
            x = np.arange(1, len(f1_mw) + 1)
            c = theme.TUNING_COLORS[colour]
            ax.plot(x, f1_mw, color=c, linewidth=2, label=f"{name} · mw")
            if f1_gw:
                ax.plot(x, f1_gw, color=c, linewidth=2, linestyle="--",
                        alpha=0.75, label=f"{name} · gw")
            aut = _aut_over(res.metrics, "f1", n)
            print(f"      {name:<10} AUT(F1,{n}m) = {aut:.4f}")

        ax.set_title(f"({panel}) Tr: {year}, φ = {phis['phi_f1']:.2f}, "
                     f"Ts: {year + 1}–{year + n // 12}", fontsize=9.5)
        ax.set_xlabel("Kỳ kiểm thử (tháng)")
        ax.set_ylim(0, 1.02)

    axes[0][0].set_ylabel("F1")
    # Legend đặt dưới hình: các đường gw nằm sát y=0.95 nên mọi vị trí "upper"
    # đều che mất chúng.
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, ncols=4, fontsize=8, loc="lower center",
               bbox_to_anchor=(0.5, -0.07))
    fig.suptitle(f"Hình 7 — {model}: trước và sau Thuật toán 1 "
                 f"(xám = σ̂, xanh = φ*)", x=0.01, ha="left", fontsize=10.5)
    out = plotting.save(fig, f"fig7-{model}")
    print(f"  -> {out}")
    return out


# -------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="drebin",
                    choices=["drebin", "deepdrebin"])
    ap.add_argument("--part", nargs="+", default=["all"],
                    choices=["all", "tune", "table3", "fig7"])
    ap.add_argument("--scenarios", nargs="+", default=["a"],
                    choices=list(SCENARIOS))
    ap.add_argument("--seeds", nargs="+", type=int, default=[config.SEED],
                    help="chạy lại lưới với nhiều hạt giống để đo độ ổn định")
    ap.add_argument("--mu", type=float, default=0.05, help="bước lưới")
    ap.add_argument("--phi-max", type=float, default=1.0)
    ap.add_argument("--top-k", type=int, default=config.TOP_K_FEATURES)
    ap.add_argument("--force", action="store_true",
                    help="chạy lại kể cả khi đã có kết quả trong results/")
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    parts = set(args.part)
    if "all" in parts:
        parts = {"tune", "table3", "fig7"}

    ds = android.load()
    print(ds.summary())

    # --- dò lưới ---------------------------------------------------------
    star_path = config.RESULTS_DIR / f"alg1-phistar-{args.model}.json"
    tuned_by_year: dict[int, dict[str, float]] = {}
    if star_path.exists():
        tuned_by_year = {int(k): v for k, v in
                         json.loads(star_path.read_text()).items()}

    if "tune" in parts:
        for key in args.scenarios:
            year = SCENARIOS[key]["train_year"]
            tuned_by_year[year] = tune(ds, args.model, year, args.seeds,
                                       args.mu, args.phi_max, args.top_k)
        star_path.write_text(json.dumps(
            {str(k): v for k, v in tuned_by_year.items()}, indent=2))
        print(f"\n  φ* đã ghi -> {star_path}")

    # --- Bảng 3 (chỉ kịch bản a) -----------------------------------------
    if "table3" in parts:
        table3(ds, args.model, tuned_by_year.get(2014), args.top_k,
               args.force)

    # --- Hình 7 -----------------------------------------------------------
    if "fig7" in parts:
        fig7(ds, args.model, args.scenarios, tuned_by_year, args.top_k,
             args.force)


if __name__ == "__main__":
    main()
