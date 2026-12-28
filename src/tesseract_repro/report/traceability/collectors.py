"""One collector function per P2 artifact — this is the *knowledge of the paper*.

These 515 lines used to share a file with the traceability matrix engine. The two change
for entirely different reasons: the engine changes when we change how we
score, while the functions below change when we read one more figure, or
discover we had misread a table.

Each function returns `list[Row]` and does **not** decide the status itself —
`Row.finish()` does that. At the end of the file, `COLLECTORS` declares which
artifact is handled by which function; `engine.collect()` walks that
declaration table instead of calling each function by hand.
"""
from __future__ import annotations

import numpy as np

from tesseract_repro.paper import reference
from tesseract_repro.report.traceability.row import TOL_AUT, Row, _aut, _load_csv, _load_json, _missing

# ======================================================================
#  One artifact at a time. Each function returns list[Row].
# ======================================================================
def _fig1() -> list[Row]:
    cmd = "experiments/fig01_dataset_overview.py"
    d = _load_csv("fig1-distribution.csv")
    if d is None:
        return [_missing("Figure 1", "—", "dataset composition",
                         "fig1-distribution.csv", cmd)]
    src = "fig1-distribution.csv"
    return [
        Row("Figure 1", "—", "total samples", int(d.total.sum()),
            reference.EXPECTED_N_SAMPLES, src, cmd),
        Row("Figure 1", "—", "malware count", int(d.malware.sum()),
            reference.EXPECTED_N_MALWARE, src, cmd),
        Row("Figure 1", "—", "goodware count", int(d.goodware.sum()),
            reference.EXPECTED_N_GOODWARE, src, cmd),
        Row("Figure 1", "—", "mean monthly mw rate",
            round(float(d.mw_rate.mean()), 4), 0.10, src, cmd),
        Row("Figure 1", "—", "months covered", len(d), 60, src, cmd),
    ]


def _fig2() -> list[Row]:
    cmd = "experiments/fig06_decay_and_tau.py --top-k {10000|none}"
    rows = []
    full = _load_json("exp01-drebin-full.json")
    topk = _load_json("exp01-drebin-top10000.json")
    if full and topk:
        a_full, a_top = _aut(full["metrics"]), _aut(topk["metrics"])
        rows += [
            Row("Figure 2a", "drebin", "AUT(F1,48m) all features",
                round(a_full, 4), None, "exp01-drebin-full.json", cmd,
                note="the paper reports no separate AUT for this panel"),
            Row("Figure 2b", "drebin", "AUT(F1,48m) top-10k",
                round(a_top, 4), reference.PAPER_AUT_F1_48M["drebin"],
                "exp01-drebin-top10000.json", cmd),
            Row("Figure 2", "drebin", "delta from top-10k selection",
                round(a_top - a_full, 4), None, "— (derived)", cmd,
                note="FINDING 1: the caption does not say features were selected"),
        ]
    dd = _load_json("exp01-deepdrebin-top10000.json")
    ddf = _load_json("exp01-deepdrebin-full.json")
    if ddf:
        rows.append(Row("Figure 2c", "deepdrebin", "AUT(F1,48m) all features",
                        round(_aut(ddf["metrics"]), 4), None,
                        "exp01-deepdrebin-full.json", cmd,
                        note="first layer 531,459,400 parameters; CPU 16 threads, 2h18"))
    else:
        rows.append(Row("Figure 2c", "deepdrebin", "AUT(F1,48m) all features",
                        None, None, "—", cmd, status="missing",
                        note="first layer 531 million parameters; not run yet"))
    if dd:
        rows.append(Row("Figure 2d", "deepdrebin", "AUT(F1,48m) top-10k",
                        round(_aut(dd["metrics"]), 4),
                        reference.PAPER_AUT_F1_48M["deepdrebin"],
                        "exp01-deepdrebin-top10000.json", cmd))
    if dd and ddf:
        rows.append(Row("Figure 2", "deepdrebin", "delta from top-10k selection",
                        round(_aut(dd["metrics"]) - _aut(ddf["metrics"]), 4), None,
                        "— (derived)", cmd,
                        note="FINDING 1 (stronger for deepdrebin): 3x the drebin effect"))
    return rows


def _trend_rows(artifact, model, csv, cmd, checks) -> list[Row]:
    d = _load_csv(csv)
    if d is None:
        return [_missing(artifact, model, "trend", csv, cmd)]
    out = []
    for label, ok in checks(d):
        out.append(Row(artifact, model, label, "yes" if ok else "NO",
                       "yes", csv, cmd,
                       status="match" if ok else "mismatch"))
    return out


