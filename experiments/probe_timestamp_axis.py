#!/usr/bin/env python
"""Thực nghiệm hai-trục-thời-gian: C1 có xác định duy nhất một phép chia không?

Ràng buộc C1 của P2 phát biểu rằng mọi mẫu huấn luyện phải đứng trước mọi mẫu
kiểm thử về thời gian. Phát biểu đó coi "thời gian của một mẫu" là một đại
lượng khách quan. Nó không phải.

`extended-features-meta.json` mang **hai** cột thời gian cho cùng một ứng dụng:

    dex_date      — lúc tệp DEX được biên dịch (P2 dùng cột này)
    vt_scan_date  — lúc VirusTotal quét mẫu, tức lúc nó được *quan sát*

Cả hai đều nằm trong cùng một file, không cột nào được bài báo chỉ định là
chuẩn, và một phép chia train/test thoả C1 trên cột này vẫn thoả C1 trên cột
kia. Nếu AUT khác nhau đáng kể giữa hai trục, thì C1 **chưa đủ** để hai thí
nghiệm so sánh được với nhau — đó là điều script này đo.

Ba nhánh, cùng một bộ phân loại, cùng mọi siêu tham số, chỉ khác mảng `t`:

    dex     — trục dex_date (tái lập exp01; dùng làm phép kiểm nội tại)
    vts     — trục vt_scan_date
    dexctl  — trục dex_date, nhưng tập train được hạ mẫu phân tầng về đúng
              cỡ và đúng tỉ lệ malware của nhánh `vts`

Nhánh thứ ba tách hai yếu tố gây nhiễu: đổi trục thời gian vừa đổi *ngữ nghĩa
thời gian* vừa đổi *tập train nào rơi vào cửa sổ 12 tháng đầu*. Không có nó,
mọi chênh lệch đều có thể bị quy cho cỡ tập train.
"""
from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import tesseract_repro  # noqa: E402
from tesseract_repro.core import cli, config, io, plotting, theme  # noqa: E402
from tesseract_repro.ml import experiment  # noqa: E402
from tesseract_repro.report import reporting  # noqa: E402
from tesseract_repro.ml.datasets import android, base  # noqa: E402

log = logging.getLogger("exp10")

AUT_PERIODS = 48          # so sánh trên cùng 48 kỳ như mọi hình khác của P2
TS_CACHE = config.CACHE_DIR / "android-259k-timestamps.npz"


# --------------------------------------------------------------------------
# trích hai cột thời gian
# --------------------------------------------------------------------------
def _parse_vt(v) -> datetime:
    """`vt_scan_date` là int epoch ở nửa 2019 và chuỗi ISO ở nửa mới.

    Lược đồ vỡ đôi này chính là phát hiện Ch08 của tài liệu phân tích; ở đây
    ta phải tự hoà giải nó, đúng bước Transform mà bộ dữ liệu đã bỏ qua.
    """
    if isinstance(v, int):
        return datetime.fromtimestamp(v, tz=timezone.utc).replace(tzinfo=None)
    fmt = "%Y-%m-%dT%H:%M:%S" if "T" in v else "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(v, fmt)


def _parse_dex(s: str) -> datetime:
    fmt = "%Y-%m-%dT%H:%M:%S" if "T" in s else "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(s, fmt)


