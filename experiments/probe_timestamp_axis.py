#!/usr/bin/env python
"""The two-timestamp-axis experiment: does C1 pick out a unique split?

P2's constraint C1 states that every training sample must precede every test
sample in time. That statement treats "a sample's time" as an objective
quantity. It is not.

`extended-features-meta.json` carries **two** time columns for the same app:

    dex_date      — when the DEX file was compiled (the column P2 uses)
    vt_scan_date  — when VirusTotal scanned it, i.e. when it was *observed*

Both live in the same file, neither is designated canonical by the paper, and
a train/test split that satisfies C1 on one column still satisfies C1 on the
other. If AUT differs substantially between the two axes, then C1 is **not
enough** to make two experiments comparable — which is what this script
measures.

Three arms, the same classifier and the same hyperparameters, differing only
in the `t` array:

    dex     — the dex_date axis (reproduces exp01; used as an internal check)
    vts     — the vt_scan_date axis
    dexctl  — the dex_date axis, but with the training set stratified-
              downsampled to exactly the size and malware ratio of the `vts`
              arm

The third arm separates two confounds: changing the time axis changes both the
*meaning of time* and *which samples fall into the first 12-month window*.
Without it, any difference could be blamed on training-set size.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import experiment
from tesseract_repro.ml.datasets import android, base
from tesseract_repro.report import reporting
from tesseract_repro.settings import defaults

log = logging.getLogger("exp10")

AUT_PERIODS = 48          # compare over the same 48 periods as P2's other figures
TS_CACHE = defaults().cache_dir / "android-259k-timestamps.npz"


# --------------------------------------------------------------------------
# extract the two time columns
# --------------------------------------------------------------------------
def _parse_vt(v) -> datetime:
    """`vt_scan_date` is an epoch int in the 2019 half and an ISO string in
    the newer half.

    This split schema is the Ch08 finding of the analysis document; here we
    have to reconcile it ourselves — exactly the Transform step the dataset
    skipped.
    """
    if isinstance(v, int):
        return datetime.fromtimestamp(v, tz=timezone.utc).replace(tzinfo=None)
    fmt = "%Y-%m-%dT%H:%M:%S" if "T" in v else "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(v, fmt)


def _parse_dex(s: str) -> datetime:
    fmt = "%Y-%m-%dT%H:%M:%S" if "T" in s else "%Y-%m-%d %H:%M:%S"
    return datetime.strptime(s, fmt)


def load_timestamps(force: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (t_dex, t_vts, is_half_a) in the cache's record order."""
    if TS_CACHE.exists() and not force:
        z = np.load(TS_CACHE, allow_pickle=True)
        return z["dex"], z["vts"], z["half_a"]

    path = defaults().data_dir / "android-259k" / "extended-features-meta.json"
    log.info("extracting dex_date + vt_scan_date from %s ...", path.name)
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
    log.info("wrote %s", TS_CACHE)
    return a_dex, a_vts, a_ha


# --------------------------------------------------------------------------
# part 1 — measure the shift between the two axes
# --------------------------------------------------------------------------
def _ym(d: datetime) -> int:
    return d.year * 12 + d.month