def _fig3(model) -> list[Row]:
    cmd = f"experiments/fig03_05_spatial_bias.py --model {model}"

    def checks(d):
        d = d.sort_values("mw_rate_test")
        yield "Precision(mw) rises with %mw test", d.precision.iloc[-1] > d.precision.iloc[0]
        yield "F1(mw) inflates with %mw test", d.f1.iloc[-1] > d.f1.iloc[0]
        yield "Precision(gw) falls with %mw test", d.precision_n.iloc[-1] < d.precision_n.iloc[0]
        # Recall does NOT depend on the number of negatives, so it must be
        # invariant — but only within the group of rates that keep the SAME
        # positive set. Forcing the test set to exactly 10% also drops some
        # malware (the natural rate is already ~10.0%), so the 10% point has a
        # different positive set and its recall differs by 0.0004. Comparing
        # all five points would be comparing the wrong thing.
        for n_pos, grp in d.groupby("p"):
            if len(grp) > 1:
                yield (f"Recall(mw) invariant while holding {int(n_pos):,} mw "
                       f"({len(grp)} points)", grp.recall.std() == 0.0)
    return _trend_rows("Figure 3", model, f"fig3-{model}.csv", cmd, checks)


def _fig4() -> list[Row]:
    cmd = "experiments/fig04_motivating.py"

    def checks(d):
        d = d.sort_values("mw_rate_train")
        yield "Recall(mw) rises with %mw train", d.recall_mw.iloc[-1] > d.recall_mw.iloc[0]
        yield "Precision(mw) falls with %mw train", d.precision_mw.iloc[-1] < d.precision_mw.iloc[0]
    return _trend_rows("Figure 4", "svm-2d", "fig4-motivating.csv", cmd, checks)


def _fig5(model) -> list[Row]:
    cmd = f"experiments/fig03_05_spatial_bias.py --model {model}"

    def checks(d):
        for ts, sub in d.groupby("mw_rate_test"):
            sub = sub.sort_values("mw_rate_train")
            yield (f"Recall(mw) rises with %mw train (test {ts:.0%})",
                   sub.recall.iloc[-1] > sub.recall.iloc[0])
            yield (f"Precision(mw) falls with %mw train (test {ts:.0%})",
                   sub.precision.iloc[-1] < sub.precision.iloc[0])
    return _trend_rows("Figure 5", model, f"fig5-{model}.csv", cmd, checks)


def _table2(model) -> list[Row]:
    cmd = f"experiments/fig06_decay_and_tau.py --model {model} --top-k 10000"
    src = f"exp01-{model}-top10000.json"
    d = _load_json(src)
    if d is None:
        return [_missing("Table 2", model, "AUT by tau", src, cmd)]
    from tesseract import metrics as tm
    hits = tot = 0
    for tau, ref in reference.PAPER_TABLE2.items():
        got = tm.aut_with_observation_window(d["metrics"], "f1", tau)
        for a, b in zip(got, ref[model]):
            tot += 1
            hits += abs(float(a) - b) <= 0.02
    rows = [Row("Table 2", model, "cells matching (+/-0.02)", f"{hits}/{tot}",
                f"{tot}/{tot}", src, cmd,
                status="match" if hits == tot else "mismatch")]
    rows.append(Row("Figure 6", model, "AUT(F1,48m)", round(_aut(d["metrics"]), 4),
                    reference.PAPER_AUT_F1_48M[model], src, cmd))
    return rows


def _table1(model) -> list[Row]:
    cmd = f"experiments/tab01_bias_settings.py --model {model}"
    src = f"table1-{model}.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Table 1", model, "malware-class F1", src, cmd)]
    rows = []
    for setting, sub in d.groupby("setting"):
        ok = int((sub["diff"].abs() <= TOL_AUT).sum())
        rows.append(Row("Table 1", model, f"cells matching — {setting}",
                        f"{ok}/{len(sub)}", f"{len(sub)}/{len(sub)}", src, cmd,
                        status="match" if ok == len(sub) else "mismatch"))
    ok = int((d["diff"].abs() <= TOL_AUT).sum())
    rows.append(Row("Table 1", model, "cells matching — TOTAL", f"{ok}/{len(d)}",
                    f"{len(d)}/{len(d)}", src, cmd,
                    status="match" if ok == len(d) else "mismatch",
                    note="cell Ts90/Tr90 temporally_inconsistent: FINDING 3, "
                         "most likely a typo in the paper"))
    return rows


def _table3_fig7(model) -> list[Row]:
    cmd = f"experiments/fig07_algorithm1.py --model {model} --part tune table3 fig7"
    src = f"table3-{model}.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Table 3", model, "AUT after tuning", src, cmd)]
    rows = []
    for _, r in d.iterrows():
        rows.append(Row("Table 3", model, f"AUT(F1,48m) @ {r['label']}",
                        r["f1_48"], r["f1_48_paper"], src, cmd))
    rows.append(Row("Table 3", model, "n_train @ φ*_F1", int(
        d[d.label == "φ*_F1"].n_train.iloc[0]), None, src, cmd,
        note="FINDING 7: P2's Table 3 has no n_train column"))
    # Figure 7: before/after for each scenario
    for year, panel in ((2014, "a/d"), (2015, "b/e"), (2016, "c/f")):
        b = _load_json(f"exp05-{model}-tr{year}-sigma.json")
        t = _load_json(f"exp05-{model}-tr{year}-phi_f1.json")
        if not (b and t):
            continue
        n = 48 if year == 2014 else 24
        sl = lambda m: {k: list(v)[:n] for k, v in m.items()}
        gain = _aut(sl(t["metrics"])) - _aut(sl(b["metrics"]))
        rows.append(Row(f"Figure 7{panel}", model,
                        f"delta AUT(F1,{n}m) after tuning", round(gain, 4),
                        None, f"exp05-{model}-tr{year}-*.json", cmd,
                        note="P2 claims all 6 panels improve"))
    return rows


