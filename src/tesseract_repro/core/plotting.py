"""Kiểu vẽ dùng chung cho các hình tái lập.

Quy ước mã hoá (khác bài báo một cách có chủ ý, và tốt hơn):
  - **Màu** mang ý nghĩa *chỉ số*: F1 / Recall / Precision — 3 hue đã qua
    validator trên nền sáng.
  - **Kiểu nét** mang ý nghĩa *lớp*: liền = malware, đứt = goodware.

Bài báo dùng 6 màu (3 đậm cho mw, 3 nhạt cho gw), tức danh tính phụ thuộc hoàn
toàn vào màu. Cách mã hoá kép ở đây vẫn đọc được khi in đen trắng và với người
mù màu, mà không làm thay đổi bất kỳ con số nào.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt       # noqa: E402

from tesseract_repro.core import config, io, theme  # noqa: E402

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
    """Khung hình chuẩn: áp `base_style`, trả về (fig, danh sách trục 1 chiều).

    Khuôn `base_style() + plt.subplots(1, n, figsize=(w*n, h), sharey=True)`
    đang được chép tay ở 7 script.
    """
    base_style()
    fig, axes = plt.subplots(1, ncols, figsize=(width * ncols, height),
                             sharey=sharey, squeeze=False, **kw)
    return fig, list(axes[0])


def finish(fig, name: str, *, title: str | None = None, legend_from=None,
           legend_cols: int = 6, legend_y: float = -0.09,
           title_y: float | None = None) -> Path:
    """Legend chung + tiêu đề căn trái + lưu. Trả về đường dẫn ảnh.

    `legend_y` / `title_y` phải tham số hoá chứ không cố định: mỗi hình có số
    panel và chiều cao legend khác nhau, đặt cứng một giá trị sẽ làm legend đè
    lên nhãn trục x của panel giữa.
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
    out = io._ensure_parent(config.RESULTS_DIR / f"{name}.png")
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor=theme.SURFACE)
    plt.close(fig)
    return out
