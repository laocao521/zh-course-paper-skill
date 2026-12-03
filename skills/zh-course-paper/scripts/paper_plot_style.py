"""zh-course-paper :: paper_plot_style.py
========================================
Fused publication-grade Matplotlib style engine for Chinese & English course papers.

Synthesizes best practices from:
  - K-Dense-AI/scientific-agent-skills (nature.mplstyle 0.5pt gridless geometry + WCAG palette audit)
  - Orchestra-Research/AI-Research-SKILLs (Ocean Dusk semantic palette & serif paper-body harmony)
  - cjh-solver/MathModeling-Skills-Arsenal (scipilot-figure-skill CJK font resolution + visual_qa + check_figure)

Default theme:
  - "ocean_dusk"   : WCAG-AA refined Ocean Dusk palette + K-Dense 0.55pt gridless skeleton + SimSun/STIX serif
                     (100% color-matched to resources/tikz_template/arch_ocean_dusk.tex & draw.io template!)
Alternate preset:
  - "nature_clean" : K-Dense Nature 0.5pt minimalist sans-serif + Okabe-Ito-on-white palette

Editable Post-Processing Built In:
  - Always sets svg.fonttype='none' (live text in Inkscape, NOT flattened paths) and pdf.fonttype=42.
  - export_editable_figure() saves .pdf (LaTeX), .svg (Inkscape), and .png (QA preview) and runs automated QA.
  - Call maybe_start_pylustrator(enabled=True) before creating figures to open Pylustrator GUI for mouse tweaking.
"""
from __future__ import annotations

import os
import sys
import matplotlib
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from visual_qa import audit_layout, print_report as print_qa_report
from check_figure import check_figure, print_report as print_chk_report

NATURE_STYLE_PATH = os.path.join(_HERE, "nature.mplstyle")

# WCAG-AA audited Ocean Dusk palette (all >= 4.5 contrast against #FFFFFF via palette_audit.py)
OCEAN_DUSK = {
    "coral": "#C84B31",     # Ours / core highlight (CR = 4.66)
    "deep_teal": "#264653", # Strong baseline / primary positive (CR = 10.08)
    "jade": "#1E7B70",      # Secondary semantic / contrast / source (CR = 5.09)
    "slate": "#5C6773",     # Classic baseline / muted neutral (CR = 5.77)
    "ochre": "#B57614",     # Warm 5th accent if needed (CR = 3.87)
    "light_gray": "#8D99AE",
}

OKABE_ITO_WHITE = {
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "charcoal": "#333333",
}

# Pre-paired redundant encodings (color + linestyle + filled/hollow marker) for monochrome-print safety
SERIES_STYLES_OCEAN_DUSK = [
    {"color": OCEAN_DUSK["coral"],     "ls": "-",  "marker": "o", "mfc": OCEAN_DUSK["coral"], "lw": 1.35},
    {"color": OCEAN_DUSK["deep_teal"], "ls": "--", "marker": "s", "mfc": "white",             "lw": 1.10},
    {"color": OCEAN_DUSK["slate"],     "ls": ":",  "marker": "^", "mfc": "white",             "lw": 1.00},
    {"color": OCEAN_DUSK["jade"],      "ls": "-.", "marker": "D", "mfc": "white",             "lw": 1.05},
]

SERIES_STYLES_NATURE_CLEAN = [
    {"color": OKABE_ITO_WHITE["blue"],       "ls": "-",  "marker": "o", "mfc": OKABE_ITO_WHITE["blue"], "lw": 1.15},
    {"color": OKABE_ITO_WHITE["vermillion"], "ls": "--", "marker": "s", "mfc": "white",                 "lw": 0.95},
    {"color": OKABE_ITO_WHITE["charcoal"],   "ls": ":",  "marker": "^", "mfc": "white",                 "lw": 0.90},
    {"color": OKABE_ITO_WHITE["green"],      "ls": "-.", "marker": "D", "mfc": "white",                 "lw": 0.95},
]

_CJK_SERIF_PRIORITY = [
    "SimSun", "STSong", "Noto Serif CJK SC", "Source Han Serif SC", "Songti SC"
]
_CJK_SANS_PRIORITY = [
    "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC", "PingFang SC"
]


def _pick_first_font(candidates: list[str], fallback: str) -> str:
    installed = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in installed:
            return name
    return fallback


def maybe_start_pylustrator(enabled: bool = False) -> bool:
    """Optionally launch Pylustrator interactive GUI before creating figures.

    Install with: pip install pylustrator
    When enabled, drag subplots/labels/fonts interactively; saving writes edits back to the script.
    """
    if not enabled:
        return False
    try:
        import pylustrator  # type: ignore
        pylustrator.start()
        return True
    except ImportError:
        print("[INFO] pylustrator 未安装，跳过交互窗口。可运行 `pip install pylustrator` 启用。")
        return False


