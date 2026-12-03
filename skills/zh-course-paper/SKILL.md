---
name: zh-course-paper
description: >-
  Write, typeset, illustrate, and QA Chinese course term papers using a standard
  XeLaTeX (ctexart + GB/T 7714-2015 + booktabs three-line tables) template and a
  distinctive, non-AI-taste publication plotting system (WCAG-AA Ocean Dusk default
  theme + Nature Minimalist preset, native XeLaTeX/TikZ and editable draw.io
  architecture diagrams, Inkscape-editable SVG / Pylustrator post-editing support,
  and triple automated visual QA). Use when the user asks to write or format a
  Chinese course paper, term paper, academic report, draw publication-grade paper
  figures, create architecture diagrams without AI-taste, or polish LaTeX + GB/T 7714
  formatting.
---

# Chinese Course Paper & Non-AI Publication Figures (`zh-course-paper`)

A unified workflow for producing **standard Chinese course papers** (`ctexart` + `GB/T 7714-2015`) with **high-distinctiveness, zero-AI-taste, post-editable figures** across all four academic figure families (experimental curves, empirical/statistical forest & distribution plots, heatmaps, and vector architecture diagrams).

---

## Core Design System (Full-Paper Harmony)

* **Default Theme — `ocean_dusk` (高辨识度专著组合)**：
  * **Skeleton**: `0.55pt` spines (top/right hidden), zero background grid, outward ticks, `450 DPI`, SimSun/STIX serif matching `ctexart` body text.
  * **WCAG-AA Audited Palette** (all `>= 4.5` on `#FFFFFF`, 100% shared across data plots, TikZ, and draw.io):
    * Terracotta Coral `#C84B31` — Ours / core method highlight
    * Deep Teal `#264653` — Strong baseline / primary structure
    * Botanical Jade `#1E7B70` — Secondary contrast / stable input sources
    * Slate Gray `#5C6773` — Classic baseline / muted residual paths
  * **Redundant Encoding**: Always pair color + linestyle (`-`, `--`, `:`, `-.`) + filled/hollow markers so monochrome printing remains unambiguous.
* **Alternate Preset — `nature_clean` (顶刊极致清爽组合)**：
  * `0.5pt` gridless Nature sans-serif (`Microsoft YaHei` / `Noto Sans CJK SC` + `Arial`) + Okabe-Ito-on-white (`#0072B2`, `#D55E00`, `#333333`).

---

## Workflow

*(Below, `<skill-dir>` denotes the directory containing this `SKILL.md` file.)*

### Step 1: Scaffold the Paper Project & Convert Experimental Tables
1. Copy the starter template from [resources/latex_template/](./resources/latex_template/) (`main.tex`, `refs.bib`) into the user's project directory and create a `figures/` folder.
2. Fill in `\UniversityName`, `\PaperCategory`, `\PaperTitleZh`, `\PaperTitleEn`, `\AuthorName`, `\StudentID`, `\CourseName`, `\InstructorName`, `\DepartmentName`, and `\SubmitDate`.
3. **One-Click Standalone Cover Page Toggle**:
   * Leave `\coverpagetrue` enabled (default) in `main.tex` to generate a formal unnumbered university course paper cover page (body text automatically starts at page `1`).
   * Switch to `\coverpagefalse` for a compact single-page header layout on short course reports.
4. **One-Click CSV to `booktabs` Three-Line Table**:
   * Whenever experimental metrics live in `.csv` or `.tsv` files, convert them directly into standard Chinese three-line tables (`\toprule` / `\midrule` / `\bottomrule`, caption above table, automatic `↑/↓` best-value bolding):
     ```bash
     python "<skill-dir>/scripts/csv_to_three_line_table.py" results.csv -o tables/tab_main.tex \
         --caption "不同模型在测试集上的性能对比（均值 $\pm$ 95\% CI，n=5）" \
         --label "tab:main_results" --bold-row "本文方法"
     ```
5. For detailed Chinese typesetting, three-line tables (`booktabs`), and `GB/T 7714-2015` BibTeX conventions, read [references/latex_gbt7714_guide.md](./references/latex_gbt7714_guide.md).

