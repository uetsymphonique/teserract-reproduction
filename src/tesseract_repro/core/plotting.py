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

import matplotlib.text as mtext  # noqa: E402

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
    """Shared legend + centred title + save. Returns the image path.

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
        fig.suptitle(title, fontsize=10.5, **kw)
    return save(fig, name)


#: Width of the report's text block, in inches.
TEXT_WIDTH_IN = 6.5

#: Fraction of the text block each figure occupies in the report. A figure is
#: resized to that width before it is written, so it lands on the page at
#: scale 1.0 and its labels keep the point size they were drawn at. Without
#: this a three-panel figure is authored 15in wide, shrunk to 6.2in by
#: \includegraphics, and its 9pt labels reach the reader at under 4pt.
PAGE_FRACTION = {
    "fig1-distribution": 0.85,
    "fig3-drebin": 0.42, "fig3-deepdrebin": 0.42,
    "fig4-motivating": 0.95,
    "fig5-drebin": 0.95, "fig5-deepdrebin": 0.95,
    "fig7-drebin": 0.98, "fig7-deepdrebin": 0.98,
    "fig08-ember": 0.98, "fig09-ember": 0.42,
    "fig10-drebin": 0.55, "fig10-deepdrebin": 0.55,
    "fig11-drebin": 0.98, "fig11-deepdrebin": 0.98,
    "fig12-drebin": 0.62, "fig12-deepdrebin": 0.62,
    "fig13-cumulative": 0.95,
    "fig14-timestamp-axis-drebin": 0.85,
    "fig14-timestamp-axis-deepdrebin": 0.85,
}


#: A panel narrower than this cannot hold labels at their drawn point size.
MIN_PANEL_IN = 2.4


def _fit_text(fig) -> None:
    """Scale every text artist down when the panels came out narrow.

    Only the three-panel figures reach this: at full text width each panel is
    about 2.1in, and an axis label drawn for a 5in panel runs into its
    neighbour. The floor keeps the result readable rather than merely small.
    """
    n = max(1, len(fig.axes))
    panel = fig.get_size_inches()[0] / n
    if panel >= MIN_PANEL_IN:
        return
    k = max(0.72, panel / MIN_PANEL_IN)
    for t in fig.findobj(mtext.Text):
        t.set_fontsize(t.get_fontsize() * k)


def save(fig, name: str, *, dpi: int = 160) -> Path:
    """Write the figure as vector PDF at the width it occupies on the page.

    PDF rather than PNG: the report typesets these next to the paper's own
    vector figures, and a raster at any dpi reads as the blurry one.
    """
    frac = PAGE_FRACTION.get(name)
    if frac is not None:
        fig.set_size_inches(TEXT_WIDTH_IN * frac, fig.get_size_inches()[1])
        _fit_text(fig)
    out = io._ensure_parent(io.result_path(f"{name}.pdf"))
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor=theme.SURFACE)
    plt.close(fig)
    return out
