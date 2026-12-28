"""Which code produced the numbers currently sitting in `results/`.

WHY THIS EXISTS. A version stamp that nothing ever reads is decoration. The
stamp went into every result file because `results/tables/table1-drebin.csv`
was caught holding numbers from two code versions at once — its static cells
written before the fix that seeds both random number generators, its 10-fold
cells after it, and nothing in the file saying so. This module is the reader
that makes the stamp worth writing: it answers, in one line, how many stored
results came from the code that is on disk right now.

It reports; it does not judge. A result from older code is not wrong — most
of `results/` is older code and reproduces exactly. What it is, is
*unverified*, and the difference between "wrong" and "unverified" is the
whole subject of this project.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from tesseract_repro.core import io


@dataclass(frozen=True)
class Survey:
    """How `results/` stands against the code on disk."""

    current: list[str]      # stamped, and the stamp matches the code now
    stale: list[str]        # stamped, but produced by DIFFERENT code
    uncommitted: list[str]  # same code as now, but the tree was edited
    unstamped: list[str]    # written before the stamp existed
    code_hash: str          # what the code on disk hashes to

    @property
    def total(self) -> int:
        return (len(self.current) + len(self.stale)
                + len(self.uncommitted) + len(self.unstamped))

    def summary(self) -> str:
        return (f"Code provenance ({self.code_hash}): {len(self.current)} current, "
                f"{len(self.stale)} from other code, "
                f"{len(self.uncommitted)} from this code but an edited tree, "
                f"{len(self.unstamped)} unstamped, of {self.total} runs")


def survey(runs_dir: Path | None = None) -> Survey:
    """Group every result JSON by whether its code stamp is today's code."""
    from tesseract_repro.ml.experiment import _code_hash

    now = _code_hash()
    root = runs_dir or io.result_path("probe.json").parent
    current: list[str] = []
    stale: list[str] = []
    uncommitted: list[str] = []
    unstamped: list[str] = []

    for path in sorted(root.glob("*.json")):
        try:
            stamp = json.loads(path.read_text(encoding="utf-8")).get("code") or {}
        except (OSError, ValueError):
            continue            # a file we cannot read is not a verdict
        if not stamp.get("hash"):
            unstamped.append(path.name)
        elif stamp["hash"] != now:
            stale.append(path.name)
        elif stamp.get("dirty") == "true":
            # A run made against an edited working tree gets no clean bill:
            # its hash describes code that was never committed anywhere, so
            # nobody else can check it out and re-run it. But it is NOT "from
            # other code" -- that bucket used to swallow this case, and the
            # traceability matrix then reported six runs finished minutes earlier as
            # coming from code they had not come from. Separate verdicts for
            # separate facts.
            uncommitted.append(path.name)
        else:
            current.append(path.name)

    return Survey(current=current, stale=stale, uncommitted=uncommitted,
                  unstamped=unstamped, code_hash=now)
