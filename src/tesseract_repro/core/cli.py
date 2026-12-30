"""Command-line flags shared by the experiment scripts.

Only the flags that genuinely REPEAT are collected here: of the 36
`add_argument` calls across `experiments/`, exactly 18 were the four flags
below. The rest are each experiment's own parameters (`--mu`, `--phi-max`,
`--reject-rate`, `--folds`, …) — those are not boilerplate and must not be
dragged in here.
"""
from __future__ import annotations

import argparse

from tesseract_repro.settings import UNSET, Settings, Unset, resolve

MODELS = ["drebin", "deepdrebin"]


def standard_parser(doc: str | None = None, *, model: bool | list[str] = False,
                    seed: bool = False, top_k: bool = False,
                    force: bool = False, replot: bool = False,
                    seed_default: int | None | Unset = UNSET,
                    top_k_default: int | None | Unset = UNSET,
                    settings: Settings | None = None
                    ) -> argparse.ArgumentParser:
    """Build a parser with the standard flags switched on as requested.

    `model=True` offers both models; pass a list to restrict them (for example
    `model=["drebin"]` when the experiment only runs for Drebin).

    The defaults of `--seed` and `--top-k` are read from `Settings` **when
    this function is called**, so a script can build its parser under a
    different configuration without touching any global.

    `seed_default` / `top_k_default` follow the project's UNSET convention:
    leaving them UNSET means "take it from Settings", while passing `None`
    means "the default really is None". `fig06_decay_and_tau` needs `None`,
    because there those two flags decide the RESULT FILE NAME
    (`exp01-drebin-top10000` versus `…-seed0`), so a default of 0/10000 would
    rename the very baseline that four other scripts load back.
    """
    st = resolve(settings)
    ap = argparse.ArgumentParser(
        description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    if model:
        choices = MODELS if model is True else list(model)
        ap.add_argument("--model", default=choices[0], choices=choices)
    if seed:
        ap.add_argument("--seed", type=int,
                        default=st.seed if seed_default is UNSET else seed_default)
    if top_k:
        ap.add_argument("--top-k", type=int,
                        default=(st.top_k_features if top_k_default is UNSET
                                 else top_k_default),
                        help="reduce to k features by |w| (P2 uses 10000)")
    if force:
        ap.add_argument("--force", action="store_true",
                        help="re-run even if a result already exists on disk")
    if replot:
        ap.add_argument("--replot", action="store_true",
                        help="redraw from the stored results: load no "
                             "dataset and fit nothing. Use it after a "
                             "change to a label, a colour or a figure size")
    return ap
