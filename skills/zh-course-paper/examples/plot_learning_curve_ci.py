#!/usr/bin/env python3
"""zh-course-paper example 01 :: Experimental Learning / Scaling Curve + 95% CI
===============================================================================
Demonstrates Chart Family 1 using the default WCAG-AA `ocean_dusk` theme:
  - Mean trajectory + 95% CI shaded band (`fill_between`, alpha=0.13)
  - Raw seed replicate scatter (`n=5`, jittered) for transparent small-sample reporting
  - Redundant monochrome-safe encodings (color + linestyle + filled/hollow marker)
  - Direct end-of-line labels instead of a boxed legend covering curves
  - Exports `.pdf` (LaTeX), `.svg` (live editable text in Inkscape), and `.png` (450 DPI)

Usage:
    python skills/zh-course-paper/examples/plot_learning_curve_ci.py
    python skills/zh-course-paper/examples/plot_learning_curve_ci.py --out-dir /tmp/figs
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
    styles = cfg["series_styles"]

    rng = np.random.default_rng(2026)
    sample_sizes = np.array([100, 200, 500, 1000, 2000, 5000])
    x_pos = np.arange(len(sample_sizes), dtype=float)

    # Synthetic 5-seed benchmark trajectories (shape: n_methods x n_sizes x n_seeds)
    means_target = [
        ("本文方法", np.array([74.2, 80.5, 85.8, 88.9, 90.8, 92.1]), np.array([1.3, 1.1, 0.9, 0.8, 0.7, 0.6])),
        ("强基线模型", np.array([67.4, 73.1, 79.4, 83.6, 86.2, 88.0]), np.array([1.6, 1.4, 1.2, 1.0, 0.9, 0.8])),
        ("跨层消融变体", np.array([70.1, 76.2, 82.1, 85.7, 87.9, 89.5]), np.array([1.4, 1.3, 1.1, 0.9, 0.8, 0.7])),
        ("传统基线", np.array([62.0, 66.8, 71.5, 75.1, 77.9, 79.6]), np.array([1.8, 1.6, 1.4, 1.1, 1.0, 0.9])),
    ]
    # Reorder styles so: 0=coral (Ours), 1=deep_teal (Strong baseline), 3=jade (Ablation), 2=slate (Classic)
    style_order = [styles[0], styles[1], styles[3], styles[2]]

    fig, ax = plt.subplots(figsize=(4.8, 3.05))

    n_seeds = 5
    t_crit_95 = 2.776  # Student-t df=4 for 95% CI

    end_labels: list[tuple[float, str, str, bool]] = []
    ours_y0 = 0.0
    strong_y0 = 0.0

    for (name, base_mean, base_sd), st in zip(means_target, style_order):
        # Generate n=5 replicate observations centered cleanly around target mean
        raw = rng.normal(loc=0.0, scale=base_sd[:, None], size=(len(sample_sizes), n_seeds))
        raw = raw - raw.mean(axis=1, keepdims=True) + base_mean[:, None]

        mean_y = raw.mean(axis=1)
        sem_y = raw.std(axis=1, ddof=1) / np.sqrt(n_seeds)
        ci95 = t_crit_95 * sem_y

        if name == "本文方法":
            ours_y0 = float(mean_y[0])
        elif name == "强基线模型":
            strong_y0 = float(mean_y[0])

        # Shaded 95% CI band
        ax.fill_between(
            x_pos,
            mean_y - ci95,
            mean_y + ci95,
            color=st["color"],
            alpha=0.13,
            linewidth=0,
            zorder=1,
        )

        # Raw replicate scatter points (transparent small-sample reporting)
        jitter = rng.uniform(-0.09, 0.09, size=raw.shape)
        ax.scatter(
            np.repeat(x_pos[:, None], n_seeds, axis=1) + jitter,
            raw,
            s=8.5,
            color=st["color"],
            alpha=0.28,
             linewidths=0,
            zorder=2,
        )

        # Mean trajectory with redundant linestyle + hollow/filled marker
        ax.plot(
            x_pos,
            mean_y,
            color=st["color"],
            linestyle=st["ls"],
            linewidth=st["lw"],
            marker=st["marker"],
            markerfacecolor=st["mfc"],
            markeredgecolor=st["color"],
            markeredgewidth=0.95,
            markersize=4.1,
            zorder=4 if name == "本文方法" else 3,
        )

        end_labels.append((float(mean_y[-1]), f"{name} {mean_y[-1]:.1f}%", st["color"], name == "本文方法"))

    # De-collide direct end-of-line labels on the right
    end_labels.sort(key=lambda item: item[0])
    min_gap = 2.05
    adjusted_y = [item[0] for item in end_labels]
    for idx in range(1, len(adjusted_y)):
        if adjusted_y[idx] - adjusted_y[idx - 1] < min_gap:
            adjusted_y[idx] = adjusted_y[idx - 1] + min_gap

    for y_disp, (_, label_txt, color, is_bold) in zip(adjusted_y, end_labels):
        ax.text(
            x_pos[-1] + 0.14,
            y_disp,
            label_txt,
            color=color,
            fontsize=7.3,
            fontweight="bold" if is_bold else "normal",
            va="center",
            ha="left",
        )

    # Small-sample gain callout at N=100
    gain_pp = ours_y0 - strong_y0
    accent = pal.get("coral", styles[0]["color"])
    ax.annotate(
        "",
        xy=(0.0, ours_y0 - 0.5),
        xytext=(0.0, strong_y0 + 0.5),
        arrowprops=dict(arrowstyle="<->", color=accent, lw=0.85),
    )
    ax.annotate(
        f"小样本增益 +{gain_pp:.1f} pp\n(N=100 对比强基线)",
        xy=(0.02, ours_y0 + 0.8),
        xytext=(0.22, 87.6),
        color=accent,
        fontsize=7.0,
        ha="left",
        va="center",
        arrowprops=dict(
            arrowstyle="->",
            color=accent,
            lw=0.75,
            connectionstyle="arc3,rad=0.18",
        ),
    )

    ax.set_xticks(x_pos)
    ax.set_xticklabels([str(n) for n in sample_sizes])
    ax.set_xlim(-0.28, x_pos[-1] + 1.72)
    ax.set_ylim(58.0, 96.5)
    ax.set_xlabel("训练样本规模 $N$")
    ax.set_ylabel("测试集宏平均 F1 (%)")
    ax.set_title("不同训练样本规模下的泛化性能演变（均值 ± 95% CI，n = 5）", pad=7)

    return fig


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate Ocean Dusk learning curve + 95% CI example figure.")
    parser.add_argument(
        "--out-dir",
        default=str(Path(__file__).resolve().parent / "_output"),
        help="Directory to write .pdf, .svg, and .png outputs",
    )
    parser.add_argument("--theme", default="ocean_dusk", choices=["ocean_dusk", "nature_clean"])
    parser.add_argument("--pylustrator", action="store_true", help="Enable interactive Pylustrator GUI")
    args = parser.parse_args()

    fig = build_figure(theme=args.theme, use_pylustrator=args.pylustrator)
    out_base = str(Path(args.out_dir) / "fig_01_learning_curve")
    result = export_editable_figure(fig, out_base, dpi=450)
    plt.close(fig)

    has_fail = any(sev == "FAIL" for sev, _ in result["qa_issues"])
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
