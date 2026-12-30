"""The shape of `results/`, enforced.

A directory layout that is only a convention drifts back to flat within a
month: a new script calls `open("results/x.csv", "w")`, nobody notices, and
the tree becomes a lie. These tests make the layout a property of the code.

    results/
    ├── TRACEABILITY.csv          the index — stays at the top
    ├── TRACEABILITY.md
    ├── runs/               one JSON per `experiment.run()`: the raw evidence
    ├── tables/             CSV tables of numbers, read against the paper
    └── figures/            PNG

Grouped by KIND of file, not by paper artifact — see `io._BUCKETS` for why
`figure06/`, `table03/`, … was rejected.
"""
from __future__ import annotations

import pathlib

import pytest

from tesseract_repro.core import io
from tesseract_repro.settings import defaults

RESULTS = defaults().results_dir
ALLOWED_DIRS = {"runs", "tables", "figures"}


def _files() -> list[pathlib.Path]:
    return sorted(p for p in RESULTS.rglob("*") if p.is_file())


def test_there_are_results_to_check():
    assert len(_files()) >= 50


@pytest.mark.parametrize("name,sub", [
    ("exp01-drebin-top10000.json", "runs"),
    ("alg1-phistar-drebin.json", "runs"),
    ("table3-drebin.csv", "tables"),
    ("fig3-drebin.csv", "tables"),
    ("fig1-distribution.pdf", "figures"),
    ("TRACEABILITY.csv", ""),
    ("TRACEABILITY.md", ""),
])
def test_bucket_of_routes_by_kind(name, sub):
    assert io.bucket_of(name) == sub
    assert io.result_path(name) == (RESULTS / sub / name if sub
                                    else RESULTS / name)


def test_every_result_file_sits_where_result_path_would_put_it():
    """The one test that actually holds the tree together.

    If a script ever writes straight to `results/` instead of going through
    `io.result_path`, the file lands at the top level and this fails.
    """
    misplaced = [
        f"{p.relative_to(RESULTS)} -> should be "
        f"{io.result_path(p.name).relative_to(RESULTS)}"
        for p in _files()
        if p != io.result_path(p.name)
    ]
    assert not misplaced, (
        "result files are not where io.result_path puts them:\n  "
        + "\n  ".join(misplaced)
        + "\nEither the writer bypassed io.result_path, or _BUCKETS changed "
          "and the files were not moved with it.")


def test_no_unexpected_subdirectories():
    found = {p.name for p in RESULTS.iterdir() if p.is_dir()}
    assert found <= ALLOWED_DIRS, (
        f"unexpected directories in results/: {sorted(found - ALLOWED_DIRS)}. "
        "Add the kind to io._BUCKETS and to ALLOWED_DIRS here, deliberately.")


def test_the_matrix_stays_at_the_top():
    """`results/TRACEABILITY.csv` is the entry point; burying it defeats the point."""
    for name in ("TRACEABILITY.csv", "TRACEABILITY.md"):
        assert (RESULTS / name).is_file(), f"{name} is not at results/ top level"


def test_the_matrix_cites_bare_file_names_not_paths():
    """The `source` column names a file, and `io.result_path` finds it.

    This is what lets the layout change in one function: no stored path ever
    has to be rewritten.
    """
    import pandas as pd
    df = pd.read_csv(RESULTS / "TRACEABILITY.csv")
    with_sep = sorted({s for s in df.source.dropna() if "/" in str(s)})
    assert not with_sep, (
        f"the traceability matrix stores paths, not names: {with_sep}. Store the bare file "
        "name so a layout change stays inside io.result_path.")