def _fig10_11(model) -> list[Row]:
    cmd = f"experiments/fig10_11_delay.py --model {model}"
    rows = []
    inc = _load_json(f"exp07-{model}-incremental.json")
    if inc:
        rows.append(Row("Figure 10", model, "AUT(F1,48m) monthly retraining",
                        round(_aut(inc["metrics"]), 4),
                        reference.PAPER_AUT_INCREMENTAL[model],
                        f"exp07-{model}-incremental.json", cmd))
    else:
        rows.append(_missing("Figure 10", model, "AUT(F1,48m)",
                             f"exp07-{model}-incremental.json", cmd))
    d = _load_csv(f"fig11-{model}.csv")
    if d is None:
        rows.append(_missing("Figure 11", model, "AUT by labelling budget",
                             f"fig11-{model}.csv", cmd))
    else:
        # Figure 11's caption prints no numbers, but TABLE 4 does — they are
        # the same experiment under two presentations. The first inventory
        # missed Table 4, so these ten rows were once wrongly marked
        # `no_number`.
        _T4_KEY = {"0%": "No update", "1%": "AL: 1%", "5%": "AL: 5%",
                   "10%": "AL: 10%", "25%": "AL: 25%"}
        for _, r in d.iterrows():
            key = _T4_KEY.get(str(r["rate"]))
            paper = (reference.PAPER_TABLE4[key]["aut"].get((model, 48, "sigma"))
                     if key else None)
            rows.append(Row("Figure 11", model, f"AUT(F1,48m) @ {r['rate']}/month",
                            r["f1"], paper, f"fig11-{model}.csv", cmd,
                            note="paper value taken from Table 4 (the figure prints none)"))
    return rows


def _fig12() -> list[Row]:
    cmd = "experiments/fig12_rejection.py --model drebin"
    d = _load_csv("fig12-drebin-sweep.csv")
    if d is None:
        return [_missing("Figure 12", "drebin", "AUT under rejection",
                         "fig12-drebin-sweep.csv", cmd)]
    rows = []
    for _, r in d.iterrows():
        rows.append(Row("Figure 12", "drebin",
                        f"AUT(F1) on kept @ rejection {r['reject_rate']:.0%}",
                        r["aut_f1_keep"], None, "fig12-drebin-sweep.csv", cmd,
                        note="P2 publishes no threshold; we use a quantile"))
    rows.append(Row("Figure 12", "deepdrebin", "AUT(F1) on kept", None, None,
                    "—", cmd, status="missing",
                    note="needs a SoftMax NCM; P2 states no formula"))
    return rows


def _fig13() -> list[Row]:
    cmd = "experiments/fig13_cumulative.py"
    d = _load_csv("fig13-cumulative.csv")
    if d is None:
        return [_missing("Figure 13", "—", "AUT_cml", "fig13-cumulative.csv", cmd)]
    rows = []
    for _, r in d[d.metric == "f1"].iterrows():
        rows.append(Row("Figure 13", r["model"], "AUT_cml(F1,48m)", r["aut_cml"],
                        None, "fig13-cumulative.csv", cmd,
                        note=f"point estimate {r['aut_pnt']:.4f}; "
                             f"FINDING 8: this function is commented out upstream"))
    return rows


