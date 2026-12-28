"""Fast tests that never touch the large dataset.

Run with: pytest -q
"""
from __future__ import annotations

import json

import numpy as np
import pytest

from tesseract_repro.paper import reference
from tesseract_repro.core import config
from tesseract_repro.ml import experiment, features, models


# --- AUT ------------------------------------------------------------------
def test_aut_matches_hypercube_implementation():
    """tesseract's patched AUT must agree with hypercube's np.trapezoid version."""
    from datetime import date

    from hypercube.temporal_luck.aut import aut as h_aut
    from tesseract import metrics as tm

    series = [0.92, 0.81, 0.74, 0.70, 0.65, 0.61]
    byd = {date(2021, i + 1, 1): {"f1": v} for i, v in enumerate(series)}
    assert tm.aut(series) == pytest.approx(h_aut(byd, "f1"), abs=1e-12)


def test_aut_single_period_is_zero():
    from tesseract import metrics as tm
    assert tm.aut([0.9]) == 0


# --- feature selection ----------------------------------------------------
def test_top_k_indices_picks_largest_weights():
    class FakeClf:
        coef_ = np.array([[0.1, -5.0, 0.3, 4.0, -0.2]])

    idx = sorted(features.top_k_indices(FakeClf(), 2))
    assert idx == [1, 3]


def test_top_k_larger_than_space_returns_all():
    class FakeClf:
        coef_ = np.array([[1.0, 2.0]])

    assert sorted(features.top_k_indices(FakeClf(), 10)) == [0, 1]


# --- models ---------------------------------------------------------------
def test_drebin_uses_paper_hyperparameters():
    clf = models.drebin_svm()
    assert clf.C == 1.0 and clf.max_iter == 5000 and clf.dual == "auto"


def test_build_rejects_unknown_model():
    with pytest.raises(ValueError, match="unknown model"):
        models.build("nope")


# --- the runner, on mock data ---------------------------------------------
@pytest.fixture(scope="module")
def mock_dataset():
    from types import SimpleNamespace

    from tesseract import mock

    X, y, t = mock.generate_binary_test_data(6000, "2014", "2016",
                                             random_state=0)
    return SimpleNamespace(X=X, y=y, t=t)


def test_run_end_to_end_and_roundtrip(mock_dataset, tmp_path):
    cfg = experiment.RunConfig(name="unit-test", model="drebin",
                               train_months=12, test_months=1)
    res = experiment.run(mock_dataset, cfg, save=False)

    assert res.n_test_periods > 0
    assert 0.0 <= res.aut("f1") <= 1.0
    assert len(res.metrics["f1"]) == res.n_test_periods

    p = res.save(tmp_path / "r.json")
    again = experiment.Results.load(p)
    assert again.aut("f1") == pytest.approx(res.aut("f1"))
    assert again.run.model == "drebin"


def test_aut_windows_rejects_indivisible_tau(mock_dataset):
    cfg = experiment.RunConfig(name="unit-test-2", model="drebin",
                               train_months=12, test_months=1)
    res = experiment.run(mock_dataset, cfg, save=False)
    with pytest.raises(ValueError, match="not divisible"):
        res.aut_windows("f1", tau=res.n_test_periods + 1)


# --- configuration --------------------------------------------------------
def test_paper_table2_shapes_are_consistent():
    """Each tau row must hold exactly 48/tau values."""
    for tau, models_ in reference.PAPER_TABLE2.items():
        for name, vals in models_.items():
            assert len(vals) == 48 // tau, f"τ={tau} {name}"


def test_data_directories_exist():
    assert config.ANDROID_DIR.is_dir()
    assert (config.EMBER_DIR / "2017v2").is_dir()


# --- regression: memory blow-up when loading feature names ----------------
def test_read_feature_names_uses_object_dtype(tmp_path):
    """Letting numpy infer the dtype pads EVERY name to the longest one's width.

    In practice: 2,657,297 names x 12,036 chars x 4 bytes = 119 GB. We measured
    120 GB RSS.
    """
    import gzip
    import json

    from tesseract_repro.ml.datasets.android import _read_feature_names

    p = tmp_path / "features.json.gz"
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(["short", "x" * 5000], f)

    names = _read_feature_names(p)
    assert names.dtype == object, "a fixed-width dtype blows up memory"
    assert names.nbytes < 1000, f"allocation too large: {names.nbytes} bytes"
    assert list(names) == ["short", "x" * 5000]


