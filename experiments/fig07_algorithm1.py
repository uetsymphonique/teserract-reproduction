#!/usr/bin/env python
"""Figure 7 & Table 3 — P2's Algorithm 1: tuning the malware ratio phi.

This is P2's **prescriptive contribution**: it does not only point at the
bias, it prescribes a remedy. Algorithm 1 (§4.3) searches for phi — the mw
ratio in the training set — that maximises a target metric P subject to an
error bound E <= E_max. The methodological crux: phi* is chosen from
**training information only** (4 validation months cut out of the 12 training
months), never looking at the test set.

The script produces:
  * `results/alg1-grid-{model}-tr{year}.csv`  — the whole phi grid, all 3 targets
  * `results/table3-{model}.csv`              — Table 3, compared with the paper
  * `results/fig7-{model}.png`                — Figure 7 (panels a-c or d-f)

Figure 7's three scenarios (panel captions a-f in P2):
  a/d: Tr 2014 (12 months) -> Ts 2015-2018 (48 months)
  b/e: Tr 2015             -> Ts 2016-2017 (24 months)
  c/f: Tr 2016             -> Ts 2017-2018 (24 months)

Run it in stages, so it queues politely on a shared machine:

    python experiments/fig07_algorithm1.py --model drebin --part tune
    python experiments/fig07_algorithm1.py --model drebin --part table3 fig7
    python experiments/fig07_algorithm1.py --model drebin --part tune --seeds 0 1 2

`--seeds` re-runs the whole grid under several seeds. That is not decoration:
`downsample_to_rate` samples at random, so every AUT on the grid carries
sampling noise of ~0.01-0.03 (measured in Table 1), while the grid step is
only mu=0.05. If phi* changes with the seed, the paper's own remedy does not
reproduce.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import cli, io, plotting, theme
from tesseract_repro.ml import experiment, sampling, tuning
from tesseract_repro.ml.datasets import android
from tesseract_repro.report import reporting
from tesseract_repro.settings import defaults

# phi label -> how its value is obtained; this is also Table 3's row order
PHI_LABELS = [("sigma", "σ̂"), ("phi_f1", "φ*_F1"),
              ("phi_pr", "φ*_Pr"), ("phi_rec", "φ*_Rec")]
LABEL_TARGET = {"phi_f1": "f1", "phi_pr": "precision", "phi_rec": "recall"}

SCENARIOS = {
    "a": {"train_year": 2014, "n_test": 48, "panels": ("a", "d")},
    "b": {"train_year": 2015, "n_test": 24, "panels": ("b", "e")},
    "c": {"train_year": 2016, "n_test": 24, "panels": ("c", "f")},
}


# -------------------------------------------------------------- utilities
def _run_tag(model: str, year: int, label: str) -> str:
    return f"exp05-{model}-tr{year}-{label}"


def _run_or_load(ds, model: str, year: int, label: str, phi: float | None,
                 top_k: int | None, force: bool):
    """One 'train on a year -> test the remaining months' pass, with caching."""
    cfg = experiment.RunConfig(
        name=_run_tag(model, year, label), model=model, top_k_features=top_k,
        start_date=f"{year}-01-01", train_mw_rate=phi)
    return experiment.run_cached(ds, cfg, force=force)


# ------------------------------------------------------------------- tune
def tune(ds, model: str, year: int, seeds: list[int], mu: float,
         phi_max: float, top_k: int | None) -> dict[str, float]:
    """Grid-search phi on `year`'s training data. Returns phi* (first seed)."""
    X, y, t = sampling.slice_years(ds, [year])
    print(f"\n### Algorithm 1 — {model}, Tr={year} "
          f"({len(y):,} samples, mw {100 * y.mean():.1f}%)")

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
    out = io.result_path(f"alg1-grid-{model}-tr{year}.csv")
    # MERGE on (seed, phi): running `--seeds 0` after `--seeds 0 1 2` once
    # wiped 40 rows belonging to the other two seeds — the very data that
    # demonstrates phi* is unstable. See `tesseract_repro/core/io.py`.
    io.write_csv(grid, out, keys=["seed", "phi"])
    print(f"  -> {out}")

    # --- phi* per target, per seed ---------------------------------------
    print(f"\n  phi* found (E_max: F1={tuning.EMAX['f1']:.0%}, "
          f"Pr={tuning.EMAX['precision']:.0%}, Rec={tuning.EMAX['recall']:.0%})")
    paper = reference.PAPER_PHI_STAR.get(model, {}).get(year)
    for tgt in tuning.TARGETS:
        vals = [stars[s][tgt][0] for s in seeds]
        auts = [stars[s][tgt][1] for s in seeds]
        line = (f"    φ*_{tgt:<9} = " +
                "  ".join(f"{v:.2f}" for v in vals) +
                f"   (AUT {np.mean(auts):.4f})")
        if len(set(vals)) > 1:
            line += f"   ⚠ UNSTABLE: {len(set(vals))} different values"
        if tgt == "f1" and paper is not None:
            line += f"   | paper: {paper:.2f}"
        print(line)

    return {tgt: stars[seeds[0]][tgt][0] for tgt in tuning.TARGETS}


