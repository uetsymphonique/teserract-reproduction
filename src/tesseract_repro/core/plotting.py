"""Shared drawing style for the reproduction figures.

Encoding convention (deliberately different from the paper, and better):
  - **Colour** carries the *metric*: F1 / Recall / Precision — three hues that
    passed the validator against the light surface.
  - **Line style** carries the *class*: solid = malware, dashed = goodware.

The paper uses six colours (three dark for mw, three light for gw), so identity
rests entirely on colour. The double encoding here still reads in black-and-
white print and for colour-blind readers, without changing a single number.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt       # noqa: E402

from tesseract_repro.core import io, theme  # noqa: E402

METRICS = (("f1", "F1"), ("recall", "Recall"), ("precision", "Precision"))


def base_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": theme.SURFACE,
        "axes.facecolor": theme.SURFACE,
        "axes.edgecolor": theme.GRID,
        "axes.labelcolor": theme.INK,
        "text.color": theme.INK,
        "xtick.color": theme.INK,
        "ytick.color": theme.INK,
        "grid.color": theme.GRID,
        "axes.grid": True,
        "grid.linewidth": 0.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 9,
        "legend.frameon": False,
    })


def panel(ncols: int = 1, *, width: float = 5.0, height: float = 3.5,
          sharey: bool = True, **kw):
    """The standard frame: apply `base_style`, return (fig, flat list of axes).

    The pattern `base_style() + plt.subplots(1, n, figsize=(w*n, h),
    sharey=True)` was copied by hand into seven scripts.
    """
    base_style()
    fig, axes = plt.subplots(1, ncols, figsize=(width * ncols, height),
                             sharey=sharey, squeeze=False, **kw)
    return fig, list(axes[0])


def finish(fig, name: str, *, title: str | None = None, legend_from=None,
           legend_cols: int = 6, legend_y: float = -0.09,
           title_y: float | None = None) -> Path:
    """Shared legend + left-aligned title + save. Returns the image path.

    `legend_y` / `title_y` have to be parameters rather than constants: every
    figure has a different panel count and legend height, and one hard-coded
    value makes the legend sit on top of the middle panel's x-axis label.
    """
    if legend_from is not None:
        h, l = legend_from.get_legend_handles_labels()
        fig.legend(h, l, ncols=legend_cols, fontsize=8, loc="lower center",
                   bbox_to_anchor=(0.5, legend_y))
    if title:
        kw = {} if title_y is None else {"y": title_y}
        fig.suptitle(title, x=0.01, ha="left", fontsize=10.5, **kw)
    return save(fig, name)


def save(fig, name: str, *, dpi: int = 160) -> Path:
    out = io._ensure_parent(io.result_path(f"{name}.png"))
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor=theme.SURFACE)
    plt.close(fig)
    return out
