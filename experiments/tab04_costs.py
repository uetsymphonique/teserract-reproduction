#!/usr/bin/env python
"""Table 4 — performance/cost comparison of the delay methods (P2 p.21).

Table 4 was MISSED in the first artifact inventory. The consequence was worse
than a wrong count: across several reports I asserted "the paper publishes no
numbers for Figure 11". Wrong. Table 4 publishes exactly those numbers, plus
the Lc/Qc costs and an AUT column at tau = 24 months that no figure carries.

The table's sigma-hat half already exists from exp07/exp08 — nothing to
recompute, only to re-read under tau = 24. This script covers the two MISSING
parts:

  --part phistar   (A) the 12 cells of the "phi = phi*_F1" column. This is
                   Table 4's central claim: *"The training ratios with phi*_F1
                   exhibit better results for both classifiers without
                   incurring additional costs"*. Checkable because Lc does not
                   depend on phi.

  --part rejection (C) rebuilds the baseline for the two Rejection rows.
                   exp08 trains the deployed classifier on 8 months (the other
                   4 calibrate ICE), so its no-rejection baseline is only
                   0.4054 while the paper's "No update" is 0.496. That gap is
                   larger than the effect being measured, so the two AUT
                   columns are NOT comparable. Here cross-conformal
                   calibration (CCE) lets the deployed classifier see all 12
                   months.

    python experiments/tab04_costs.py --part phistar   --model drebin
    python experiments/tab04_costs.py --part rejection --model drebin
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import tesseract_repro
from tesseract_repro.paper import reference
from tesseract_repro.core import cli, io
from tesseract_repro.ml import conformal, experiment, features, models
from tesseract_repro.report import reporting
from tesseract_repro.ml.datasets import android
from tesseract_repro.settings import defaults

# phi*_F1 for the 2014 training scenario — the Table 3 column Table 4 quotes.
PHI_STAR_F1 = {m: reference.PAPER_PHI_STAR[m][2014] for m in ("drebin", "deepdrebin")}

TAUS = (48, 24)
METHODS = [("noupdate", None), ("al1", "al:1%"), ("al5", "al:5%"),
           ("al10", "al:10%"), ("al25", "al:25%"),
           ("incremental", "full_retrain")]
T4_NAME = {"noupdate": "No update", "al1": "AL: 1%", "al5": "AL: 5%",
           "al10": "AL: 10%", "al25": "AL: 25%", "incremental": "Inc. retrain"}

# Folds for cross-conformal calibration. 4 folds => each calibration model
# sees 9/12 months, far closer to the deployed model (12/12) than ICE's 8/12
# in exp08.
CCE_FOLDS = 4


def aut_tau(metrics: dict, tau: int, metric: str = "f1") -> float:
    """AUT(P, tau) — integrate over the FIRST tau periods (§4.2).

    `tesseract.metrics.aut` always takes the whole series, so it cannot be
    reused; truncating first and then integrating is what the observation
    window tau actually means.
    """
    a = np.asarray(metrics[metric][:tau], dtype=float)
    if len(a) < 2:
        raise ValueError(f"need >=2 periods, got {len(a)}")
    return float(np.trapezoid(a, dx=1) / (len(a) - 1))


# ================================================= (A) the phi = phi*_F1 column
def part_phistar(ds, model: str, force: bool) -> pd.DataFrame:
    phi = PHI_STAR_F1[model]
    print(f"\n### (A) Table 4, phi = phi*_F1 column — {model}, phi = {phi:.2f}")
    print(f"    (Table 3 gives phi*_F1 = {phi:.2f} for the 2014 training scenario)")

    rows = []
    for tag, strategy in METHODS:
        name = f"exp11-{model}-phistar-{tag}"
        path = io.result_path(f"{name}.json")
        if path.exists() and not force:
            res = experiment.Results.load(path)
            print(f"  [cache] {tag}")
        else:
            cfg = experiment.RunConfig(
                name=name, model=model,
                top_k_features=defaults().top_k_features,
                train_mw_rate=phi, strategy=strategy)
            res = experiment.run(ds, cfg)

        meth = T4_NAME[tag]
        row = {"method": meth, "phi": phi,
               "n_train_start": int(res.metrics["train_tot"][0]),
               "n_train_final": int(res.metrics["train_tot"][-1])}
        for tau in TAUS:
            ours = aut_tau(res.metrics, tau)
            paper = reference.PAPER_TABLE4[meth]["aut"].get((model, tau, "phistar"))
            row[f"aut{tau}"] = round(ours, 4)
            row[f"aut{tau}_paper"] = paper
            row[f"aut{tau}_delta"] = round(ours - paper, 4) if paper else None
        # Lc does not depend on phi — the paper says so, and we can check it.
        row["Lc"] = row["n_train_final"] - row["n_train_start"]
        rows.append(row)
        print(f"  {meth:13s} AUT48={row['aut48']:.4f} (paper {row['aut48_paper']})"
              f"  AUT24={row['aut24']:.4f} (paper {row['aut24_paper']})"
              f"  n_train {row['n_train_start']:,}→{row['n_train_final']:,}")

    df = pd.DataFrame(rows)
    reporting.emit(df, f"table4-phistar-{model}", keys=["method"], show=False)
    _report_phistar(df, model)
    return df


def _report_phistar(df: pd.DataFrame, model: str) -> None:
    ok = sum(abs(d) <= 0.02 for d in df.aut48_delta.dropna())
    ok += sum(abs(d) <= 0.02 for d in df.aut24_delta.dropna())
    n = df.aut48_delta.notna().sum() + df.aut24_delta.notna().sum()
    print(f"\n  {ok}/{n} cells match within +/-0.02")

    # The paper's claim: phi* is better than sigma-hat at NO extra cost. We
    # check both halves of that.
    print("\n  Checking the claim \"phi* is better at no extra cost\":")
    sig = {T4_NAME[t]: f"exp07-{model}-{t}" if t != "noupdate"
           else f"exp01-{model}-top10000" for t, _ in METHODS}
    n_better = n_tot = 0
    for _, r in df.iterrows():
        f = io.result_path(f"{sig[r.method]}.json")
        if not f.exists():
            continue
        m_sig = json.loads(f.read_text())["metrics"]
        for tau in TAUS:
            a_sig, a_phi = aut_tau(m_sig, tau), r[f"aut{tau}"]
            n_tot += 1
            n_better += a_phi > a_sig
            print(f"    {r.method:13s} τ={tau}m  σ̂={a_sig:.4f}  "
                  f"φ*={a_phi:.4f}  {a_phi - a_sig:+.4f}"
                  f"  {'✔ better' if a_phi > a_sig else '✘ WORSE'}")
    if n_tot:
        print(f"\n    -> phi* is better in {n_better}/{n_tot} cells. "
              f"The paper claims it is better in ALL of them.")


# ======================================== (C) the baseline for Rejection
def _cce_calibrate(X_tr, y_tr, t_tr, model: str):
    """Cross-conformal calibration: each time fold is scored by a model that
    never saw it.

    This differs from exp08's ICE in that the *deployed model* is still
    trained on all 12 months; only the calibration scores come from the
    sub-models. That makes the no-rejection baseline agree with Table 4's
    "No update" and the two AUT columns comparable with each other.
    """
    months = np.array([(d.year, d.month) for d in t_tr])
    uniq = sorted({tuple(m) for m in months})
    folds = np.array_split(np.arange(len(uniq)), CCE_FOLDS)
    idx_of = {m: i for i, m in enumerate(uniq)}
    pos = np.array([idx_of[tuple(m)] for m in months])

    cal_ncms, cal_y = [], []
    for k, fold in enumerate(folds, start=1):
        held = np.isin(pos, fold)
        if held.all() or not held.any():
            continue
        clf = models.build(model)
        clf.fit(X_tr[~held], y_tr[~held])
        yh = y_tr[held]
        cal_ncms.append(conformal.svm_ncm(clf.decision_function(X_tr[held]), yh))
        cal_y.append(yh)
        print(f"    fold {k}/{CCE_FOLDS}: train {(~held).sum():,} | "
              f"calibration {held.sum():,}")
    cal_ncms = np.concatenate(cal_ncms)
    cal_y = np.concatenate(cal_y)
    return cal_ncms, cal_y, conformal.cred_p_values(cal_ncms, cal_y,
                                                    cal_ncms, cal_y)


def part_rejection(ds, model: str, phi_mode: str, sweep, force: bool):
    from sklearn.metrics import f1_score
    from tesseract import temporal
    from tesseract_repro.ml import sampling

    phi = PHI_STAR_F1[model] if phi_mode == "phistar" else None
    label = "φ*_F1" if phi_mode == "phistar" else "σ̂"
    print(f"\n### (C) Table 4, Rejection rows — {model}, phi = {label}")

    X_tr, X_tests, y_tr, y_tests, t_tr, t_tests = \
        temporal.time_aware_train_test_split(
            ds.X, ds.y, ds.t, train_size=defaults().train_months,
            test_size=defaults().test_months, granularity=defaults().granularity)
    if phi is not None:
        X_tr, y_tr, t_tr = sampling.to_mw_rate(X_tr, y_tr, t_tr, phi,
                                               seed=defaults().seed)
        print(f"  downsampled to phi={phi:.2f}: {len(y_tr):,} samples "
              f"(mw {100*y_tr.mean():.1f}%)")

    idx = features.fit_selector(X_tr, y_tr, defaults().top_k_features)
    X_tr = X_tr[:, idx]
    X_tests = [x[:, idx] for x in X_tests]

    print(f"  {CCE_FOLDS}-fold cross-conformal calibration on {len(y_tr):,} samples:")
    cal_ncms, cal_y, cal_p = _cce_calibrate(X_tr, y_tr, t_tr, model)

    # The DEPLOYED model sees all 12 months -> the baseline matches "No update".
    clf = models.build(model)
    clf.fit(X_tr, y_tr)

    pre = [(clf.predict(Xt), clf.decision_function(Xt)) for Xt in X_tests]
    base_f1 = [f1_score(yt, yp, zero_division=0) for yt, (yp, _) in zip(y_tests, pre)]
    base48 = aut_tau({"f1": base_f1}, 48)
    paper_base = reference.PAPER_TABLE4["No update"]["aut"][(model, 48, phi_mode)]
    print(f"\n  no-rejection baseline AUT(F1,48m) = {base48:.4f}"
          f"   (Table 4 'No update' = {paper_base})   delta {base48-paper_base:+.4f}")
    if abs(base48 - paper_base) > 0.05:
        print("  ⚠ baseline still off by >0.05 — the Rejection AUT will NOT be comparable")

    rows = []
    for rate in sweep:
        thr = conformal.quantile_thresholds(cal_p, cal_y, rate)
        f1k, nrej, ntot = [], 0, 0
        for yt, (yp, dec) in zip(y_tests, pre):
            ncm = conformal.svm_ncm(dec, yp)
            p = conformal.cred_p_values(cal_ncms, cal_y, ncm, yp)
            keep = conformal.keep_mask(p, yp, thr)
            f1k.append(f1_score(yt[keep], yp[keep], zero_division=0))
            nrej += int((~keep).sum()); ntot += len(yt)
        r = {"reject_rate": rate, "actual_reject": round(nrej / ntot, 4),
             "Qc": nrej, "aut48_keep": round(aut_tau({"f1": f1k}, 48), 4),
             "aut24_keep": round(aut_tau({"f1": f1k}, 24), 4),
             "aut48_norej": round(base48, 4)}
        rows.append(r)
        print(f"  reject {rate:>5.0%}: actual {r['actual_reject']:.2%}  "
              f"Qc={nrej:,}  AUT48={r['aut48_keep']:.4f}  "
              f"AUT24={r['aut24_keep']:.4f}")

    df = pd.DataFrame(rows)
    reporting.emit(df, f"table4-rejection-{model}-{phi_mode}",
                   keys=["reject_rate"], show=False)

    key = "Rejection (sigma)" if phi_mode == "sigma" else "Rejection (phistar)"
    tgt = reference.PAPER_TABLE4[key]["qc"][model]
    best = df.iloc[(df.Qc - tgt).abs().argmin()]
    print(f"\n  Table 4 '{key}': Qc={tgt:,}  "
          f"AUT48={reference.PAPER_TABLE4[key]['aut'].get((model,48,phi_mode))}  "
          f"AUT24={reference.PAPER_TABLE4[key]['aut'].get((model,24,phi_mode))}")
    print(f"  our nearest operating point: Qc={int(best.Qc):,} "
          f"({best.Qc/tgt-1:+.1%})  AUT48={best.aut48_keep}  AUT24={best.aut24_keep}")
    return df


def main() -> None:
    ap = cli.standard_parser(__doc__, model=True, force=True)
    ap.add_argument("--part", nargs="+", default=["phistar"],
                    choices=["phistar", "rejection"])
    ap.add_argument("--phi-mode", nargs="+", default=["sigma", "phistar"],
                    choices=["sigma", "phistar"],
                    help="only used with --part rejection")
    ap.add_argument("--sweep", nargs="*", type=float,
                    default=[0.05, 0.10, 0.15, 0.20, 0.30])
    a = ap.parse_args()

    tesseract_repro.setup_logging()
    ds = android.load()
    print(ds.summary() if hasattr(ds, "summary") else ds)

    if "phistar" in a.part:
        part_phistar(ds, a.model, a.force)
    if "rejection" in a.part:
        for pm in a.phi_mode:
            part_rejection(ds, a.model, pm, a.sweep, a.force)


if __name__ == "__main__":
    main()