def _ember() -> list[Row]:
    """Figures 8a and 9a — the EMBER case study, run on the FULL public set.

    Kept as TWO artifacts, never merged into "Figure 8/9": merging would make
    `check_coverage` see one artifact instead of two and the reproduction
    rate would quietly improve by a notch.

    What these rows do and do not assert. The SAMPLE MEMBERSHIP of P2 §5.1 is
    not reproducible — see the "Dataset: EMBER" rows. What is reproducible is
    the protocol (3 training months, 21 test periods) and the two ratios §5.1
    states (phi = 0.25 on the training set, the set's own ratio as sigma-hat).
    The `paper-rate` arm imposes both on our larger set, so the distance left
    between it and the published 0.80 is attributable to membership alone.
    The `natural` arm has no counterpart in the paper and carries no `paper`
    value; it is there to show how much of the result is class balance.

    The hidost half of both figures stays missing: Hidost has no public
    download (checked 2026-12-17).
    """
    cmd = "experiments/fig08_09_ember.py (via fig08_09_ember.sh)"
    src = "fig08-ember-summary.csv"
    p2 = reference.PAPER_EMBER
    d = _load_csv(src)

    if d is None:
        why = ("not run yet — see results/tables/ember-selection.csv for why "
               "the paper's own subset cannot be rebuilt")
        return [Row("Figure 8", "ember", "AUT(F1,21m)", None, None, "—", cmd,
                    status="missing", note=why),
                Row("Figure 9", "ember", "AUT(F1,21m) after Algorithm 1",
                    None, None, "—", cmd, status="missing", note=why),
                Row("Figure 8", "hidost", "AUT(F1,10w)", None, None, "—",
                    "— (cannot be run)", status="missing",
                    note="HIDOST has no public download"),
                Row("Figure 9", "hidost", "AUT(F1,10w) after Algorithm 1",
                    None, None, "—", "— (cannot be run)", status="missing",
                    note="HIDOST has no public download")]

    arms = {r["arm"]: r for _, r in d.iterrows()}
    rows: list[Row] = []

    if "natural" in arms:
        a = arms["natural"]
        rows.append(Row(
            "Figure 8", "ember", "AUT(F1,21m) — natural ratio", 
            round(float(a["aut_f1"]), 4), None, src, cmd,
            note=f"no C3 enforcement; test months sit at 33-66% malware, "
                 f"train at {100 * float(a['train_mw_rate']):.1f}%. P2 "
                 f"publishes nothing for this arm"))

    if "sigma" in arms:
        a = arms["sigma"]
        rows.append(Row(
            "Figure 8", "ember", "AUT(F1,21m) — C3 on test, phi untouched",
            round(float(a["aut_f1"]), 4), None, src, cmd,
            note="Algorithm 1's true baseline: every test period at "
                 "sigma-hat, training left at its own ratio"))
        if "natural" in arms:
            rows.append(Row(
                "Figure 8", "ember", "cost of enforcing C3",
                round(float(arms["natural"]["aut_f1"]) - float(a["aut_f1"]), 4),
                None, "— (derived)", cmd,
                note="natural minus sigma — these two differ in the TEST "
                     "ratio alone, so the gap is C3 and nothing else"))

    if "paper-rate" in arms:
        a = arms["paper-rate"]
        rows += [
            Row("Figure 8", "ember", "AUT(F1,21m)",
                round(float(a["aut_f1"]), 4), p2["aut_f1_21m"], src, cmd,
                note="phi=0.25 and delta=sigma-hat=0.3672, both as stated in "
                     "§5.1; only the sample membership differs"),
            Row("Figure 8", "ember", "test periods",
                int(a["periods"]), p2["test_periods"], src, cmd,
                note="24 months of public data = 3 training + 21 test"),
        ]
        if "sigma" in arms:
            rows.append(Row(
                "Figure 8", "ember", "our sigma-hat on the training block",
                round(float(arms["sigma"]["train_mw_rate"]), 4),
                p2["phi"], src, cmd,
                note="P2 calls 0.25 'the original phi on the training data', "
                     "so 0.25 IS its sigma-hat; ours is twice that, which is "
                     "the subsetting gap showing up again"))

    if "tuned" in arms:
        a = arms["tuned"]
        rows += [
            Row("Figure 9", "ember", "AUT(F1,21m) after Algorithm 1",
                round(float(a["aut_f1"]), 4), p2["aut_f1_21m_tuned"],
                src, cmd),
            Row("Figure 9", "ember", "phi* for F1",
                round(float(a["phi"]), 4), p2["phi_star"],
                "fig09-ember-grid.csv", cmd,
                note="grid step mu=0.05, as on the Android side. Algorithm 1 "
                     "lands on the very ratio P2 started from"),
        ]
        if "sigma" in arms:
            gain = float(a["aut_f1"]) - float(arms["sigma"]["aut_f1"])
            rows.append(Row(
                "Figure 9", "ember", "gain from Algorithm 1",
                round(gain, 4),
                round(p2["aut_f1_21m_tuned"] - p2["aut_f1_21m"], 4),
                "— (derived)", cmd,
                # A gain of 0.03 cannot be judged with a tolerance of 0.05.
                tol=0.01,
                note="the claim of §5.1 is the GAIN, not the level. Measured "
                     "against `sigma`, never against `paper-rate`: the "
                     "latter already has a tuning step applied"))

    rows += [
        Row("Figure 8", "hidost", "AUT(F1,10w)", None, None, "—",
            "— (cannot be run)", status="missing",
            note="HIDOST has no public download (checked 2026-12-17)"),
        Row("Figure 9", "hidost", "AUT(F1,10w) after Algorithm 1", None, None,
            "—", "— (cannot be run)", status="missing",
            note="HIDOST has no public download (checked 2026-12-17)"),
    ]
    return rows


