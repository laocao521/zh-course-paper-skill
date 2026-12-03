# Anti-AI & Pre-Submission Audit Checklist

Run this checklist before delivering the final paper PDF and figures.

## A. De-AI Academic Writing Check (Chinese)
- [ ] **Eliminate AI filler clichés**: Remove or rewrite hollow transitions such as "值得注意的是", "综上所述，本文不仅……而且……", "在当今数字化/智能化浪潮下", "赋能", "抓手", "显著地、极大地、前所未有地".
- [ ] **Concrete claims over vague praise**: Replace "取得了显著提升" with exact numbers & uncertainty (e.g., "在 $N=100$ 时宏平均 F1 较强基线提升 6.8 个百分点，$p<0.01$").
- [ ] **Avoid mechanical parallel triads**: Break up repetitive 3-item bullet lists where every sentence follows "首先……其次……最后……" or "不仅……同时……进而……".
- [ ] **Self-contained captions**: Figure/table captions state what is plotted, sample size `n`, error bar meaning (`SD / SEM / 95% CI`), and main takeaway—never "图 1 展示了……" alone.

## B. Anti-AI Figure & Diagram Check
- [ ] **Palette consistency**: All data plots and TikZ/draw.io diagrams in the paper share the exact same color palette (`ocean_dusk` or `nature_clean`), audited via `palette_audit.py`.
- [ ] **Zero chartjunk**: No top/right spines, no heavy grids, no 3D/glow/drop-shadow effects, no boxed legends overlapping data.
- [ ] **Monochrome safety**: Distinct linestyles and filled/hollow markers so black-and-white printing stays legible.
- [ ] **Editable vector backups**: Every data plot has `.pdf` + `.svg` (`svg.fonttype='none'`); every architecture diagram has `.tex`/`.drawio` + `.pdf` + `.svg`.
- [ ] **Automated + Visual QA passed**: `visual_qa.py`, `check_figure.py`, `tikz_qa.py` (`static` & `pdf`) all PASS, AND every rendered PNG was visually inspected.

## C. LaTeX & GB/T 7714 Formatting Check
- [ ] **Zero broken refs**: No `[?]`, `??`, or undefined citation warnings in `build_paper.py` output.
- [ ] **Three-line tables**: All tables use `booktabs` (`\toprule / \midrule / \bottomrule`) with captions above the table.
- [ ] **Citation authenticity**: Every entry in `refs.bib` is a real, verified publication—never fabricated DOIs, fake page numbers, or hallucinated authors.
- [ ] **Rendered PDF inspection**: Visually check rendered page PNGs (`_page_previews/`) for orphan headings, awkward float placement, or margin overflow.