def probe(t_dex, t_vts, half_a, y) -> pd.DataFrame:
    n = len(t_dex)
    shift_m = np.array([_ym(b) - _ym(a) for a, b in zip(t_dex, t_vts)])
    shift_d = np.array([(b - a).days for a, b in zip(t_dex, t_vts)])

    print("\n### Shift between the two time columns of the same record")
    print(f"  n = {n:,}")
    print(f"  same month : {(shift_m == 0).sum():,} ({(shift_m == 0).mean():.2%})"
          f"   -> MONTH DIFFERS {1 - (shift_m == 0).mean():.2%}")
    same_y = np.array([a.year == b.year for a, b in zip(t_dex, t_vts)])
    print(f"  same year  : {same_y.sum():,} ({same_y.mean():.2%})"
          f"   -> year differs  {1 - same_y.mean():.2%}")
    print(f"  lag (days): median {np.median(shift_d):.0f}  "
          f"p25 {np.percentile(shift_d, 25):.0f}  "
          f"p75 {np.percentile(shift_d, 75):.0f}  "
          f"p95 {np.percentile(shift_d, 95):.0f}  "
          f"min {shift_d.min()}  max {shift_d.max()}")
    print(f"  scanned before compilation: {(shift_d < 0).sum():,} samples")

    # Split by half: the two halves use different schemas, which skews any
    # analysis that lumps them together.
    print("\n  per half (different schemas — see _parse_vt):")
    for lbl, m in (("half A (int, 2019 set)", half_a),
                   ("half B (str, newer apps)", ~half_a)):
        sd = shift_d[m]
        print(f"    {lbl}: n={m.sum():,}  median {np.median(sd):.0f}  "
              f"p75 {np.percentile(sd, 75):.0f}  max {sd.max()}  "
              f"negative {(sd < 0).sum():,}")

    rows = []
    for lbl, t in (("dex_date", t_dex), ("vt_scan_date", t_vts)):
        for yr in sorted({d.year for d in t}):
            m = np.array([d.year == yr for d in t])
            rows.append(dict(axis=lbl, year=yr, n=int(m.sum()),
                             mw=int(y[m].sum()),
                             mw_rate=round(float(y[m].mean()), 4)))
    df = pd.DataFrame(rows)
    print("\n### Distribution by year — the two axes give two different datasets")
    print(df.pivot(index="year", columns="axis", values="n")
            .fillna(0).astype(int).to_string())
    return df


# --------------------------------------------------------------------------
# part 2 — the three arms
# --------------------------------------------------------------------------
def _stratified_control(ds, t_dex, t_vts, seed: int):
    """Downsample the dex axis's first 12-month training window to exactly
    the size and mw ratio of the vts axis's training window. The test periods
    are left completely untouched."""
    # The two origins must be computed ONCE. Leaving `min(...)` inside the
    # list comprehension recomputes the min over the whole array for every
    # element — 259k^2 comparisons.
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
            raise ValueError(f"not enough label-{lab} samples: need {k}, have {len(pool)}")
        keep[rng.choice(pool, size=k, replace=False)] = True

    idx = np.flatnonzero(keep)
    # `base.subset` slices rows and KEEPS the feature names — slicing rows
    # does not touch columns. The earlier hand-written version set them to
    # None, which was both wrong and forced a re-read of 2.66 million strings
    # if anyone asked for them later.
    sub = base.with_timestamps(base.subset(ds, idx, suffix="dexctl"), t_dex[idx])
    log.info("dexctl arm: train %d -> %d samples (mw %d) to match the vts arm",
             int(in_tr_dex.sum()), tgt_n, tgt_mw)
    return sub


def run_arms(ds, t_dex, t_vts, model: str, seed: int, force: bool) -> dict:
    arms = {}
    specs = [
        ("dex", "dex_date (P2's choice)", lambda: base.with_timestamps(ds, t_dex)),
        ("vts", "vt_scan_date (time of observation)", lambda: base.with_timestamps(ds, t_vts)),
        ("dexctl", "dex_date, train downsampled to match vts", lambda: _stratified_control(ds, t_dex, t_vts, seed)),
    ]
    for key, desc, make in specs:
        name = f"exp10-{model}-{key}"
        out = io.result_path(f"{name}.json")
        if out.exists() and not force:
            log.info("reusing %s", out.name)
            arms[key] = (desc, json.loads(out.read_text()))
            continue
        cfg = experiment.RunConfig(
            name=name, model=model, top_k_features=defaults().top_k_features,
            seed=seed)
        experiment.run(make(), cfg)   # writes `out`; re-read just below
        arms[key] = (desc, json.loads(out.read_text()))
    return arms


