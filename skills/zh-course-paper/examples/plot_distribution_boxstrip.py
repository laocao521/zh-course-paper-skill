#!/usr/bin/env python3
"""zh-course-paper example 03 :: Small-Sample Distribution Comparison (Boxplot + Stripplot)
===========================================================================================
Demonstrates Chart Family 3 using the default WCAG-AA `ocean_dusk` theme:
  - Semi-transparent Ocean Dusk boxplots (`alpha=0.20`, `showfliers=False`)
  - Overlaid jittered raw fold/replicate observations (`n=18`) — never bare mean bars!
  - Clean 0.65pt statistical significance brackets (`p`-values from paired/Wilcoxon test)
  - Exports `.pdf`, Inkscape-editable `.svg` (live text), and `450 DPI` `.png`

Usage:
    python skills/zh-course-paper/examples/plot_distribution_boxstrip.py
    python skills/zh-course-paper/examples/plot_distribution_boxstrip.py --out-dir /tmp/figs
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


def _add_sig_bracket(ax, x1: float, x2: float, y: float, h: float, label: str) -> None:
    ax.plot(
        [x1, x1, x2, x2],
        [y, y + h, y + h, y],
        color="#222222",
        linewidth=0.68,
        clip_on=False,
    )
    ax.text(
        0.5 * (x1 + x2),
        y + h + 0.25,
        label,
        ha="center",
        va="bottom",
        fontsize=7.1,
        color="#222222",
    )


def build_figure(theme: str = "ocean_dusk", use_pylustrator: bool = False):
    maybe_start_pylustrator(enabled=use_pylustrator)
    cfg = apply_theme(theme=theme, lang="zh", constrained_layout=True)
    pal = cfg["palette"]

    colors = [
        pal.get("slate", "#5C6773"),
        pal.get("jade", "#1E7B70"),
        pal.get("deep_teal", "#264653"),
        pal.get("coral", "#C84B31"),
    ]
    labels = ["传统基线", "强基线模型", "消融变体", "本文方法"]

    rng = np.random.default_rng(42)
    n_folds = 18
    groups = [
        rng.normal(loc=76.3, scale=1.75, size=n_folds),
        rng.normal(loc=83.1, scale=1.80, size=n_folds),
        rng.normal(loc=86.9, scale=1.65, size=n_folds),
        rng.normal(loc=90.3, scale=1.18, size=n_folds),
    ]

    fig, ax = plt.subplots(figsize=(4.5, 3.05))
    positions = np.arange(1, len(groups) + 1, dtype=float)

    bp = ax.boxplot(
        groups,
        positions=positions,
        widths=0.44,
        patch_artist=True,
        showfliers=False,
        zorder=2,
    )

    for patch, color in zip(bp["boxes"], colors):
        rgba_fill = mcolors.to_rgba(color, alpha=0.20)
        rgba_edge = mcolors.to_rgba(color, alpha=0.85)
        patch.set_facecolor(rgba_fill)
        patch.set_edgecolor(rgba_edge)
        patch.set_linewidth(0.8)

    for idx, color in enumerate(colors):
        edge_c = mcolors.to_rgba(color, alpha=0.85)
        for whisker in bp["whiskers"][2 * idx : 2 * idx + 2]:
            whisker.set(color=edge_c, linewidth=0.7)
        for cap in bp["caps"][2 * idx : 2 * idx + 2]:
            cap.set(color=edge_c, linewidth=0.7)
        bp["medians"][idx].set(color="#181818", linewidth=1.25)

    # Overlay raw replicate strip points
    for pos, values, color in zip(positions, groups, colors):
        jitter = rng.uniform(-0.11, 0.11, size=len(values))
        ax.scatter(
            np.full_like(values, pos) + jitter,
            values,
            s=15,
            color=color,
            alpha=0.82,
            edgecolors="white",
            linewidths=0.38,
            zorder=3,
        )

    # Clean non-overlapping significance brackets
    _add_sig_bracket(ax, 3.0, 4.0, y=93.2, h=0.65, label="** (p = 0.002)")
    _add_sig_bracket(ax, 2.0, 4.0, y=95.3, h=0.65, label="*** (p < 0.001)")

    ax.set_xticks(positions)
    ax.set_xticklabels(labels)
    ax.set_xlim(0.42, 4.58)
    ax.set_ylim(71.0, 98.2)
    ax.set_xlabel(f"模型配置（n = {n_folds} 折交叉验证原始观测分布）")
    ax.set_ylabel("跨折验证准确率 (%)")
    ax.set_title("多配置跨折泛化分布与配对显著性检验", pad=7)

    return fig


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Ocean Dusk boxplot + stripplot distribution example.")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent / "_output"),
        help="Directory to write .pdf, .svg, and .png outputs",
    )
    parser.add_argument("--theme", default="ocean_dusk", choices=["ocean_dusk", "nature_clean"])
    parser.add_argument("--pylustrator", action="store_true", help="Enable interactive Pylustrator GUI")
    args = parser.parse_args()

    fig = build_figure(theme=args.theme, use_pylustrator=args.pylustrator)
    out_base = str(Path(args.out_dir) / "fig_03_distribution_boxstrip")
    result = export_editable_figure(fig, out_base, dpi=450)
    plt.close(fig)

    has_fail = any(sev == "FAIL" for sev, _ in result["qa_issues"])
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
