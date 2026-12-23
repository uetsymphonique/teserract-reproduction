#!/usr/bin/env python
"""Hình 10 & Hình 11 — chiến lược trì hoãn suy giảm theo thời gian (P2 §6.1).

Hình 10 — Huấn luyện lại tăng dần: mỗi tháng gắn TOÀN BỘ dữ liệu test của
tháng đó (kèm nhãn thật) vào tập huấn luyện rồi huấn luyện lại từ đầu. P2 gọi
đây là "cận trên lý tưởng" và công bố AUT(F1,48m) = 0,79 (Drebin) / 0,82
(DeepDrebin). Không thực tế vì phải gán nhãn tất cả.

Hình 11 — Học chủ động: mỗi tháng chỉ chọn n% mẫu *bất định nhất* để gán nhãn
và đưa vào train. Tỉ lệ: 0%, 1%, 5%, 10%, 25%. P2 nói chỉ 1%/tháng đã thấy cải
thiện rõ, và 25% là tốt nhất trong các mức thử.

Hai mốc kiểm tra nội tại, miễn phí, không cần so với bài báo:
  * đường 0% của Hình 11 phải TRÙNG KHÍT kết quả exp01 (không huấn luyện lại);
  * Hình 10 phải là cận trên của mọi đường trong Hình 11.
Nếu một trong hai sai thì lỗi nằm ở pipeline chứ không phải ở bài báo.

    python experiments/fig10_11_delay.py --model drebin --part fig10 fig11
"""
from __future__ import annotations


import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import cli, config, io, plotting
from tesseract_repro.ml import experiment
from tesseract_repro.ml.datasets import android

BASELINE = {"drebin": "exp01-drebin-top10000",
            "deepdrebin": "exp01-deepdrebin-top10000"}


def _run_or_load(ds, model: str, tag: str, strategy: str | None,
                 force: bool) -> experiment.Results:
    name = f"exp07-{model}-{tag}"
    path = config.RESULTS_DIR / f"{name}.json"
    if path.exists() and not force:
        print(f"    [cache] {name}")
        return experiment.Results.load(path)
    cfg = experiment.RunConfig(name=name, model=model,
                               top_k_features=config.TOP_K_FEATURES,
                               strategy=strategy)
    return experiment.run(ds, cfg)


def _baseline(model: str) -> experiment.Results:
    return experiment.Results.load(
        config.RESULTS_DIR / f"{BASELINE[model]}.json")


# ----------------------------------------------------------------- Hình 10
def fig10(ds, model: str, force: bool) -> dict:
    from tesseract import metrics as tm
    print(f"\n### Hình 10 — huấn luyện lại tăng dần ({model})")
    res = _run_or_load(ds, model, "incremental", "full_retrain", force)
    base = _baseline(model)

    aut = float(tm.aut(res.metrics, "f1"))
    paper = reference.PAPER_AUT_INCREMENTAL[model]
    print(f"  AUT(F1,48m) = {aut:.4f}   bài báo {paper:.2f}   "
          f"lệch {aut - paper:+.4f}")
    print(f"  so với không huấn luyện lại: {float(tm.aut(base.metrics, 'f1')):.4f}"
          f"  ->  +{aut - float(tm.aut(base.metrics, 'f1')):.4f}")
    print(f"  tập train cuối cùng: {res.metrics['train_tot'][-1]:,.0f} mẫu "
          f"(đầu kỳ {res.metrics['train_tot'][0]:,.0f})")
    return {"res": res, "aut": aut, "paper": paper}


# ----------------------------------------------------------------- Hình 11
def fig11(ds, model: str, force: bool) -> pd.DataFrame:
    from tesseract import metrics as tm
    print(f"\n### Hình 11 — học chủ động, lấy mẫu theo độ bất định ({model})")

    rows, curves = [], {}
    for rate in config.AL_RATES:
        if rate == "0%":
            res = _baseline(model)          # 0% chính là Hình 6, không chạy lại
            print(f"  {rate:>4}: dùng lại exp01 (không huấn luyện lại)")
        else:
            res = _run_or_load(ds, model, f"al{rate.rstrip('%')}",
                               f"al:{rate}", force)
        curves[rate] = res.metrics
        row = {"rate": rate,
               **{m: round(float(tm.aut(res.metrics, m)), 4)
                  for m in ("f1", "precision", "recall")},
               "n_train_cuoi": int(res.metrics["train_tot"][-1])}
        rows.append(row)
        print(f"  {rate:>4}: AUT F1={row['f1']:.4f}  Pr={row['precision']:.4f}"
              f"  Rec={row['recall']:.4f}   train cuối {row['n_train_cuoi']:,}")

    df = pd.DataFrame(rows)
    io.write_csv(df, config.RESULTS_DIR / f"fig11-{model}.csv", keys=["rate"])
    return df, curves