### Step 2: Generate Data, Statistical & Multi-Panel Figures (Non-AI + Post-Editable)
1. Never invent or hide data. For small samples (`n < 10`), overlay raw replicate points alongside mean + 95% CI or boxplot (never bare mean bars). Prefer direct end-of-line labels over boxed legends.
2. Import [scripts/paper_plot_style.py](./scripts/paper_plot_style.py):
   ```python
   import sys
   sys.path.insert(0, "<skill-dir>/scripts")
   from paper_plot_style import apply_theme, export_editable_figure, maybe_start_pylustrator

   maybe_start_pylustrator(enabled=False)  # Set True if user wants mouse GUI tweaking
   cfg = apply_theme(theme="ocean_dusk", lang="zh")  # or theme="nature_clean"
   # ... build figure at final print size (e.g. 7.4 x 2.95 in for 2-panel) ...
   export_editable_figure(fig, "figures/fig_exp", dpi=450)
   ```
3. `export_editable_figure()` automatically exports:
   * `.pdf` (`pdf.fonttype=42`) for direct LaTeX `\includegraphics`,
   * `.svg` (`svg.fonttype='none'`, live text nodes!) for manual font/layout tweaking in **Inkscape**,
   * `.png` (`450 DPI`) for visual inspection,
   * and runs `visual_qa.audit_layout()` + `check_figure.py`.
4. **Mandatory Visual QA**: Always inspect the generated `.png` visually to verify zero text overlap, zero tofu glyphs (`□`), and clean spacing. If changing colors, audit via `python <skill-dir>/scripts/palette_audit.py --palette ocean_dusk --role normal-text`.
5. **Runnable Ocean Dusk Reference Scripts**: Adapt directly from the four verified templates in [examples/](./examples/):
   * [examples/plot_learning_curve_ci.py](./examples/plot_learning_curve_ci.py) — Scaling/learning curves + 95% CI band + raw seed scatter + direct end-of-line labels
   * [examples/plot_ablation_forest.py](./examples/plot_ablation_forest.py) — Empirical/ablation forest plot with semantic Ocean Dusk hierarchy & significance stars
   * [examples/plot_distribution_boxstrip.py](./examples/plot_distribution_boxstrip.py) — Small-sample semi-transparent boxplot + jittered stripplot + significance brackets
   * [examples/plot_correlation_heatmap.py](./examples/plot_correlation_heatmap.py) — Pure-vector (`pcolormesh`) Ocean Dusk diverging correlation heatmap (zero base64 raster in SVG)
6. For chart-family rules and post-editing tools (Inkscape / Pylustrator / draw.io / Ipe), read [references/plotting_guide.md](./references/plotting_guide.md).

### Step 3: Generate Vector Architecture / Workflow Diagrams (Never Use AI Image Generators)
* **Route A — Native XeLaTeX/TikZ (Default, crispest LaTeX math)**:
  1. Start from [resources/tikz_template/arch_ocean_dusk.tex](./resources/tikz_template/arch_ocean_dusk.tex) (concise 1–4 word node labels, protected title band, Ocean Dusk palette, zero drop-shadows/gradients).
  2. Compile & QA with one command:
     ```bash
     python "<skill-dir>/scripts/build_tikz.py" figures/fig_arch.tex --out-dir figures --mode research
     ```
     This runs `tikz_qa.py static`, compiles via `xelatex`, renders `300 DPI` `.png` (`pdftoppm`), exports vector `.svg` (`dvisvgm`), and runs PDF collision/margin QA (`tikz_qa.py pdf --mode research`).
  3. Visually inspect `figures/fig_arch.png`. Fix any reported collision and re-run.
* **Route B — Editable draw.io XML (When user wants drag-and-drop editing)**:
  1. Start from [resources/drawio_template/arch_ocean_dusk.drawio](./resources/drawio_template/arch_ocean_dusk.drawio), keeping the exact Ocean Dusk flat hex palette (`#264653`, `#C84B31`, `#1E7B70`, `#5C6773`).
  2. User opens the `.drawio` file in draw.io Desktop/Web to drag boxes/edit fonts, then exports cropped vector `.pdf` into `figures/`.

### Step 4: Compile the Paper & Run Final De-AI Audit
1. Compile with:
   ```bash
   python "<skill-dir>/scripts/build_paper.py" main.tex --render-pages
   ```
   This runs `xelatex -> bibtex -> xelatex -> xelatex`, checks for undefined citations/references or missing files, and outputs page PNG previews in `_page_previews/`.
2. Visually inspect rendered page PNGs in `_page_previews/` and run through [references/de_ai_checklist.md](./references/de_ai_checklist.md) before delivering the final PDF.