def _ember_tenfold() -> list[Row]:
    """Figure 8a's seventh series: the flat `F1 (10-fold CV)` reference line.

    P2 prints no value for it -- it is a line on a plot -- so both rows are
    `no_number`. They are here because the line is the thing the six curves
    are evidence *against*, and a traceability matrix that carried the curves but not the
    baseline would be recording the measurement while dropping its point.

    The sigma-hat ratio is the one collected: three of the four time-aware
    arms are tested at 36.72%, and so was P2's own subset, so this line and
    those curves describe the same distribution. The `natural` variant costs
    31.2 h against 22.6 h and pairs with only one arm.
    """
    cmd = ("experiments/fig08_tenfold_ember.py "
           "(via fig08_tenfold_ember.sh --ratio sigma)")
    src = "fig08-ember-tenfold-sigma-mean.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Figure 8", "ember", "F1 (10-fold CV)", src, cmd)]
    f1 = float(d.f1.iloc[0])
    rows = [Row("Figure 8", "ember", "F1 (10-fold CV), 10 folds at sigma-hat",
                round(f1, 4), None, src, cmd,
                note=f"std across folds {float(d.f1_std.iloc[0]):.4f}; "
                     "P2 draws this line but prints no value for it")]
    arms = _load_csv("fig08-ember-summary.csv")
    if arms is not None and "paper-rate" in set(arms.arm):
        aut = float(arms.set_index("arm").loc["paper-rate", "aut_f1"])
        rows.append(Row(
            "Figure 8", "ember",
            "cost of ignoring time: 10-fold CV minus AUT(F1,21m)",
            round(f1 - aut, 4), None, "— (derived)", cmd,
            note="the whole argument of TESSERACT, in one number: what a "
                 "paper with no C1 would report, minus what the same model "
                 "and data deliver when tested forward in time"))
    return rows


def _ember_selection() -> list[Row]:
    """What the public EMBER holds for 2017-2018, against P2 §5.1's counts.

    P2 states "255,499 benign and 148,231 malicious ... constrained to this
    two-year period" and gives no rule for getting there. These rows turn
    that into a measured distance instead of a complaint. A brute-force
    sweep over every union of EMBER's own train/test splits, with and
    without year filtering and cross-release de-duplication, puts the
    closest reachable pair 107,268 samples away from the stated one.
    """
    cmd = "experiments/ember_prepare.py"
    src = "ember-selection.csv"
    d = _load_csv(src)
    if d is None:
        return [_missing("Dataset: EMBER", "—", "selection counts", src, cmd)]
    nb, nm = int(d.benign.sum()), int(d.malware.sum())
    note = ("de-duplicated across the two releases: 25,652 sha256 are in "
            "both, all benign, labels and dates agreeing")
    return [
        Row("Dataset: EMBER", "—", "benign in 2017-2018", nb, 255_499,
            src, cmd, note=note),
        Row("Dataset: EMBER", "—", "malware in 2017-2018", nm, 148_231,
            src, cmd, note=note),
        Row("Dataset: EMBER", "—", "total", nb + nm, 403_730, src, cmd),
        Row("Dataset: EMBER", "—", "overall malware rate",
            round(nm / (nb + nm), 4), round(148_231 / 403_730, 4), src, cmd,
            note="P2's own ratio is below EVERY month of the public data "
                 "but one, so malware was downsampled by some unstated rule"),
        Row("Dataset: EMBER", "—", "months covered", len(d), 24, src, cmd,
            note="24 months = 3 training + 21 test, matching P2's AUT(F1,21m)"),
    ]


def _exp10() -> list[Row]:
    """Figure 14 — our own extension, with no counterpart in P2.

    Every row here is `no_number` in the literal sense: the paper does not
    measure this, so there is no number to compare against. That absence is
    the finding.
    """
    cmd = "experiments/probe_timestamp_axis.py --part probe runs"
    d = _load_csv("exp10-drebin-compare.csv")
    if d is None:
        return [_missing("Figure 14", "drebin", "AUT by timestamp axis",
                         "exp10-drebin-compare.csv", cmd)]
    desc = {"dex": "dex_date axis (P2's choice)",
            "vts": "vt_scan_date axis (time of observation)",
            "dexctl": "dex_date axis, train downsampled to match vts"}
    rows, by = [], {r["arm"]: r for _, r in d.iterrows()}
    for k, r in by.items():
        rows.append(Row("Figure 14", "drebin", f"AUT(F1,48m) — {k}",
                        float(r["aut_f1"]), None, "exp10-drebin-compare.csv",
                        cmd, note=f"{desc[k]}; train {int(r['n_train']):,} "
                                  f"samples, mw {float(r['mw_train']):.1%}"))
    if {"dex", "vts", "dexctl"} <= by.keys():
        tot = float(by["vts"]["aut_f1"]) - float(by["dex"]["aut_f1"])
        size = float(by["dexctl"]["aut_f1"]) - float(by["dex"]["aut_f1"])
        axis = float(by["vts"]["aut_f1"]) - float(by["dexctl"]["aut_f1"])
        rows.append(Row("Figure 14", "drebin", "total delta AUT (dex -> vts)",
                        round(tot, 4), None, "exp10-drebin-compare.csv", cmd,
                        note="both axes SATISFY C1"))
        rows.append(Row("Figure 14", "drebin", "delta AUT from train-set size",
                        round(size, 4), None, "exp10-drebin-compare.csv", cmd,
                        note=f"{size / tot:.1%} of the total gap"))
        rows.append(Row("Figure 14", "drebin", "delta AUT from the time axis ALONE",
                        round(axis, 4), None, "exp10-drebin-compare.csv", cmd,
                        note=f"{axis / tot:.1%} of the total gap; train size and "
                             f"mw rate controlled for. FINDING 10: C1 does not "
                             f"determine a unique split"))
    return rows