def test_dataset_does_not_load_names_eagerly(tmp_path):
    """A Dataset loaded from cache must not have touched the feature names."""
    import numpy as np
    import scipy.sparse as sp

    from tesseract_repro.ml.datasets.android import Dataset

    ds = Dataset(X=sp.csr_matrix((2, 3), dtype=np.float32),
                 y=np.array([0, 1], dtype=np.int8),
                 t=np.empty(2, dtype=object),
                 _names_path=tmp_path / "does-not-exist.json.gz")
    assert ds._names is None
    with pytest.raises(FileNotFoundError):
        _ = ds.feature_names          # only now does it touch the disk


# --- streaming JSON parse -------------------------------------------------
def _write(tmp_path, text):
    p = tmp_path / "a.json"
    p.write_text(text, encoding="utf-8")
    return p


def test_iter_json_array_basic(tmp_path):
    from tesseract_repro.ml.datasets.android import iter_json_array
    p = _write(tmp_path, '[{"a":1},{"b":2,"c":3}]')
    assert list(iter_json_array(p)) == [{"a": 1}, {"b": 2, "c": 3}]


def test_iter_json_array_empty(tmp_path):
    from tesseract_repro.ml.datasets.android import iter_json_array
    assert list(iter_json_array(_write(tmp_path, "[]"))) == []


@pytest.mark.parametrize("chunk", [1, 2, 3, 7, 16, 64])
def test_iter_json_array_any_chunk_size(tmp_path, chunk):
    """The result must not depend on where the buffer is cut — even mid-string."""
    from tesseract_repro.ml.datasets.android import iter_json_array
    records = [{"urls::http://x/%d" % i: 1, "perm::P%d" % i: 1}
               for i in range(25)]
    p = _write(tmp_path, json.dumps(records, indent=1))
    assert list(iter_json_array(p, chunk_size=chunk)) == records


def test_iter_json_array_handles_pretty_printing_and_unicode(tmp_path):
    from tesseract_repro.ml.datasets.android import iter_json_array
    recs = [{"name::日本語 🙂": 1}, {"x": 2}]
    p = _write(tmp_path, json.dumps(recs, indent=4, ensure_ascii=False))
    assert list(iter_json_array(p, chunk_size=5)) == recs


def test_iter_json_array_rejects_truncated_file(tmp_path):
    from tesseract_repro.ml.datasets.android import iter_json_array
    p = _write(tmp_path, '[{"a":1},{"b":')
    with pytest.raises(ValueError):
        list(iter_json_array(p, chunk_size=4))


def test_iter_json_array_rejects_non_array(tmp_path):
    from tesseract_repro.ml.datasets.android import iter_json_array
    with pytest.raises(ValueError, match="no JSON array found"):
        list(iter_json_array(_write(tmp_path, '{"a":1}')))


def test_stream_vectorize_matches_dictvectorizer(tmp_path):
    """The key invariant: it must match DictVectorizer(sort=True) exactly."""
    import numpy as np
    from sklearn.feature_extraction import DictVectorizer

    from tesseract_repro.ml.datasets.android import _stream_vectorize

    records = [{"zebra": 1, "alpha": 1},
               {"alpha": 1, "mike": 1, "zebra": 1},
               {"beta": 1},
               {}]
    p = _write(tmp_path, json.dumps(records))

    X, names = _stream_vectorize(p)
    ref = DictVectorizer(dtype=np.float32)
    X_ref = ref.fit_transform(records).tocsr()

    assert list(names) == list(ref.get_feature_names_out())
    assert X.shape == X_ref.shape
    assert (X != X_ref).nnz == 0
    assert names.dtype == object


def test_write_cache_overwrites_existing(tmp_path):
    """Regression: Path.rename will not overwrite a non-empty directory
    (OSError 39).

    This is why --rebuild-cache used to fail whenever a cache already existed.
    """
    import numpy as np
    import scipy.sparse as sp

    from tesseract_repro.ml.datasets.android import Dataset, _read_cache, _write_cache

    def make(flag):
        return Dataset(
            X=sp.csr_matrix(np.array([[flag, 0.0]], dtype=np.float32)),
            y=np.array([flag], dtype=np.int8),
            t=np.asarray([__import__("datetime").datetime(2014, 1, 1)],
                         dtype=object),
            _names=np.asarray(["a", "b"], dtype=object))

    cache = tmp_path / "c"
    _write_cache(make(0), cache)
    _write_cache(make(1), cache)          # used to raise OSError here

    again = _read_cache(cache)
    assert again.y.tolist() == [1], "the old cache was not replaced"
    assert not (tmp_path / "c.tmp").exists()
    assert not (tmp_path / "c.old").exists()


