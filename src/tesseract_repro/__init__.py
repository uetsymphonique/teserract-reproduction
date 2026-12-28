"""Reproduction of the TESSERACT (Extended Version) experiments — arXiv:2402.01359v2.

Layout — four layers, dependencies may only point downwards
-----------------------------------------------------------
    tesseract_repro.settings   layer 0  Settings: configuration you can PASS AROUND,
                                        resolved at call time
    tesseract_repro.paper      layer 0  reference (numbers the paper prints),
                                        grids (sweep layouts)
    tesseract_repro.core       layer 1  config, io, cli, theme, plotting
    tesseract_repro.ml         layer 2  models, features, sampling, experiment,
                                        tuning, conformal, datasets/
    tesseract_repro.report     layer 3  reporting, traceability matrix/

`tests/test_layering.py` parses every file's AST and fails on any dependency
that points up a layer. The directory tree is only a hint; the test is the
constraint.

The authors' original libraries live under `src/vendor/` (tesseract, ember) —
copied verbatim, see `src/vendor/VENDOR.md`. This `tesseract_repro` package
does **not** change their behaviour; it only supplies configuration, caching
and the comparison layer on top.
"""
from __future__ import annotations

import logging

__version__ = "0.1.0"


def setup_logging(level: int = logging.INFO) -> None:
    """Turn on compact logging for the experiment scripts."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-7s %(name)-18s %(message)s",
        datefmt="%H:%M:%S",
    )
    logging.getLogger("tensorflow").setLevel(logging.ERROR)
