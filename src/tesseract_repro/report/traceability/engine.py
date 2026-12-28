"""The traceability engine: gather the collectors, check coverage, render Markdown.

It knows nothing about P2's content — that knowledge lives in `collectors.py`
and `inventory.py`. So changing how we score, or how we print the table, does
not mean opening the 500-line file that holds the paper's numbers.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from tesseract_repro.report.traceability.collectors import COLLECTORS
from tesseract_repro.report.traceability.inventory import EXTRA_ARTIFACTS, INVENTORY
from tesseract_repro.report.traceability.row import Row

__all__ = ["collect", "to_markdown", "check_coverage", "coverage_summary",
           "_artifact_key", "INVENTORY", "EXTRA_ARTIFACTS"]

COLUMNS = ["artifact", "model", "quantity", "ours", "paper", "delta",
           "status", "sign_flip", "source", "command", "note"]

def _artifact_key(name: str) -> str:
    """'Figure 2c' -> 'Figure 2'. A sub-panel belongs to its parent artifact."""
    import re
    m = re.match(r"(Figure|Table)\s*(\d+)", name)
    return f"{m.group(1)} {m.group(2)}" if m else name


def check_coverage(df: pd.DataFrame) -> None:
    """Assert that every inventoried artifact has at least one row.

    Raises `AssertionError` rather than printing a warning: a traceability matrix that
    builds successfully while missing an artifact becomes itself a source of
    wrong numbers.
    """
    seen = {_artifact_key(a) for a in df.artifact}
    known = set(INVENTORY) | set(EXTRA_ARTIFACTS)
    missing = sorted(set(INVENTORY) - seen)
    unknown = sorted(seen - known)
    problems = []
    if missing:
        problems.append(f"inventoried artifacts with NO collector: {missing}")
    if unknown:
        problems.append(f"rows for artifacts not in the inventory: {unknown}")
    if problems:
        raise AssertionError("the traceability matrix does not cover the inventory — " + " | ".join(problems))


def coverage_summary(df: pd.DataFrame) -> tuple[int, int, list[str]]:
    """(artifacts that have a number, inventory total, the ones still absent).

    "Has a number" = at least one row that is not `missing`. An artifact whose
    rows are all `missing` is not reproduced yet, even though it appears in
    the traceability matrix.
    """
    done = {_artifact_key(a) for a in df[df.status != "missing"].artifact}
    have = [k for k in INVENTORY if k in done]
    return len(have), len(INVENTORY), [k for k in INVENTORY if k not in done]




def collect() -> pd.DataFrame:
    """Run every declared collector, in declaration order."""
    rows: list[Row] = []
    for fn in COLLECTORS.values():
        rows += fn()
    recs = []
    for r in rows:
        rec = dict(vars(r.finish()))
        # A tolerance can only say "how far"; it cannot say "which way".
        # Recorded per row so a reader never has to work it out from two
        # columns, and so nothing can score `match` while pointing the
        # opposite way without the traceability matrix saying so.
        rec["sign_flip"] = r.sign_flips()
        recs.append(rec)
    df = pd.DataFrame(recs)[COLUMNS]
    check_coverage(df)
    return df


def to_markdown(df: pd.DataFrame) -> str:
    import platform
    from datetime import datetime

    counts = df.status.value_counts().to_dict()
    out = ["# Reproduction traceability matrix — P2 (TESSERACT Extended)", "",
           f"Generated {datetime.now().isoformat(timespec='seconds')} · "
           f"Python {platform.python_version()} · numpy {np.__version__} · "
           f"pandas {pd.__version__}", "",
           "Each row: our number, the number the paper publishes (if any), and "
           "**the command that produced it**. `no_number` means the paper "
           "publishes no corresponding value — not that we failed.", "",
           "| status | rows |", "|---|---|"]
    for k in ("match", "mismatch", "no_number", "missing"):
        out.append(f"| {k} | {counts.get(k, 0)} |")
    out += ["", "## Detail", "",
            "| artifact | model | quantity | ours | paper | delta | status | source | note |",
            "|---|---|---|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        f = lambda v: "" if v is None or (isinstance(v, float) and np.isnan(v)) else v
        out.append("| " + " | ".join(str(f(r[c])) for c in
                   ("artifact", "model", "quantity", "ours", "paper", "delta",
                    "status", "source", "note")) + " |")
    out += ["", "## Commands to regenerate", ""]
    for cmd in sorted(set(df.command) - {"— (cannot be run)"}):
        out.append(f"- `{cmd}`")
    return "\n".join(out) + "\n"