# ----------------------------------------------------------------------
#  Table 4 — performance-cost comparison of the decay-delay methods.
#
#  This table was missed in the first inventory (3 tables counted instead of
#  4). The consequence: 10 Figure 11 rows were marked `no_number` with the
#  note "the paper publishes no value" — WRONG, Table 4 publishes exactly
#  those values. This collector sets that right.
#
#  Three groups of rows, each checking something different:
#    AUT — performance, at two windows tau (48m and 24m) x two phi modes
#    Lc  — labelling cost; checkable exactly, because it is only a count
#    Qc  — quarantine cost
# ----------------------------------------------------------------------

# Method -> result file name ({m} is the model, {phi} is the mode).
_T4_FILES = {
    "No update":    "exp01-{m}-top10000",
    "AL: 1%":       "exp07-{m}-al1",
    "AL: 5%":       "exp07-{m}-al5",
    "AL: 10%":      "exp07-{m}-al10",
    "AL: 25%":      "exp07-{m}-al25",
    "Inc. retrain": "exp07-{m}-incremental",
}
# The phi* branch is run by exp11; its file names differ, hence a separate table.
_T4_FILES_PHISTAR = {
    "No update":    "exp11-{m}-phistar-noupdate",
    "AL: 1%":       "exp11-{m}-phistar-al1",
    "AL: 5%":       "exp11-{m}-phistar-al5",
    "AL: 10%":      "exp11-{m}-phistar-al10",
    "AL: 25%":      "exp11-{m}-phistar-al25",
    "Inc. retrain": "exp11-{m}-phistar-incremental",
}


def _aut_tau(metrics: dict, tau: int) -> float | None:
    """AUT(F1, tau months) — integrated over the FIRST tau periods.

    `tesseract.metrics.aut` cannot be used because it always takes the whole
    series. Truncating and then integrating is exactly §4.2's definition of
    AUT with an observation window tau.
    """
    f1 = metrics.get("f1")
    if not f1 or len(f1) < tau:
        return None
    a = np.asarray(f1[:tau], dtype=float)
    return float(np.trapezoid(a, dx=1) / (len(a) - 1))


def _table4() -> list[Row]:
    rows: list[Row] = []
    cmd_sig = "experiments/fig10_11_delay.py (φ=σ̂)"
    cmd_phi = "experiments/tab04_costs.py --model {m} (φ=φ*_F1)"

    for meth, spec in reference.PAPER_TABLE4.items():
        for phi, files, cmd in (("sigma", _T4_FILES, cmd_sig),
                                ("phistar", _T4_FILES_PHISTAR, cmd_phi)):
            if meth not in files:          # the two Rejection rows are handled apart
                continue
            for m in ("drebin", "deepdrebin"):
                fname = files[meth].format(m=m) + ".json"
                d = _load_json(fname)
                for tau in (48, 24):
                    paper = spec["aut"].get((m, tau, phi))
                    if paper is None:
                        continue
                    q = f"{meth} — AUT(F1,{tau}m) @ φ={'σ̂' if phi=='sigma' else 'φ*_F1'}"
                    if d is None:
                        rows.append(Row("Table 4", m, q, None, paper,
                                        "—", cmd.format(m=m), status="missing",
                                        note="not run yet"))
                        continue
                    v = _aut_tau(d["metrics"], tau)
                    rows.append(Row("Table 4", m, q, round(v, 4) if v is not None else None,
                                    paper, fname, cmd.format(m=m)))

        # --- Lc: labelling cost. Checked on the sigma-hat branch only (labels
        # --- do not change with phi).
        if meth in _T4_FILES and spec["lc"]["drebin"]:
            d = _load_json(_T4_FILES[meth].format(m="drebin") + ".json")
            if d:
                tt = d["metrics"]["train_tot"]
                lc = int(round(tt[-1] - tt[0]))
                paper_lc = spec["lc"]["drebin"]
                rows.append(Row("Table 4", "drebin", f"{meth} — Lc(48m) labels",
                                lc, paper_lc, _T4_FILES[meth].format(m="drebin") + ".json",
                                cmd_sig,
                                note="FINDING 11: the paper counts period 48's "
                                     "labels too, though no later period can use them"))
    return rows