def test_to_mw_rate_is_deterministic():
    """Regression: downsample_to_rate uses Python's random.sample, not
    numpy's. Failing to seed either RNG makes the results irreproducible."""
    import numpy as np
    import scipy.sparse as sp

    from tesseract_repro.ml import sampling

    rng = np.random.default_rng(0)
    y = (rng.random(4000) < 0.5).astype(np.int8)
    X = sp.csr_matrix(rng.random((4000, 3)).astype(np.float32))
    t = np.empty(4000, dtype=object)

    runs = [sampling.to_mw_rate(X, y, t, 0.1)[1] for _ in range(3)]
    assert all(np.array_equal(runs[0], r) for r in runs[1:])

    other = sampling.to_mw_rate(X, y, t, 0.1, seed=99)[1]
    assert len(other) == len(runs[0])        # same size...


# --- Algorithm 1 (tesseract_repro.ml.tuning) ------------------------------
def _toy_training_year(n_per_month=240, mw_rate=0.10, seed=0):
    """12 months of synthetic data with separable signal, enough to run
    Algorithm 1."""
    import scipy.sparse as sp
    from datetime import datetime
    rng = np.random.default_rng(seed)
    Xs, ys, ts = [], [], []
    for month in range(1, 13):
        n_mw = int(round(n_per_month * mw_rate))
        y = np.r_[np.ones(n_mw, int), np.zeros(n_per_month - n_mw, int)]
        # 20 features; malware sets the leading columns more often than goodware
        base = rng.random((n_per_month, 20)) < 0.08
        base[y == 1, :4] |= rng.random((n_mw, 4)) < 0.75
        Xs.append(sp.csr_matrix(base.astype(np.float32)))
        ys.append(y)
        ts.append([datetime(2014, month, 15)] * n_per_month)
    t = np.empty(sum(len(x) for x in ts), dtype=object)   # as android.load() does
    t[:] = [d for chunk in ts for d in chunk]
    return sp.vstack(Xs).tocsr(), np.concatenate(ys), t


def test_pick_phi_initialises_at_sigma_and_only_improves():
    """Algorithm 1 lines 5 and 11: start at sigma-hat, replace only if BETTER."""
    from tesseract_repro.ml import tuning

    def pt(phi, aut_f1, err_f1, baseline=False):
        return tuning.GridPoint(
            phi=phi, phi_actual=phi, n_train=100, n_mw=10, n_gw=90,
            aut={"f1": aut_f1, "precision": 0.0, "recall": 0.0},
            error={"f1": err_f1, "precision": 0.0, "recall": 0.0},
            is_baseline=baseline)

    # no point beats the baseline -> keep sigma-hat
    pts = [pt(0.10, 0.60, 0.05, baseline=True), pt(0.5, 0.55, 0.01)]
    assert tuning.pick_phi(pts, "f1")[0] == 0.10

    # better but violates E_max -> still keep sigma-hat
    pts = [pt(0.10, 0.60, 0.05, baseline=True), pt(0.5, 0.90, 0.99)]
    assert tuning.pick_phi(pts, "f1")[0] == 0.10

    # better and admissible -> replace
    pts = [pt(0.10, 0.60, 0.05, baseline=True), pt(0.5, 0.70, 0.02)]
    phi, aut, err = tuning.pick_phi(pts, "f1")
    assert (phi, aut, err) == (0.5, 0.70, 0.02)


def test_emax_matches_paper():
    """P2 §4.4: E_max = 5% for Recall, 10% for F1, 15% for Precision."""
    from tesseract_repro.ml import tuning
    assert tuning.EMAX == {"f1": 0.10, "precision": 0.15, "recall": 0.05}


