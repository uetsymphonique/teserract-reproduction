"""The traceability matrix — every number carries its provenance and how to recreate it.

For a data-management project this is not an appendix: it IS the content.
Every finding about P2 has the shape "the paper publishes X, we measured Y".
That claim is only credible if Y can be traced back to the exact command that
produced it — precisely what P2 lacks, and the reason we had to guess
throughout (top-10k undeclared, phi* unseeded, Table 3 hiding n_train, the
Figure 13 plotting function commented out).

Each traceability row holds:
    artifact · model · quantity · ours · paper · delta · status · source · command

`status`:
    match       — within tolerance
    mismatch    — outside tolerance
    no_number   — the paper publishes no corresponding value
    missing     — not run yet

Package layout (split out of one 682-line file):
    row.py          Row, the tolerance, result-reading helpers
    collectors.py   one function per artifact — the knowledge about the paper
    inventory.py    13 figures + 4 tables, read off the paper's contents
    engine.py       gather, check coverage, render Markdown
"""
from tesseract_repro.report.traceability.engine import (EXTRA_ARTIFACTS, INVENTORY,
                              _artifact_key, check_coverage, collect,
                              coverage_summary, to_markdown)
from tesseract_repro.report.traceability.row import TOL_AUT, Row

__all__ = ["Row", "TOL_AUT", "collect", "to_markdown", "check_coverage",
           "coverage_summary", "_artifact_key", "INVENTORY", "EXTRA_ARTIFACTS"]