def _table4_rejection() -> list[Row]:
    """Table 4's two Rejection rows, after exp11 --part rejection fixed the baseline.

    exp08 trained the deployed classifier on 8 months (the other 4 going to
    ICE calibration), so its no-rejection baseline was only 0.4054 while Table
    4's "No update" is 0.496 — a gap of 0.09, LARGER than the effect being
    measured. exp11 uses 4-fold cross-calibration: the deployed model sees all
    12 months and the baseline returns to 0.4962. Only then does the AUT
    column mean anything next to the paper's.

    Our Qc values do not land exactly on the paper's Qc (the p-value threshold
    is a step function), so AUT is LINEARLY INTERPOLATED over Qc. If the
    target Qc falls outside the swept grid we skip it rather than extrapolate.
    """
    rows: list[Row] = []
    cmd = "experiments/tab04_costs.py --part rejection --model drebin"
    for mode, key in (("sigma", "Rejection (sigma)"),
                      ("phistar", "Rejection (phistar)")):
        src = f"table4-rejection-drebin-{mode}.csv"
        d = _load_csv(src)
        if d is None:
            rows.append(_missing("Table 4", "drebin", f"{key} — AUT @ the paper's Qc",
                                 src, cmd))
            continue
        d = d.sort_values("Qc")
        tgt = reference.PAPER_TABLE4[key]["qc"]["drebin"]
        base = float(d.aut48_norej.iloc[0])
        paper_base = reference.PAPER_TABLE4["No update"]["aut"][("drebin", 48, mode)]
        rows.append(Row("Table 4", "drebin",
                        f"{key} — no-rejection baseline AUT(F1,48m)",
                        round(base, 4), paper_base, src, cmd,
                        note="the reference point that says whether the Rejection row is comparable at all"))
        if not (d.Qc.min() <= tgt <= d.Qc.max()):
            rows.append(Row("Table 4", "drebin", f"{key} — AUT @ Qc={tgt:,}",
                            None, None, src, cmd, status="missing",
                            note=f"target Qc outside the swept grid "
                                 f"({int(d.Qc.min()):,}..{int(d.Qc.max()):,})"))
            continue
        for tau in (48, 24):
            paper = reference.PAPER_TABLE4[key]["aut"].get(("drebin", tau, mode))
            if paper is None:
                continue
            v = float(np.interp(tgt, d.Qc, d[f"aut{tau}_keep"]))
            rows.append(Row("Table 4", "drebin",
                            f"{key} — AUT(F1,{tau}m) @ Qc={tgt:,}",
                            round(v, 4), paper, src, cmd,
                            note="linearly interpolated over Qc"))

    # The prose claim on p.21: phi* quarantines two thirds LESS while still
    # improving. That is a comparative claim, checkable from the two curves.
    ds_ = _load_csv("table4-rejection-drebin-sigma.csv")
    df_ = _load_csv("table4-rejection-drebin-phistar.csv")
    if ds_ is not None and df_ is not None:
        ds_, df_ = ds_.sort_values("Qc"), df_.sort_values("Qc")
        qs = reference.PAPER_TABLE4["Rejection (sigma)"]["qc"]["drebin"]
        qf = reference.PAPER_TABLE4["Rejection (phistar)"]["qc"]["drebin"]
        if ds_.Qc.min() <= qs <= ds_.Qc.max() and df_.Qc.min() <= qf <= df_.Qc.max():
            a_s = float(np.interp(qs, ds_.Qc, ds_.aut48_keep))
            a_f = float(np.interp(qf, df_.Qc, df_.aut48_keep))
            rows.append(Row("Table 4", "drebin",
                            "delta AUT moving sigma-hat -> phi* on the Rejection row (Qc -63%)",
                            round(a_f - a_s, 4), 0.021,
                            "table4-rejection-drebin-{sigma,phistar}.csv", cmd,
                            note="FINDING 13: the paper claims phi* quarantines "
                                 "two thirds less and is STILL better (+0.021); "
                                 "we measure it as WORSE"))

    for m, key in (("deepdrebin", "Rejection (sigma)"),
                   ("deepdrebin", "Rejection (phistar)")):
        rows.append(Row("Table 4", m, f"{key} — AUT/Qc", None,
                        reference.PAPER_TABLE4[key]["qc"][m], "—", cmd,
                        status="missing",
                        note="needs a SoftMax NCM; P2 states no formula"))
    return rows




# ======================================================================
#  Declaration table: artifact -> collector function
#
#  `collect()` used to call a hand-written chain of functions. The
#  consequence: an artifact with no collector quietly vanished from the
#  traceability matrix — exactly how Table 4 was missed round after round. Declaring it
#  here puts the two lists side by side so `engine.check_coverage` can compare
#  them.
#
#  Values are zero-argument callables; model-dependent collectors are wrapped.
# ======================================================================
def _both(fn):
    """Wrap a collector that takes `model` into a no-arg call over both models."""
    return lambda: [r for m in ("drebin", "deepdrebin") for r in fn(m)]



def _threads() -> list[Row]:
    """Probe: does the CPU thread count change the numbers?

    Not an artifact of P2 — the paper never measures this — so every row is
    `no_number`. The absence is the finding: a result's thread count is part
    of its configuration, and no paper in this area reports it.
    """
    cmd = "experiments/probe_thread_sensitivity.py --model {m} --top-k 10000"
    rows: list[Row] = []
    for model in ("drebin", "deepdrebin"):
        src = f"probe-threads-{model}.csv"
        d = _load_csv(src)
        if d is None:
            rows.append(_missing("Probe: threads", model,
                                 "AUT(F1,48m) by thread count", src,
                                 cmd.format(m=model)))
            continue
        for _, r in d.sort_values(["threads", "repeat"]).iterrows():
            rows.append(Row("Probe: threads", model,
                            f"AUT(F1,48m) — {int(r['threads'])} threads, "
                            f"run {int(r['repeat'])}",
                            float(r["aut_f1"]), None, src, cmd.format(m=model),
                            note=f"{r['duration_s']:.0f}s on {r['device']}"))
        first = d[d.repeat == 1]
        within = float((d.groupby("threads").aut_f1.max()
                        - d.groupby("threads").aut_f1.min()).max())
        across = float(first.aut_f1.max() - first.aut_f1.min())
        rows.append(Row("Probe: threads", model,
                        "worst |run2-run1| at a FIXED thread count",
                        round(within, 6), None, src, cmd.format(m=model),
                        note="run-to-run noise — the control"))
        rows.append(Row("Probe: threads", model,
                        "spread of AUT ACROSS thread counts",
                        round(across, 6), None, src, cmd.format(m=model),
                        note="only meaningful against the row above"))
    return rows