def _phi_map(model: str, year: int, tuned: dict[str, float] | None
             ) -> dict[str, float | None]:
    """Map label -> phi. With no grid search available, use the paper's phi*."""
    if tuned is None:
        p = reference.PAPER_PHI_STAR[model][year]
        print(f"  (no grid search yet; using the paper's phi*_F1={p:.2f}, "
              f"phi*_Pr=0.05, phi*_Rec=0.95)")
        tuned = {"f1": p, "precision": 0.05, "recall": 0.95}
    return {"sigma": None,
            "phi_f1": tuned["f1"],
            "phi_pr": tuned["precision"],
            "phi_rec": tuned["recall"]}


# ----------------------------------------------------------------- Table 3
def table3(ds, model: str, tuned: dict[str, float] | None, top_k: int | None,
           force: bool) -> pd.DataFrame:
    print(f"\n### Table 3 — {model} (Tr 2014 -> Ts 2015–2018)")
    phis = _phi_map(model, 2014, tuned)

    rows = []
    for label, pretty in PHI_LABELS:
        res = _run_or_load(ds, model, 2014, label, phis[label], top_k, force)
        m = res.metrics
        row = {"label": pretty, "phi": phis[label] if phis[label] is not None
               else round(res.train_malware_rate, 3),
               "n_train": res.n_train,
               "fp48": int(np.sum(m["fp"])), "fn48": int(np.sum(m["fn"])),
               "f1_48": reporting.aut_over(m, "f1", 48),
               "pr_48": reporting.aut_over(m, "precision", 48),
               "rec_48": reporting.aut_over(m, "recall", 48),
               "fp24": int(np.sum(m["fp"][:24])),
               "fn24": int(np.sum(m["fn"][:24])),
               "f1_24": reporting.aut_over(m, "f1", 24),
               "pr_24": reporting.aut_over(m, "precision", 24),
               "rec_24": reporting.aut_over(m, "recall", 24)}
        ref = reference.PAPER_TABLE3.get((model, label), {})
        for k in ("f1_48", "pr_48", "rec_48", "f1_24", "pr_24", "rec_24"):
            row[k] = round(row[k], 4)
            row[f"{k}_paper"] = ref.get(k)
        for k in ("fp48", "fn48", "fp24", "fn24"):
            row[f"{k}_paper"] = ref.get(k)
        rows.append(row)

    df = pd.DataFrame(rows)
    out = io.result_path(f"table3-{model}.csv")
    io.write_csv(df, out, keys=["label"])

    # --- print it in a readable form -------------------------------------
    print(f"\n  {'φ':<8} {'n_train':>8} {'FP48':>8} {'FN48':>8} "
          f"{'AUT F1':>14} {'AUT Pr':>14} {'AUT Rec':>14}")
    for r in rows:
        def cmp(k):
            p = r[f"{k}_paper"]
            return f"{r[k]:.2f}/{p:.2f}" if p is not None else f"{r[k]:.2f}/  –"
        print(f"  {r['label']:<8} {r['n_train']:>8,} "
              f"{r['fp48']:>8,} {r['fn48']:>8,} "
              f"{cmp('f1_48'):>14} {cmp('pr_48'):>14} {cmp('rec_48'):>14}")
    print("  (format: ours / paper)")

    # --- check what P2 asserts --------------------------------------------
    print("\n  Checking P2's claims:")
    g = {r["label"]: r for r in rows}
    for tgt, lbl, key in (("F1", "φ*_F1", "f1_48"),
                          ("Precision", "φ*_Pr", "pr_48"),
                          ("Recall", "φ*_Rec", "rec_48")):
        base, tun = g["σ̂"][key], g[lbl][key]
        ok = "✔" if tun > base else "✘"
        print(f"    AUT({tgt},48m) at {lbl} ({tun:.3f}) beats σ̂ ({base:.3f})"
              f"? {ok}  Δ={tun - base:+.3f}")
    print(f"    FP rises as phi rises? "
          f"{'✔' if g['φ*_F1']['fp48'] > g['σ̂']['fp48'] else '✘'}  "
          f"FN falls? {'✔' if g['φ*_F1']['fn48'] < g['σ̂']['fn48'] else '✘'}")
    print(f"  -> {out}")
    return df