def compare(arms: dict, model: str) -> pd.DataFrame:
    rows = []
    for key, (desc, d) in arms.items():
        m = d["metrics"]
        rows.append(dict(
            arm=key, description=desc,
            n_train=d["n_train"], mw_train=round(d["train_malware_rate"], 4),
            test_periods=d["n_test_periods"],
            aut_f1=round(reporting.aut_over(m, "f1", AUT_PERIODS), 4),
            aut_pr=round(reporting.aut_over(m, "precision", AUT_PERIODS), 4),
            aut_rec=round(reporting.aut_over(m, "recall", AUT_PERIODS), 4),
        ))
    df = pd.DataFrame(rows)
    print(f"\n### Comparing the three arms (AUT over the first {AUT_PERIODS} periods)")
    reporting.emit(df, f"exp10-{model}-compare", keys=["arm"])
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
                color=colours[key], label=f"{key} — AUT {reporting.aut_over(d['metrics'], 'f1', AUT_PERIODS):.4f}")
    ax.set_xlabel("test month"); ax.set_ylabel("F1 (malware)")
    ax.set_title("F1 over time, three train/test splits", loc="left")
    ax.set_ylim(0, 1); ax.legend(frameon=False, fontsize=9)

    ax = axes[1]
    shift = np.array([_ym(b) - _ym(a) for a, b in zip(t_dex, t_vts)])
    lo, hi = -2, 25
    clipped = np.clip(shift, lo, hi)
    ax.hist(clipped, bins=np.arange(lo - 0.5, hi + 1.5), color=theme.SERIES_COLORS["f1"])
    ax.axvline(0, color=theme.INK, lw=1.2)
    ax.set_xlabel(f"vt_scan_date - dex_date (months; clipped at {lo} and {hi})")
    ax.set_ylabel("number of apps")
    ax.set_title(f"{(shift != 0).mean():.1%} of apps change month", loc="left")

    for a in axes:
        a.grid(axis="y", color=theme.GRID, lw=0.8)
        a.set_axisbelow(True)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)

    fig.suptitle("C1 holds on both axes, yet they give different results",
                 y=1.02, fontsize=13)
    fig.tight_layout()
    out = plotting.save(fig, f"fig14-timestamp-axis-{model}", dpi=150)
    print(f"-> {out}")
    return out


def checks(arms: dict, model: str) -> None:
    print("\n  Internal checks:")
    ref = io.result_path(f"exp01-{model}-top10000.json")
    if ref.exists() and "dex" in arms:
        b = json.loads(ref.read_text())["metrics"]["f1"]
        a = arms["dex"][1]["metrics"]["f1"]
        k = min(len(a), len(b), AUT_PERIODS)
        same = all(abs(x - z) < 1e-12 for x, z in zip(a[:k], b[:k]))
        print(f"    dex arm matches exp01? {'✔' if same else '✘'} "
              f"({k} periods equal point by point)" if same else
              "    dex arm matches exp01? ✘")
    else:
        print("    dex arm matches exp01? — no exp01 to compare against")
    for key, (_, d) in arms.items():
        n = d["n_test_periods"]
        print(f"    {key}: {n} test periods, train {d['n_train']:,} samples "
              f"(mw {d['train_malware_rate']:.1%})")


# --------------------------------------------------------------------------
def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, seed=True, force=True,
                             replot=True)
    ap.add_argument("--part", nargs="+", default=["probe", "runs"],
                    choices=["probe", "runs"])
    ap.add_argument("--force-timestamps", action="store_true")
    args = ap.parse_args()

    tesseract_repro.setup_logging()

    ds = None if args.replot else android.load()
    t_dex, t_vts, half_a = load_timestamps(args.force_timestamps)

    if ds is not None:
        print(ds.summary())
        if len(t_dex) != len(ds):
            raise SystemExit(f"record count mismatch: meta {len(t_dex)} vs cache {len(ds)}")
        if not all(a == b for a, b in zip(t_dex[:1000], ds.t[:1000])):
            raise SystemExit("t_dex does not match ds.t — the record order has drifted")
        log.info("✔ t_dex matches ds.t over the first 1000 records (positional join is safe)")

    # The probe reads ds.y, so a redraw skips it and keeps the stored CSV.
    if "probe" in args.part and not args.replot:
        df = probe(t_dex, t_vts, half_a, ds.y)
        io.write_csv(df, io.result_path("exp10-timestamp-shift.csv"),
                     keys=["axis", "year"])

    if "runs" in args.part:
        arms = run_arms(ds, t_dex, t_vts, args.model, args.seed, args.force)
        compare(arms, args.model)
        plot(arms, args.model, t_dex, t_vts)
        checks(arms, args.model)


if __name__ == "__main__":
    main()
