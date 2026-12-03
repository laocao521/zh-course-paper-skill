#!/usr/bin/env python3
"""zh-course-paper example 02 :: Empirical / Ablation Forest Plot (Effect Size + 95% CI)
========================================================================================
Demonstrates Chart Family 2 using the default WCAG-AA `ocean_dusk` theme:
  - Standardized regression / ablation marginal effect sizes with horizontal 95% CIs
  - Semantic Ocean Dusk hierarchy:
      * Coral (#C84B31)     -> Primary positive mechanism
      * Deep Teal (#264653) -> Secondary significant positive mechanisms
      * Jade (#1E7B70)      -> Significant negative / control factor
      * Hollow Slate        -> Statistically non-significant factor (n.s.)
  - Exact effect size + significance stars aligned in a clean right-hand text column
  - Exports `.pdf`, Inkscape-editable `.svg` (live text), and `450 DPI` `.png`

Usage:
    python skills/zh-course-paper/examples/plot_ablation_forest.py
    python skills/zh-course-paper/examples/plot_ablation_forest.py --out-dir /tmp/figs
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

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

    primary_c = pal.get("coral", "#C84B31")
    pos_c = pal.get("deep_teal", "#264653")
    neg_c = pal.get("jade", "#1E7B70")
    ns_c = pal.get("slate", "#5C6773")

    # (factor_label, effect_beta, ci_half_width, sig_tag, color, marker, filled)
    factors = [
        ("多尺度结构先验", +0.184, 0.031, "***", primary_c, "o", True),
        ("跨层语义对齐", +0.126, 0.027, "***", pos_c, "o", True),
        ("自适应分布正则", +0.082, 0.029, "**", pos_c, "s", True),
        ("共形温度校准", +0.049, 0.026, "*", pos_c, "s", True),
        ("高频噪声抑制项", -0.056, 0.024, "*", neg_c, "D", True),
        ("静态位置偏置项", +0.017, 0.028, " n.s.", ns_c, "o", False),
    ]

    fig, ax = plt.subplots(figsize=(4.7, 3.05))

    y_positions = np.arange(len(factors))[::-1]

    # Zero-effect dashed reference line
    ax.axvline(0.0, color="#7A828A", linestyle="--", linewidth=0.65, zorder=1)

    text_x = 0.238
    for y, (_, beta, ci, sig, color, marker, is_filled) in zip(y_positions, factors):
        ax.errorbar(
            beta,
            y,
            xerr=ci,
            fmt="none",
            ecolor=color,
            elinewidth=1.15,
            capsize=2.8,
            capthick=0.85,
            zorder=2,
        )
        ax.plot(
            beta,
            y,
            marker=marker,
            markersize=4.8,
            markerfacecolor=color if is_filled else "white",
            markeredgecolor=color,
            markeredgewidth=1.05,
            linestyle="none",
            zorder=3,
        )

        sign_prefix = "+" if beta >= 0 else ""
        label_str = f"{sign_prefix}{beta:.3f}{sig}"
        ax.text(
            text_x,
            y,
            label_str,
            color=color,
            fontsize=7.3,
            fontweight="bold" if sig == "***" and beta > 0.15 else "normal",
            va="center",
            ha="left",
        )

    ax.set_yticks(y_positions)
    ax.set_yticklabels([f[0] for f in factors])
    ax.set_xlim(-0.115, 0.345)
    ax.set_ylim(-0.65, len(factors) - 0.35)
    ax.set_xticks([-0.1, 0.0, 0.1, 0.2])
    ax.set_xlabel("标准化回归效应量 $\\hat{\\beta}$ 与 95% 置信区间")
    ax.set_title("关键机制特征的实证边际贡献检验（95% CI）", pad=7)

    # Compact significance footnote in bottom-right whitespace
    ax.text(
        0.99,
        0.02,
        "*p<0.05   **p<0.01   ***p<0.001",
        transform=ax.transAxes,
        fontsize=6.6,
        color="#5C6773",
        ha="right",
        va="bottom",
    )

    return fig


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Ocean Dusk empirical/ablation forest plot example.")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent / "_output"),
        help="Directory to write .pdf, .svg, and .png outputs",
    )
    parser.add_argument("--theme", default="ocean_dusk", choices=["ocean_dusk", "nature_clean"])
    parser.add_argument("--pylustrator", action="store_true", help="Enable interactive Pylustrator GUI")
    args = parser.parse_args()

    fig = build_figure(theme=args.theme, use_pylustrator=args.pylustrator)
    out_base = str(Path(args.out_dir) / "fig_02_ablation_forest")
    result = export_editable_figure(fig, out_base, dpi=450)
    plt.close(fig)

    has_fail = any(sev == "FAIL" for sev, _ in result["qa_issues"])
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