def test_search_phi_grid_reaches_above_half():
    """Regression: the grid must reach near 1.0, not stop at 0.6 as the
    released code does.

    P2's Table 3 reports phi*_Rec = 0.95; with
    `spatial.search_optimal_train_ratio`'s default end_tr_rate=0.6 that value
    is outside the grid.
    """
    from tesseract_repro.ml import tuning
    X, y, t = _toy_training_year()
    pts = tuning.search_phi(X, y, t, model="drebin", top_k=None, mu=0.25,
                            proper_train_size=8, validation_size=1)
    phis = [p.phi for p in pts if not p.is_baseline]
    assert max(phis) >= 0.75
    assert sum(p.is_baseline for p in pts) == 1


def test_search_phi_is_deterministic_and_hits_target_rates():
    from tesseract_repro.ml import tuning
    X, y, t = _toy_training_year()
    kw = dict(model="drebin", top_k=None, mu=0.25, proper_train_size=8,
              validation_size=1)
    a = tuning.search_phi(X, y, t, **kw)
    b = tuning.search_phi(X, y, t, **kw)
    assert [p.row() for p in a] == [p.row() for p in b]
    for p in a:
        if not p.is_baseline:
            assert p.phi_actual == pytest.approx(p.phi, abs=0.02)
            # line 7 downsamples goodware only: the malware count must not change
            assert p.n_mw == a[0].n_mw


def test_run_config_train_mw_rate_defaults_to_none():
    """Adding a new field must not break RunConfigs already on disk."""
    cfg = experiment.RunConfig(name="x", model="drebin")
    assert cfg.train_mw_rate is None and cfg.seed == config.SEED


# --- cumulative estimates (Figure 13) -------------------------------------
def test_cumulative_first_period_equals_point_estimate():
    """First period: the cumulative window [W, W+delta) is the point window,
    so the two must agree."""
    from tesseract_repro.report import reporting
    m = {"tp_cumu": [8, 15], "fp_cumu": [2, 5],
         "tn_cumu": [85, 170], "fn_cumu": [5, 10]}
    assert reporting.cumulative(m, "precision")[0] == pytest.approx(8 / 10)
    assert reporting.cumulative(m, "recall")[0] == pytest.approx(8 / 13)


def test_cumulative_goodware_swaps_the_classes():
    from tesseract_repro.report import reporting
    m = {"tp_cumu": [8], "fp_cumu": [2], "tn_cumu": [85], "fn_cumu": [5]}
    # for the gw class: tp<->tn, fp<->fn  =>  precision_n = tn/(tn+fn) = 85/90
    assert reporting.cumulative(m, "precision_n")[0] == pytest.approx(85 / 90)
    assert reporting.cumulative(m, "recall_n")[0] == pytest.approx(85 / 87)


def test_cumulative_rejects_unknown_metric():
    from tesseract_repro.report import reporting
    with pytest.raises(ValueError):
        reporting.cumulative({"tp_cumu": [1], "fp_cumu": [1],
                              "tn_cumu": [1], "fn_cumu": [1]}, "accuracy")


# --- ICE / conformal rejection (Figure 12) --------------------------------
def test_svm_ncm_matches_vendored_implementation():
    """The vectorised version must give EXACTLY the original loop's values,
    element by element."""
    from tesseract import transcendent as tr

    from tesseract_repro.ml import conformal

    rng = np.random.default_rng(0)
    dec = rng.normal(size=200)
    y = rng.integers(0, 2, size=200)

    # fake decision_function: a lookup by the index packed into "x"
    mine = conformal.svm_ncm(dec, y)
    theirs = np.array([tr.get_single_svm_ncm(lambda i: dec[int(i)], i, yi)
                       for i, yi in enumerate(y)])
    assert np.array_equal(mine, theirs)


def test_cred_p_values_match_vendored_implementation():
    from tesseract import transcendent as tr

    from tesseract_repro.ml import conformal

    rng = np.random.default_rng(1)
    cal_ncms = rng.normal(size=300)
    cal_y = rng.integers(0, 2, size=300)
    if len(set(cal_y.tolist())) != 2:                 # safety net
        cal_y[0], cal_y[1] = 0, 1
    test_ncms = rng.normal(size=50)
    test_y = rng.integers(0, 2, size=50)

    mine = conformal.cred_p_values(cal_ncms, cal_y, test_ncms, test_y)
    theirs = np.array([
        tr.compute_single_cred_p_value(cal_ncms, cal_y, n, yy)
        for n, yy in zip(test_ncms, test_y)])
    assert np.allclose(mine, theirs, atol=0, rtol=0)   # must match exactly