def load_timestamps(force: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Trả về (t_dex, t_vts, is_half_a) theo đúng thứ tự bản ghi của cache."""
    if TS_CACHE.exists() and not force:
        z = np.load(TS_CACHE, allow_pickle=True)
        return z["dex"], z["vts"], z["half_a"]

    path = config.DATA_DIR / "android-259k" / "extended-features-meta.json"
    log.info("trích dex_date + vt_scan_date từ %s …", path.name)
    dex, vts, half_a = [], [], []
    for o in android.iter_json_array(path):
        dex.append(_parse_dex(o["dex_date"]))
        v = o["vt_scan_date"]
        half_a.append(isinstance(v, int))
        vts.append(_parse_vt(v))

    a_dex = np.empty(len(dex), dtype=object); a_dex[:] = dex
    a_vts = np.empty(len(vts), dtype=object); a_vts[:] = vts
    a_ha = np.asarray(half_a, dtype=bool)
    TS_CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.savez(TS_CACHE, dex=a_dex, vts=a_vts, half_a=a_ha)
    log.info("đã ghi %s", TS_CACHE)
    return a_dex, a_vts, a_ha


# --------------------------------------------------------------------------
# phần 1 — đo độ xê dịch giữa hai trục
# --------------------------------------------------------------------------
def _ym(d: datetime) -> int:
    return d.year * 12 + d.month


def probe(t_dex, t_vts, half_a, y) -> pd.DataFrame:
    n = len(t_dex)
    shift_m = np.array([_ym(b) - _ym(a) for a, b in zip(t_dex, t_vts)])
    shift_d = np.array([(b - a).days for a, b in zip(t_dex, t_vts)])

    print("\n### Độ xê dịch giữa hai cột thời gian của cùng một bản ghi")
    print(f"  n = {n:,}")
    print(f"  cùng tháng : {(shift_m == 0).sum():,} ({(shift_m == 0).mean():.2%})"
          f"   -> LỆCH THÁNG {1 - (shift_m == 0).mean():.2%}")
    same_y = np.array([a.year == b.year for a, b in zip(t_dex, t_vts)])
    print(f"  cùng năm   : {same_y.sum():,} ({same_y.mean():.2%})"
          f"   -> lệch năm   {1 - same_y.mean():.2%}")
    print(f"  độ trễ (ngày): trung vị {np.median(shift_d):.0f}  "
          f"p25 {np.percentile(shift_d, 25):.0f}  "
          f"p75 {np.percentile(shift_d, 75):.0f}  "
          f"p95 {np.percentile(shift_d, 95):.0f}  "
          f"min {shift_d.min()}  max {shift_d.max()}")
    print(f"  quét trước khi biên dịch: {(shift_d < 0).sum():,} mẫu")

    # Tách theo nửa: hai nửa có lược đồ khác nhau nên dễ bị phân tích lệch.
    print("\n  theo từng nửa (lược đồ khác nhau — xem _parse_vt):")
    for lbl, m in (("nửa A (int, tập 2019)", half_a),
                   ("nửa B (str, app mới) ", ~half_a)):
        sd = shift_d[m]
        print(f"    {lbl}: n={m.sum():,}  trung vị {np.median(sd):.0f}  "
              f"p75 {np.percentile(sd, 75):.0f}  max {sd.max()}  "
              f"âm {(sd < 0).sum():,}")

    rows = []
    for lbl, t in (("dex_date", t_dex), ("vt_scan_date", t_vts)):
        for yr in sorted({d.year for d in t}):
            m = np.array([d.year == yr for d in t])
            rows.append(dict(truc=lbl, nam=yr, n=int(m.sum()),
                             mw=int(y[m].sum()),
                             ty_le_mw=round(float(y[m].mean()), 4)))
    df = pd.DataFrame(rows)
    print("\n### Phân bố theo năm — hai trục cho hai tập dữ liệu khác nhau")
    print(df.pivot(index="nam", columns="truc", values="n")
            .fillna(0).astype(int).to_string())
    return df


# --------------------------------------------------------------------------
# phần 2 — ba nhánh
# --------------------------------------------------------------------------
def _aut(metrics: dict, metric: str, k: int = AUT_PERIODS) -> float:
    """AUT trên k kỳ đầu, để hai nhánh có số kỳ khác nhau vẫn so được."""
    from tesseract import metrics as tm
    sub = {m: v[:k] for m, v in metrics.items() if isinstance(v, list)}
    return float(tm.aut(sub, metric))


def _stratified_control(ds, t_dex, t_vts, seed: int):
    """Hạ mẫu cửa sổ train 12 tháng đầu của trục dex về đúng cỡ + tỉ lệ mw
    của cửa sổ train trên trục vts. Các kỳ test giữ nguyên hoàn toàn."""
    # Hai mốc gốc phải tính MỘT lần. Để `min(...)` bên trong list comprehension
    # là tính lại min trên toàn mảng cho từng phần tử — 259k² phép so sánh.
    cut_dex = _ym(min(t_dex)) + 12
    cut_vts = _ym(min(t_vts)) + 12
    in_tr_dex = np.array([_ym(d) < cut_dex for d in t_dex])
    in_tr_vts = np.array([_ym(d) < cut_vts for d in t_vts])

    y = ds.y
    tgt_n = int(in_tr_vts.sum())
    tgt_mw = int(y[in_tr_vts].sum())
    tgt_gw = tgt_n - tgt_mw

    rng = np.random.default_rng(seed)
    keep = ~in_tr_dex
    for lab, k in ((1, tgt_mw), (0, tgt_gw)):
        pool = np.flatnonzero(in_tr_dex & (y == lab))
        if k > len(pool):
            raise ValueError(f"không đủ mẫu nhãn {lab}: cần {k}, có {len(pool)}")
        keep[rng.choice(pool, size=k, replace=False)] = True

    idx = np.flatnonzero(keep)
    # `base.subset` cắt theo hàng và GIỮ tên đặc trưng — cắt hàng không đụng
    # cột. Bản viết tay trước đây đặt chúng về None, vừa sai vừa buộc đọc lại
    # 2,66 triệu chuỗi nếu sau đó có ai hỏi tới.
    sub = base.with_timestamps(base.subset(ds, idx, suffix="dexctl"), t_dex[idx])
    log.info("nhánh dexctl: train %d -> %d mẫu (mw %d) để khớp nhánh vts",
             int(in_tr_dex.sum()), tgt_n, tgt_mw)
    return sub


def run_arms(ds, t_dex, t_vts, model: str, seed: int, force: bool) -> dict:
    arms = {}
    specs = [
        ("dex", "dex_date (lựa chọn của P2)", lambda: base.with_timestamps(ds, t_dex)),
        ("vts", "vt_scan_date (thời điểm quan sát)", lambda: base.with_timestamps(ds, t_vts)),
        ("dexctl", "dex_date, train hạ mẫu khớp vts", lambda: _stratified_control(ds, t_dex, t_vts, seed)),
    ]
    for key, desc, make in specs:
        name = f"exp10-{model}-{key}"
        out = config.RESULTS_DIR / f"{name}.json"
        if out.exists() and not force:
            log.info("dùng lại %s", out.name)
            arms[key] = (desc, json.loads(out.read_text()))
            continue
        cfg = experiment.RunConfig(
            name=name, model=model, top_k_features=config.TOP_K_FEATURES,
            seed=seed)
        experiment.run(make(), cfg)   # ghi ra `out`; đọc lại ngay dưới
        arms[key] = (desc, json.loads(out.read_text()))
    return arms


def compare(arms: dict, model: str) -> pd.DataFrame:
    rows = []
    for key, (desc, d) in arms.items():
        m = d["metrics"]
        rows.append(dict(
            nhanh=key, mo_ta=desc,
            n_train=d["n_train"], mw_train=round(d["train_malware_rate"], 4),
            ky_test=d["n_test_periods"],
            aut_f1=round(_aut(m, "f1"), 4),
            aut_pr=round(_aut(m, "precision"), 4),
            aut_rec=round(_aut(m, "recall"), 4),
        ))
    df = pd.DataFrame(rows)
    print(f"\n### So sánh ba nhánh (AUT trên {AUT_PERIODS} kỳ đầu)")
    reporting.emit(df, f"exp10-{model}-compare", keys=["nhanh"])
    return df


def plot(arms: dict, model: str, t_dex, t_vts) -> Path:
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.4),
                             gridspec_kw={"width_ratios": [1.55, 1]})
    colours = {"dex": theme.SERIES_COLORS["f1"],
               "vts": theme.SERIES_COLORS["recall"],
               "dexctl": "#6f6f6f"}
    styles = {"dex": "-", "vts": "-", "dexctl": "--"}

    ax = axes[0]
    for key, (desc, d) in arms.items():
        f1 = d["metrics"]["f1"][:AUT_PERIODS]
        ax.plot(range(1, len(f1) + 1), f1, styles[key], lw=2,
                color=colours[key], label=f"{key} — AUT {_aut(d['metrics'], 'f1'):.4f}")
    ax.set_xlabel("tháng kiểm thử"); ax.set_ylabel("F1 (malware)")
    ax.set_title("F1 theo thời gian, ba phép chia train/test", loc="left")
    ax.set_ylim(0, 1); ax.legend(frameon=False, fontsize=9)

    ax = axes[1]
    shift = np.array([_ym(b) - _ym(a) for a, b in zip(t_dex, t_vts)])
    lo, hi = -2, 25
    clipped = np.clip(shift, lo, hi)
    ax.hist(clipped, bins=np.arange(lo - 0.5, hi + 1.5), color=theme.SERIES_COLORS["f1"])
    ax.axvline(0, color=theme.INK, lw=1.2)
    ax.set_xlabel(f"vt_scan_date − dex_date (tháng; cắt tại {lo} và {hi})")
    ax.set_ylabel("số ứng dụng")
    ax.set_title(f"{(shift != 0).mean():.1%} số app đổi tháng", loc="left")

    for a in axes:
        a.grid(axis="y", color=theme.GRID, lw=0.8)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)

    fig.suptitle("Hình 14 — C1 thoả trên cả hai trục, nhưng cho hai kết quả khác nhau",
                 y=1.02, fontsize=13)
    fig.tight_layout()
    out = plotting.save(fig, f"fig14-timestamp-axis-{model}", dpi=150)
    print(f"-> {out}")
    return out


def checks(arms: dict, model: str) -> None:
    print("\n  Kiểm tra nội tại:")
    ref = config.RESULTS_DIR / f"exp01-{model}-top10000.json"
    if ref.exists() and "dex" in arms:
        b = json.loads(ref.read_text())["metrics"]["f1"]
        a = arms["dex"][1]["metrics"]["f1"]
        k = min(len(a), len(b), AUT_PERIODS)
        same = all(abs(x - z) < 1e-12 for x, z in zip(a[:k], b[:k]))
        print(f"    nhánh dex trùng exp01? {'✔' if same else '✘'} "
              f"({k} kỳ khớp từng điểm)" if same else
              f"    nhánh dex trùng exp01? ✘")
    else:
        print("    nhánh dex trùng exp01? — chưa có exp01 để so")
    for key, (_, d) in arms.items():
        n = d["n_test_periods"]
        print(f"    {key}: {n} kỳ test, train {d['n_train']:,} mẫu "
              f"(mw {d['train_malware_rate']:.1%})")


# --------------------------------------------------------------------------
def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, seed=True, force=True)
    ap.add_argument("--part", nargs="+", default=["probe", "runs"],
                    choices=["probe", "runs"])
    ap.add_argument("--force-timestamps", action="store_true")
    args = ap.parse_args()

    tesseract_repro.setup_logging()

    ds = android.load()
    print(ds.summary())
    t_dex, t_vts, half_a = load_timestamps(args.force_timestamps)

    if len(t_dex) != len(ds):
        raise SystemExit(f"lệch số bản ghi: meta {len(t_dex)} vs cache {len(ds)}")
    if not all(a == b for a, b in zip(t_dex[:1000], ds.t[:1000])):
        raise SystemExit("t_dex không khớp ds.t — thứ tự bản ghi đã lệch")
    log.info("✔ t_dex khớp ds.t trên 1000 bản ghi đầu (ghép theo vị trí an toàn)")

    if "probe" in args.part:
        df = probe(t_dex, t_vts, half_a, ds.y)
        io.write_csv(df, config.RESULTS_DIR / "exp10-timestamp-shift.csv",
                     keys=["truc", "nam"])

    if "runs" in args.part:
        arms = run_arms(ds, t_dex, t_vts, args.model, args.seed, args.force)
        compare(arms, args.model)
        plot(arms, args.model, t_dex, t_vts)
        checks(arms, args.model)


if __name__ == "__main__":
    main()
