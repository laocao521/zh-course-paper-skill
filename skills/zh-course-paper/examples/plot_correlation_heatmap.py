#!/usr/bin/env python3
"""zh-course-paper example 04 :: Pure-Vector Correlation Heatmap (Ocean Dusk Diverging)
=======================================================================================
Demonstrates Chart Family 4 using the default WCAG-AA `ocean_dusk` theme:
  - Zero-centered Ocean Dusk diverging colormap (`#264653 <-> #F8FAFB <-> #C84B31`)
  - Uses `ax.pcolormesh` (instead of `imshow`) so `.svg` and `.pdf` remain 100% pure
    vector rectangles without embedded base64 raster bitmaps!
  - Automatic cell-by-cell text contrast switching (`white` vs `#1A1A1A`)
  - Exports `.pdf`, Inkscape-editable `.svg` (live text), and `450 DPI` `.png`

Usage:
    python skills/zh-course-paper/examples/plot_correlation_heatmap.py
    python skills/zh-course-paper/examples/plot_correlation_heatmap.py --out-dir /tmp/figs
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from paper_plot_style import apply_theme, export_editable_figure, maybe_start_pylustrator  # noqa: E402


def build_figure(theme: str = "ocean_dusk", use_pylustrator: bool = False):
    maybe_start_pylustrator(enabled=use_pylustrator)
    cfg = apply_theme(theme=theme, lang="zh", constrained_layout=True)
    pal = cfg["palette"]

    neg_pole = pal.get("deep_teal", "#264653")
    pos_pole = pal.get("coral", "#C84B31")
    ocean_dusk_div = mcolors.LinearSegmentedColormap.from_list(
        "ocean_dusk_diverging",
        [neg_pole, "#7393A0", "#F7F9FA", "#DF8A76", pos_pole],
        N=256,
    )

    metrics = ["结构先验", "语义对齐", "正则强度", "校准误差", "推理延迟", "泛化得分"]
    corr = np.array(
        [
            [1.00, 0.54, 0.31, -0.48, 0.19, 0.76],
            [0.54, 1.00, 0.42, -0.52, 0.24, 0.68],
            [0.31, 0.42, 1.00, -0.39, 0.08, 0.45],
            [-0.48, -0.52, -0.39, 1.00, -0.14, -0.64],
            [0.19, 0.24, 0.08, -0.14, 1.00, -0.21],
            [0.76, 0.68, 0.45, -0.64, -0.21, 1.00],
        ]
    )

    n = len(metrics)
    fig, (ax, cax) = plt.subplots(
        1,
        2,
        figsize=(4.55, 3.45),
        gridspec_kw={"width_ratios": [1.0, 0.048]},
    )

    # Pure vector cell mesh with crisp white grid dividers
    ax.pcolormesh(
        np.arange(n + 1),
        np.arange(n + 1),
        corr,
        cmap=ocean_dusk_div,
        vmin=-1.0,
        vmax=1.0,
        edgecolors="white",
        linewidth=1.25,
    )
    ax.invert_yaxis()
    ax.set_aspect("equal")

    # Hide spines around heatmap cells cleanly
    for spine in ax.spines.values():
        spine.set_visible(False)

    # Contrast-aware numeric cell labels (WCAG-readable across mid and extreme tones)
    for row in range(n):
        for col in range(n):
            val = float(corr[row, col])
            txt_color = "white" if abs(val) >= 0.62 else "#1A1A1A"
            ax.text(
                col + 0.5,
                row + 0.5,
                f"{val:.2f}",
                ha="center",
                va="center",
                fontsize=7.2,
                color=txt_color,
            )

    ax.set_xticks(np.arange(n) + 0.5)
    ax.set_yticks(np.arange(n) + 0.5)
    ax.set_xticklabels(metrics, rotation=28, ha="right")
    ax.set_yticklabels(metrics)
    ax.tick_params(length=2.2, width=0.55)
    ax.set_title("核心机制指标与泛化性能相关性矩阵", pad=8)

    # Pure-vector colorbar strip via pcolormesh (avoids base64 raster inside SVG!)
    n_steps = 64
    y_edges = np.linspace(-1.0, 1.0, n_steps + 1)
    grad_vals = 0.5 * (y_edges[:-1] + y_edges[1:])[:, None]
    cax.pcolormesh(
        [0.0, 1.0],
        y_edges,
        grad_vals,
        cmap=ocean_dusk_div,
        vmin=-1.0,
        vmax=1.0,
         shading="flat",
        edgecolors="face",
        linewidth=0.3,
    )
    cax.set_ylim(-1.0, 1.0)
    cax.set_xticks([])
    cax.yaxis.tick_right()
    cax.yaxis.set_label_position("right")
    cax.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    cax.tick_params(labelsize=6.9, width=0.5, length=2.2, direction="out")
    cax.set_ylabel("Pearson $r$", fontsize=7.6)
    for spine in cax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.55)

    return fig


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Ocean Dusk pure-vector correlation heatmap example.")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent / "_output"),
        help="Directory to write .pdf, .svg, and .png outputs",
    )
    parser.add_argument("--theme", default="ocean_dusk", choices=["ocean_dusk", "nature_clean"])
    parser.add_argument("--pylustrator", action="store_true", help="Enable interactive Pylustrator GUI")
    args = parser.parse_args()

    fig = build_figure(theme=args.theme, use_pylustrator=args.pylustrator)
    out_base = str(Path(args.out_dir) / "fig_04_correlation_heatmap")
    result = export_editable_figure(fig, out_base, dpi=450)
    plt.close(fig)

    has_fail = any(sev == "FAIL" for sev, _ in result["qa_issues"])
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