def apply_theme(
    theme: str = "ocean_dusk",
    lang: str = "zh",
    constrained_layout: bool = True,
) -> dict:
    """Apply the fused publication theme ('ocean_dusk' default or 'nature_clean').

    Returns a dictionary containing the active palette and series styles.
    """
    plt.rcdefaults()
    if os.path.exists(NATURE_STYLE_PATH):
        plt.style.use(NATURE_STYLE_PATH)

    if theme == "ocean_dusk":
        cjk_font = _pick_first_font(_CJK_SERIF_PRIORITY, "SimSun") if lang == "zh" else "Times New Roman"
        serif_stack = [cjk_font, "STSong", "Times New Roman", "DejaVu Serif"] if lang == "zh" else ["Times New Roman", "DejaVu Serif"]
        plt.rcParams.update({
            "font.family": "serif",
            "font.serif": serif_stack,
            "mathtext.fontset": "stix",
            "axes.unicode_minus": False,
            "font.size": 8.0,
            "axes.labelsize": 8.2,
            "axes.titlesize": 8.5,
            "xtick.labelsize": 7.4,
            "ytick.labelsize": 7.4,
            "legend.fontsize": 7.4,
            "legend.frameon": False,
            "axes.linewidth": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": False,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "lines.linewidth": 1.25,
            "lines.markersize": 3.8,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",  # Live editable text in Inkscape!
            "figure.constrained_layout.use": constrained_layout,
        })
        return {
            "theme": "ocean_dusk",
            "palette": OCEAN_DUSK,
            "series_styles": SERIES_STYLES_OCEAN_DUSK,
            "font": cjk_font,
        }

    if theme == "nature_clean":
        cjk_font = _pick_first_font(_CJK_SANS_PRIORITY, "Microsoft YaHei") if lang == "zh" else "Arial"
        sans_stack = [cjk_font, "Arial", "Helvetica", "DejaVu Sans"] if lang == "zh" else ["Arial", "Helvetica", "DejaVu Sans"]
        plt.rcParams.update({
            "font.family": "sans-serif",
            "font.sans-serif": sans_stack,
            "axes.unicode_minus": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",  # Live editable text in Inkscape!
            "figure.constrained_layout.use": constrained_layout,
        })
        return {
            "theme": "nature_clean",
            "palette": OKABE_ITO_WHITE,
            "series_styles": SERIES_STYLES_NATURE_CLEAN,
            "font": cjk_font,
        }

    raise ValueError(f"Unknown theme {theme!r}. Choose 'ocean_dusk' or 'nature_clean'.")


def export_editable_figure(
    fig: matplotlib.figure.Figure,
    basename: str,
    dpi: int = 450,
    formats: tuple[str, ...] = ("pdf", "svg", "png"),
    run_qa: bool = True,
) -> dict:
    """Export LaTeX-ready PDF, Inkscape-editable SVG (live text), and high-DPI PNG, then run QA.

    Args:
        fig: Matplotlib Figure instance.
        basename: Output path without extension (e.g., 'figures/fig_exp').
        dpi: DPI for PNG and any embedded raster elements (default 450).
        formats: Tuple of extensions to save (default: pdf, svg, png).
        run_qa: Run visual_qa.audit_layout and check_figure.py automatically.
    """
    parent = os.path.dirname(os.path.abspath(basename))
    if parent:
        os.makedirs(parent, exist_ok=True)

    qa_issues = []
    if run_qa:
        qa_issues = audit_layout(fig)
        print(f"=== visual_qa.audit_layout ({os.path.basename(basename)}) ===")
        print_qa_report(qa_issues)

    saved_paths: dict[str, str] = {}
    for ext in formats:
        out_path = f"{basename}.{ext}"
        save_kwargs = {"facecolor": "white"}
        if ext in ("png", "pdf"):
            save_kwargs["dpi"] = dpi
        fig.savefig(out_path, **save_kwargs)
        saved_paths[ext] = out_path

    if run_qa and "png" in saved_paths:
        target_in = tuple(float(v) for v in fig.get_size_inches())
        chk_issues, chk_info = check_figure(saved_paths["png"], min_dpi=300, target_inches=target_in)
        print(f"=== check_figure ({os.path.basename(saved_paths['png'])}) ===")
        print_chk_report(saved_paths["png"], chk_issues, chk_info)

    return {"paths": saved_paths, "qa_issues": qa_issues}