def _seeds() -> list[Row]:
    """Probe: how much does the seed alone move the number?

    Measured on the CPU with every thread pool pinned — the one configuration
    shown to be bit-exact — so the spread is the seed and nothing else. The
    earlier seed runs mixed it with GPU noise and could not be separated.
    """
    cmd = "experiments/probe_seed_sensitivity.py --model {m} --top-k 10000"
    rows: list[Row] = []
    for model in ("deepdrebin",):
        src = f"probe-seeds-{model}.csv"
        d = _load_csv(src)
        if d is None:
            rows.append(_missing("Probe: seeds", model,
                                 "AUT(F1,48m) by seed", src, cmd.format(m=model)))
            continue
        for _, r in d.sort_values(["seed", "repeat"]).iterrows():
            rows.append(Row("Probe: seeds", model,
                            f"AUT(F1,48m) — seed {int(r['seed'])}",
                            float(r["aut_f1"]), None, src, cmd.format(m=model),
                            note=f"{r['duration_s']:.0f}s on {r['device']}, "
                                 f"{int(r['threads'])} threads"))
        first = d[d.repeat == 1]
        rows.append(Row("Probe: seeds", model, "spread of AUT ACROSS seeds",
                        round(float(first.aut_f1.max() - first.aut_f1.min()), 6),
                        None, src, cmd.format(m=model),
                        note="seed variance alone, device and threads pinned"))
    return rows


def _gpudet() -> list[Row]:
    """Probe: does `enable_op_determinism()` make the GPU reproducible?

    The `off` arm is the control: unless it disagrees with itself, an `on` arm
    that agrees proves nothing.
    """
    cmd = "experiments/probe_gpu_determinism.py --model {m} --top-k 10000"
    rows: list[Row] = []
    for model in ("deepdrebin",):
        src = f"probe-gpudet-{model}.csv"
        d = _load_csv(src)
        if d is None:
            rows.append(_missing("Probe: GPU determinism", model,
                                 "AUT(F1,48m) with and without the switch",
                                 src, cmd.format(m=model)))
            continue
        for _, r in d.sort_values(["arm", "repeat"]).iterrows():
            rows.append(Row("Probe: GPU determinism", model,
                            f"AUT(F1,48m) — determinism {r['arm']}, "
                            f"run {int(r['repeat'])}",
                            float(r["aut_f1"]), None, src, cmd.format(m=model),
                            note=f"{r['duration_s']:.0f}s on {r['device']}, "
                                 f"TF reports op_determinism={r['op_determinism']}"))
        for arm, why in (("off", "the control — must be > 0 to see anything"),
                         ("on", "the measurement")):
            a = d[d.arm == arm].aut_f1
            if a.empty:
                continue
            rows.append(Row("Probe: GPU determinism", model,
                            f"|run2-run1| with determinism {arm}",
                            round(float(a.max() - a.min()), 6), None, src,
                            cmd.format(m=model), note=why))
        if not d[d.arm == "off"].empty and not d[d.arm == "on"].empty:
            off = float(d[d.arm == "off"].duration_s.mean())
            on = float(d[d.arm == "on"].duration_s.mean())
            rows.append(Row("Probe: GPU determinism", model,
                            "price of determinism (wall-clock ratio)",
                            round(on / off, 3) if off else None, None, src,
                            cmd.format(m=model),
                            note=f"{on:.0f}s with the switch vs {off:.0f}s without"))
    return rows


COLLECTORS: dict[str, callable] = {
    "Figure 1":   _fig1,
    "Figure 2":   _fig2,
    "Figure 3":   _both(_fig3),
    "Figure 4":   _fig4,
    "Figure 5":   _both(_fig5),
    "Figure 6":   _both(_table2),      # Table 2 and Figure 6 come from one run
    "Figure 7":   _both(_table3_fig7),
    "Figure 8/9": _ember,
    "Figure 10":  _both(_fig10_11),
    "Figure 12":  _fig12,
    "Figure 13":  _fig13,
    "Table 1":   _both(_table1),
    "Table 4":   _table4,
    "Table 4r":  _table4_rejection,
    "Figure 14":  _exp10,
    "Probe: threads": _threads,
    "Probe: seeds": _seeds,
    "Probe: GPU determinism": _gpudet,
    "Dataset: EMBER": _ember_selection,
    "Figure 8 10-fold": _ember_tenfold,
}