def test_cred_p_value_uses_greater_or_equal_not_strictly_greater():
    """The original uses `>=`: a test point whose NCM ties a calibration
    point still counts."""
    from tesseract_repro.ml import conformal
    cal_ncms = np.array([1.0, 2.0, 3.0, 9.0])
    cal_y = np.array([1, 1, 1, 0])
    p = conformal.cred_p_values(cal_ncms, cal_y, np.array([2.0]), np.array([1]))
    assert p[0] == pytest.approx(2 / 3)       # {2.0, 3.0} >= 2.0, out of 3 mw


def test_quantile_threshold_rejects_the_requested_share():
    from tesseract_repro.ml import conformal
    rng = np.random.default_rng(2)
    cal_p = rng.random(2000)
    cal_y = rng.integers(0, 2, size=2000)
    thr = conformal.quantile_thresholds(cal_p, cal_y, 0.20)
    kept = conformal.keep_mask(cal_p, cal_y, thr)
    assert kept.mean() == pytest.approx(0.80, abs=0.02)

    # reject_rate = 0 must reject nobody
    thr0 = conformal.quantile_thresholds(cal_p, cal_y, 0.0)
    assert conformal.keep_mask(cal_p, cal_y, thr0).all()


def test_keep_mask_picks_threshold_by_predicted_class():
    from tesseract_repro.ml import conformal
    thr = {"mw": 0.5, "gw": 0.1}
    p = np.array([0.4, 0.4])
    labels = np.array([1, 0])                  # same p, different predicted class
    assert conformal.keep_mask(p, labels, thr).tolist() == [False, True]