# ----------------------------------------------------------------- Figure 7
def fig7(ds, model: str, scenarios: list[str], tuned_by_year: dict,
         top_k: int | None, force: bool) -> Path:
    import matplotlib.pyplot as plt
    plotting.base_style()

    print(f"\n### Figure 7 — {model}")
    fig, axes = plt.subplots(1, len(scenarios),
                             figsize=(4.6 * len(scenarios), 3.4),
                             sharey=True, squeeze=False)

    for ax, key in zip(axes[0], scenarios):
        sc = SCENARIOS[key]
        year, n = sc["train_year"], sc["n_test"]
        phis = _phi_map(model, year, tuned_by_year.get(year))
        panel = sc["panels"][0 if model == "drebin" else 1]
        print(f"  panel {panel}: Tr {year}, φ*_F1={phis['phi_f1']:.2f}, "
              f"Ts {n} months")

        for label, colour, name in (("sigma", "baseline", "before (σ̂)"),
                                    ("phi_f1", "tuned", "after (φ*)")):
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
            aut = reporting.aut_over(res.metrics, "f1", n)
            print(f"      {name:<10} AUT(F1,{n}m) = {aut:.4f}")

        ax.set_title(f"({panel}) Tr: {year}, φ = {phis['phi_f1']:.2f}, "
                     f"Ts: {year + 1}-{year + n // 12}", fontsize=9.5)
        ax.set_xlabel("Test period (months)")
        ax.set_ylim(0, 1.02)

    axes[0][0].set_ylabel("F1")
    # The legend goes below the figure: the gw curves sit near y=0.95, so any
    # "upper" placement covers them.
    handles, labels = axes[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, ncols=4, fontsize=8, loc="lower center",
               bbox_to_anchor=(0.5, -0.07))
    fig.suptitle(f"{model}: before and after Algorithm 1 "
                 f"(grey = σ̂, blue = φ*)", fontsize=10.5)
    out = plotting.save(fig, f"fig7-{model}")
    print(f"  -> {out}")
    return out


# -------------------------------------------------------------------- main
def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, top_k=True, force=True,
                             replot=True)
    ap.add_argument("--part", nargs="+", default=["all"],
                    choices=["all", "tune", "table3", "fig7"])
    ap.add_argument("--scenarios", nargs="+", default=["a"],
                    choices=list(SCENARIOS))
    ap.add_argument("--seeds", nargs="+", type=int, default=[defaults().seed],
                    help="re-run the grid under several seeds to measure stability")
    ap.add_argument("--mu", type=float, default=0.05, help="grid step")
    ap.add_argument("--phi-max", type=float, default=1.0)
    args = ap.parse_args()
    tesseract_repro.setup_logging()

    parts = set(args.part)
    if "all" in parts:
        parts = {"tune", "table3", "fig7"}
    if args.replot:
        # The grid search is the expensive half and its answer is already
        # in alg1-phistar-*.json; Figure 7 itself only reads stored runs.
        parts = {"fig7"}

    ds = None if args.replot else android.load()
    if ds is not None:
        print(ds.summary())

    # --- grid search ------------------------------------------------------
    star_path = io.result_path(f"alg1-phistar-{args.model}.json")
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
        print(f"\n  phi* written -> {star_path}")

    # --- Table 3 (scenario a only) ----------------------------------------
    if "table3" in parts:
        table3(ds, args.model, tuned_by_year.get(2014), args.top_k,
               args.force)

    # --- Figure 7 -----------------------------------------------------------
    if "fig7" in parts:
        fig7(ds, args.model, args.scenarios, tuned_by_year, args.top_k,
             args.force)


if __name__ == "__main__":
    main()
