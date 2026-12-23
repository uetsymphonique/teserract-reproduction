"""Presentation tokens for every figure — kept out of `config` on purpose.

`config` should only answer "how is the experiment run". A palette answers
"what does it look like". Mixing them means every hue change touches the file
that also holds `SEED` and `TRAIN_MONTHS`, and vice versa.

The three categorical hues passed `validate_palette.js` against the light
surface #ffffff. The mw/gw distinction is carried by **line style**, not by
colour, so identity is never colour-alone — a hard requirement for colour-blind
readers and for black-and-white print.
"""
from __future__ import annotations

__all__ = ["SERIES_COLORS", "TUNING_COLORS", "INK", "GRID", "SURFACE"]

# Three categorical hues, assigned in a fixed order — never cycled.
SERIES_COLORS = {"f1": "#257de0", "recall": "#f47230", "precision": "#00b894"}

# Figure 7 uses its own encoding: grey = before tuning, blue = after tuning.
# This pair does NOT meet the validator's chroma floor — it is the documented
# "contextual grey" exception: the grey here is a baseline that recedes, not a
# peer series.
TUNING_COLORS = {"baseline": "#6f6f6f", "tuned": "#257de0"}

# Text ink, grid, surface. Text always wears a text token, never a series colour.
INK, GRID, SURFACE = "#191919", "#d8d8d8", "#ffffff"