# --- exp10: the two time axes ---------------------------------------------
def _exp10():
    """Load the exp10 script as a module (it lives in experiments/, not a package)."""
    import importlib.util
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "experiments" / "probe_timestamp_axis.py"
    spec = importlib.util.spec_from_file_location("exp10", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_parse_vt_handles_both_schema_halves():
    """`vt_scan_date` is an epoch int in the 2019 half and an ISO string in
    the newer half. An analysis that handles only one form silently drops half
    the dataset — exactly what happened to the labelling-delay numbers quoted
    in §5.5."""
    from datetime import datetime
    ex = _exp10()
    assert ex._parse_vt(1466004404) == datetime(2016, 6, 15, 15, 26, 44)
    assert ex._parse_vt("2018-08-27 09:08:35") == datetime(2018, 8, 27, 9, 8, 35)
    assert ex._parse_vt("2018-08-27T09:08:35") == datetime(2018, 8, 27, 9, 8, 35)


def test_stratified_control_matches_target_size_and_rate():
    """The control arm must match BOTH the size and the malware ratio of the
    vts axis's training window, and must not touch a single test sample."""
    import numpy as np
    import scipy.sparse as sp
    from datetime import datetime
    from tesseract_repro.ml.datasets.android import Dataset
    ex = _exp10()

    rng = np.random.default_rng(0)
    n = 4000
    # dex: 24 months from 2014-01; vts: the same samples, 0-11 months later
    months = rng.integers(0, 24, n)
    t_dex = np.empty(n, dtype=object)
    t_vts = np.empty(n, dtype=object)
    for i, m in enumerate(months):
        t_dex[i] = datetime(2014 + m // 12, m % 12 + 1, 15)
        k = m + int(rng.integers(0, 12))
        t_vts[i] = datetime(2014 + k // 12, k % 12 + 1, 15)
    y = (rng.random(n) < 0.2).astype(np.int8)
    ds = Dataset(X=sp.csr_matrix(rng.random((n, 5)) < 0.3, dtype=np.float32),
                 y=y, t=t_dex, name="mock")

    sub = ex._stratified_control(ds, t_dex, t_vts, seed=0)

    ym = lambda d: d.year * 12 + d.month
    cut_dex = ym(min(t_dex)) + 12
    cut_vts = ym(min(t_vts)) + 12
    tgt = np.array([ym(d) < cut_vts for d in t_vts])

    in_tr = np.array([ym(d) < cut_dex for d in sub.t])
    assert in_tr.sum() == tgt.sum()
    assert sub.y[in_tr].sum() == y[tgt].sum()
    # every sample outside the dex axis's training window must be untouched
    n_test_orig = int((~np.array([ym(d) < cut_dex for d in t_dex])).sum())
    assert int((~in_tr).sum()) == n_test_orig


def test_stratified_control_is_deterministic():
    """The same seed must give the same subset, or the control arm is meaningless."""
    import numpy as np
    import scipy.sparse as sp
    from datetime import datetime
    from tesseract_repro.ml.datasets.android import Dataset
    ex = _exp10()

    n = 1500
    rng = np.random.default_rng(1)
    months = rng.integers(0, 24, n)
    t_dex = np.empty(n, dtype=object); t_vts = np.empty(n, dtype=object)
    for i, m in enumerate(months):
        t_dex[i] = datetime(2014 + m // 12, m % 12 + 1, 10)
        k = m + 6
        t_vts[i] = datetime(2014 + k // 12, k % 12 + 1, 10)
    y = (rng.random(n) < 0.25).astype(np.int8)
    ds = Dataset(X=sp.csr_matrix(np.ones((n, 3)), dtype=np.float32), y=y,
                 t=t_dex, name="mock")

    a = ex._stratified_control(ds, t_dex, t_vts, seed=7)
    b = ex._stratified_control(ds, t_dex, t_vts, seed=7)
    assert a.y.tolist() == b.y.tolist()
    assert [str(x) for x in a.t] == [str(x) for x in b.t]


# --- memory-budgeted prediction batches (the guard for Figure 2c) ---------
def test_predict_batch_size_keeps_4096_for_topk_runs():
    """Every top-k experiment already run must keep a batch of 4096, or the
    old results stop reproducing."""
    from tesseract_repro.ml.models import DeepDrebin
    m = DeepDrebin()
    assert m._predict_batch_size(10_000) == 4096
    assert m._predict_batch_size(1_000) == 4096


def test_predict_batch_size_shrinks_for_full_feature_space():
    """Figure 2c: 2,657,297 features. 4096 rows there is 43.5 GB per batch."""
    from tesseract_repro.ml.models import DeepDrebin
    m = DeepDrebin()
    n = 2_657_297
    bs = m._predict_batch_size(n)
    assert 8 <= bs < 4096
    assert bs * n * 4 <= DeepDrebin.PREDICT_BUDGET_BYTES


def test_predict_batch_size_never_zero():
    """However many features there are it must still run, however slowly."""
    from tesseract_repro.ml.models import DeepDrebin
    assert DeepDrebin()._predict_batch_size(10**9) >= 8


def test_logits_are_batch_size_invariant():
    """Dense + Dropout(training=False) are row-independent, so changing the
    batch size must not change the predictions — the condition that makes the
    patch above harmless."""
    import numpy as np
    import scipy.sparse as sp
    from tesseract_repro.ml.models import DeepDrebin

    rng = np.random.default_rng(0)
    X = sp.csr_matrix((rng.random((200, 40)) < 0.2).astype(np.float32))
    y = (rng.random(200) < 0.3).astype(np.int32)
    m = DeepDrebin(epochs=1, hidden_units=(8,), seed=0).fit(X, y)

    a = m._logits(X)
    m.PREDICT_BUDGET_BYTES = 40 * 4 * 10       # force the batch down to 10 rows
    assert m._predict_batch_size(40) == 10      # 10 > the floor of 8, so not clamped
    b = m._logits(X)
    np.testing.assert_allclose(a, b, rtol=1e-5, atol=1e-6)


# ======================================================================
#  Refactor 2026-12-22: a shared dataset interface + traceability coverage checks
# ======================================================================

def test_both_datasets_satisfy_the_protocol():
    """`Dataset` and `EmberData` must satisfy the same contract.

    Before the refactor they were two unrelated classes and `experiment.run`
    accepted both purely by duck typing. This test turns that implicit
    contract into a checkable one.
    """
    import numpy as np
    import scipy.sparse as sp
    from tesseract_repro.ml.datasets import base, android, ember

    ds = android.Dataset(X=sp.csr_matrix(np.eye(4)),
                         y=np.array([0, 1, 0, 1], np.int8),
                         t=np.arange(4), name="toy")
    em = ember.EmberData(X=np.eye(3, 2), y=np.array([0, 1, 0], np.int8),
                         t=np.arange(3), release="2017v2")
    assert isinstance(ds, base.TimeAwareDataset)
    assert isinstance(em, base.TimeAwareDataset)
    assert em.name == "ember-2017v2"


def test_subset_keeps_feature_names_and_type():
    """Slicing ROWS must not drop the feature names (those belong to COLUMNS)."""
    import numpy as np
    import scipy.sparse as sp
    from tesseract_repro.ml.datasets import base, android

    names = np.array(["a", "b", "c"], dtype=object)
    ds = android.Dataset(X=sp.csr_matrix(np.eye(3)),
                         y=np.array([0, 1, 1], np.int8),
                         t=np.arange(3), name="toy", _names=names)
    sub = base.subset(ds, np.array([True, False, True]), suffix="half")
    assert type(sub) is android.Dataset
    assert len(sub) == 2
    assert sub.name == "toy/half"
    assert list(sub.feature_names) == ["a", "b", "c"]


def test_with_timestamps_rejects_wrong_length():
    import numpy as np
    import pytest
    import scipy.sparse as sp
    from tesseract_repro.ml.datasets import base, android

    ds = android.Dataset(X=sp.csr_matrix(np.eye(3)),
                         y=np.array([0, 1, 1], np.int8),
                         t=np.arange(3), name="toy")
    assert list(base.with_timestamps(ds, np.array([9, 8, 7])).t) == [9, 8, 7]
    with pytest.raises(ValueError):
        base.with_timestamps(ds, np.array([1, 2]))


def test_subset_works_on_ember_without_name_field():
    """`EmberData.name` is a property, not a field — this must not blow up."""
    import numpy as np
    from tesseract_repro.ml.datasets import base, ember

    em = ember.EmberData(X=np.eye(4, 2), y=np.array([0, 1, 0, 1], np.int8),
                         t=np.arange(4), release="2018")
    sub = base.subset(em, np.array([0, 2]), suffix="ignored")
    assert type(sub) is ember.EmberData
    assert len(sub) == 2 and sub.name == "ember-2018"


def test_coverage_check_catches_a_missing_artifact():
    """This is the check that caught the missing Table 4 and the folded-in Figure 9."""
    import pandas as pd
    import pytest
    from tesseract_repro.report import traceability

    full = pd.DataFrame({"artifact": list(traceability.INVENTORY),
                         "status": ["match"] * len(traceability.INVENTORY)})
    traceability.check_coverage(full)                      # complete -> no error

    with pytest.raises(AssertionError, match="Table 4"):
        traceability.check_coverage(full[full.artifact != "Table 4"])

    with pytest.raises(AssertionError, match="not in the inventory"):
        traceability.check_coverage(pd.concat([full, pd.DataFrame(
            {"artifact": ["Table 99"], "status": ["match"]})]))


def test_inventory_matches_paper_structure():
    """P2 has exactly 13 figures + 4 tables. Table 4 was once missing from this count."""
    from tesseract_repro.report import traceability

    figs = [k for k in traceability.INVENTORY if k.startswith("Figure")]
    tabs = [k for k in traceability.INVENTORY if k.startswith("Table")]
    assert len(figs) == 13, figs
    assert len(tabs) == 4, tabs
    assert "Figure 14" in traceability.EXTRA_ARTIFACTS      # ours, not P2's
    assert "Figure 14" not in traceability.INVENTORY


def test_panel_names_fold_into_parent_artifact():
    from tesseract_repro.report.traceability import _artifact_key
    assert _artifact_key("Figure 2c") == "Figure 2"
    assert _artifact_key("Table 4") == "Table 4"


# --- Static guard: undefined names ----------------------------------------
# Why this exists: the refactor that split `config` -> `config`/`theme`
# mistakenly wrote `from tesseract_repro import config  # noqa: E402, theme` —
# `theme` landed in the COMMENT, not in the import list. `plotting.base_style()`
# and 6 figure scripts therefore raised NameError. Neither the 53 tests nor the
# traceability md5 comparison noticed, because no test called a plotting function and
# the traceability matrix only reads JSON/CSV already on disk.
# This class of bug is STATIC; catch it with a static tool, not by eye.
def test_no_undefined_names_in_source():
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    out = subprocess.run(
        [sys.executable, "-m", "pyflakes", "src/tesseract_repro", "experiments", "tests"],
        cwd=root, capture_output=True, text=True).stdout

    bad = [ln for ln in out.splitlines() if "undefined name" in ln]
    assert not bad, "undefined names:\n" + "\n".join(bad)


def test_plotting_entry_points_actually_run():
    """`base_style`/`save` must RUN, not merely import."""
    import matplotlib.pyplot as plt

    from tesseract_repro.core import io, plotting

    plotting.base_style()
    out = plotting.save(plt.figure(), "_pytest_smoke")
    try:
        # Where the PNG lands is `io.result_path`'s decision, so compare
        # against it instead of spelling the directory out here.
        assert out.exists() and out == io.result_path("_pytest_smoke.png")
    finally:
        out.unlink(missing_ok=True)


# --- io.write_csv: merge instead of wiping --------------------------------
def _grid(seed, phi, v):
    import pandas as pd
    return pd.DataFrame({"seed": [seed], "phi": [phi], "v": [v]})


def test_write_csv_keeps_rows_the_new_frame_does_not_cover(tmp_path):
    """Re-running one seed must NOT erase the other seeds' results.

    This bug really happened: `exp05 --seeds 0 1 2` produced 60 rows, then one
    default run (seed 0) cut it to 20.
    """
    import pandas as pd

    from tesseract_repro.core import io

    out = tmp_path / "grid.csv"
    io.write_csv(pd.concat([_grid(s, 0.3, s) for s in (0, 1, 2)]), out,
                 keys=["seed", "phi"])
    io.write_csv(_grid(0, 0.3, 99), out, keys=["seed", "phi"])

    got = pd.read_csv(out).sort_values("seed")
    assert list(got.seed) == [0, 1, 2]
    assert list(got.v) == [99, 1, 2]        # seed 0 replaced, 1 and 2 intact


def test_write_csv_matches_float_keys_exactly(tmp_path):
    """The merge key is a float; the re-read must round-trip or it duplicates rows."""
    import pandas as pd

    from tesseract_repro.core import io

    sigma = 0.10222747059368344          # the real sigma-hat of the 2014 slice
    out = tmp_path / "g.csv"
    io.write_csv(_grid(0, sigma, 1), out, keys=["seed", "phi"])
    io.write_csv(_grid(0, sigma, 2), out, keys=["seed", "phi"])

    got = pd.read_csv(out, float_precision="round_trip")
    assert len(got) == 1, "float key did not match -> duplicate row"
    assert got.phi[0] == sigma
    assert got.v[0] == 2


def test_write_csv_refuses_a_key_that_is_not_there(tmp_path):
    import pandas as pd

    from tesseract_repro.core import io

    out = tmp_path / "g.csv"
    io.write_csv(_grid(0, 0.3, 1), out, keys=["seed", "phi"])
    with pytest.raises(ValueError, match="key columns"):
        io.write_csv(pd.DataFrame({"seed": [1], "v": [2]}), out,
                     keys=["seed", "phi"])


def test_write_csv_without_keys_still_overwrites(tmp_path):
    """No keys = the caller asserts this is the whole table."""
    import pandas as pd

    from tesseract_repro.core import io

    out = tmp_path / "g.csv"
    io.write_csv(_grid(0, 0.3, 1), out)
    io.write_csv(_grid(1, 0.4, 2), out)
    assert len(pd.read_csv(out)) == 1


# --- cli / plotting helper ------------------------------------------------
def test_standard_parser_only_adds_what_was_asked_for():
    from tesseract_repro.core import cli

    bare = cli.standard_parser("x")
    assert bare.parse_args([])._get_kwargs() == []

    full = cli.standard_parser("x", model=True, seed=True, top_k=True,
                               force=True).parse_args([])
    assert (full.model, full.force) == ("drebin", False)
    assert full.seed == config.SEED and full.top_k == config.TOP_K_FEATURES


def test_standard_parser_can_restrict_the_model_choices():
    """exp08 only runs Drebin; the parser must refuse deepdrebin."""
    from tesseract_repro.core import cli

    ap = cli.standard_parser("x", model=["drebin"])
    assert ap.parse_args([]).model == "drebin"
    with pytest.raises(SystemExit):
        ap.parse_args(["--model", "deepdrebin"])


def test_panel_returns_a_flat_list_even_for_one_axis():
    from tesseract_repro.core import plotting

    fig, axes = plotting.panel(1)
    assert isinstance(axes, list) and len(axes) == 1
    fig, axes = plotting.panel(3)
    assert len(axes) == 3
    import matplotlib.pyplot as plt
    plt.close("all")