def _plot_fig11(model: str, curves: dict, fig10_res=None):
    """3 panel: F1, Precision, Recall; một đường cho mỗi tỉ lệ gán nhãn.

    Tỉ lệ là thang ĐỊNH LƯỢNG (0 -> 25%), nên dùng dải một màu sáng->đậm chứ
    không phải bảng màu phân loại: thứ tự các đường mang ý nghĩa.
    """
    ramp = ["#cfe0f7", "#93bdf0", "#5799e8", "#257de0", "#154a86"]
    fig, axes = plotting.panel(3, width=4.5, height=3.5)
    for ax, (col, label) in zip(axes, plotting.METRICS):
        for colour, (rate, m) in zip(ramp, curves.items()):
            y = m[col]
            ax.plot(np.arange(1, len(y) + 1), y, color=colour, linewidth=2,
                    label=rate)
        if fig10_res is not None:
            y = fig10_res.metrics[col]
            ax.plot(np.arange(1, len(y) + 1), y, color="#f47230",
                    linewidth=2, linestyle=":", label="100% (Hình 10)")
        ax.set_title(label, fontsize=9.5)
        ax.set_xlabel("Kỳ kiểm thử (tháng)")
        ax.set_ylim(0, 1.02)
    axes[0].set_ylabel("Điểm số (lớp malware)")
    # Tiêu đề legend để trong suptitle, không để trong legend: đặt trong legend
    # thì nó đội chiều cao lên và đè vào nhãn trục x của panel giữa.
    return plotting.finish(
        fig, f"fig11-{model}", legend_from=axes[0], legend_y=-0.13,
        title=f"Hình 11 — {model}: học chủ động theo độ bất định "
              f"(đường = % mẫu được gán nhãn lại mỗi tháng)")


def _plot_fig10(model: str, res, base):
    fig, (ax,) = plotting.panel(1, width=6.4, height=3.5, sharey=False)
    for m, colour, name in ((base.metrics, "#6f6f6f", "không huấn luyện lại"),
                            (res.metrics, "#257de0", "huấn luyện lại hằng tháng")):
        for col, label in plotting.METRICS:
            style = "-" if col == "f1" else ("--" if col == "recall" else ":")
            y = m[col]
            ax.plot(np.arange(1, len(y) + 1), y, color=colour, linewidth=2,
                    linestyle=style, alpha=1.0 if col == "f1" else 0.6,
                    label=f"{label} — {name}" if col == "f1" else None)
    ax.set_xlabel("Kỳ kiểm thử (tháng)")
    ax.set_ylabel("Điểm số (lớp malware)")
    ax.set_ylim(0, 1.02)
    ax.legend(fontsize=8, loc="lower left")
    fig.suptitle(f"Hình 10 — {model}: huấn luyện lại tăng dần "
                 f"(nét liền F1, đứt Recall, chấm Precision)",
                 x=0.01, ha="left", fontsize=10)
    return plotting.save(fig, f"fig10-{model}")


# -------------------------------------------------------------------- main
def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, force=True)
    ap.add_argument("--part", nargs="+", default=["fig10", "fig11"],
                    choices=["fig10", "fig11"])
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    ds = android.load()
    print(ds.summary())

    f10 = fig10(ds, args.model, args.force) if "fig10" in args.part else None
    if f10:
        print(f"  -> {_plot_fig10(args.model, f10['res'], _baseline(args.model))}")

    if "fig11" in args.part:
        df, curves = fig11(ds, args.model, args.force)
        print(f"  -> {_plot_fig11(args.model, curves, f10['res'] if f10 else None)}")

        # --- kiểm tra nội tại ------------------------------------------
        print("\n  Kiểm tra nội tại:")
        from tesseract import metrics as tm
        # So sánh trên chuỗi gốc, KHÔNG phải cột đã làm tròn 4 chữ số trong df
        # (lỗi cũ: 1e-9 so với giá trị đã round -> luôn báo sai).
        b = _baseline(args.model).metrics["f1"]
        z = curves["0%"]["f1"]
        same = len(b) == len(z) and all(x == y for x, y in zip(b, z))
        print(f"    0% trùng exp01? {'✔' if same else '✘'} "
              f"(AUT {float(tm.aut(z, 'f1')):.6f} vs {float(tm.aut(b, 'f1')):.6f}, "
              f"{len(z)} kỳ khớp từng điểm)")
        mono = df[df.rate != "0%"]["f1"].is_monotonic_increasing
        print(f"    F1 tăng đơn điệu theo tỉ lệ gán nhãn? "
              f"{'✔' if mono else '✘ (P2 nói 25% là tốt nhất)'}")
        if f10:
            top = df["f1"].max()
            print(f"    Hình 10 là cận trên của Hình 11? "
                  f"{'✔' if f10['aut'] >= top else '✘'} "
                  f"({f10['aut']:.4f} vs {top:.4f})")


if __name__ == "__main__":
    main()
