# Publication Plotting & Post-Editing Guide

## 1. Anti-AI Visual Guardrails
Never generate plots with:
- Default Matplotlib `tab10` / rainbow / `jet` colormaps or neon cyber-purple/cyan gradients.
- Boxed legends covering curves (use direct end-of-line labels or frameless legends in empty whitespace).
- Heavy background grids, top/right spines, 3D bars/pies, or drop shadows.
- Bare mean bar charts for small samples (`n < 10`); always overlay individual points (`scatter` with slight jitter) plus 95% CI or boxplot.
- AI-generated raster images for architecture diagrams (always use native TikZ or flat vector draw.io XML).

## 2. Standard Print Dimensions (Never Scale Down in LaTeX!)
Set `figsize` directly to final print size so font pt sizes remain exact:
- **Single-panel (half width)**: `(3.6, 2.7)` in
- **Two-panel composite `(a)` + `(b)` (full A4 textwidth ≈ 15 cm / 5.9–7.4 in)**: `(7.4, 2.95)` in
- **Multi-panel 2×2 grid**: `(7.4, 5.4)` in

## 3. Four Chart-Family Recipes (Ocean Dusk Default)
All four share `apply_theme(theme="ocean_dusk", lang="zh")`:
1. **Experimental / Learning Curves + 95% CI**:
   - Use `cfg["series_styles"]` (`coral` solid circle, `deep_teal` dashed hollow square, `slate` dotted hollow triangle).
   - Plot `fill_between(..., alpha=0.13, linewidth=0)` + raw replicate points (`s=7.5, alpha=0.30`) + direct end-of-line labels on the right with extended `xlim`.
2. **Empirical / Ablation Forest Plot**:
   - Vertical dashed zero reference line (`#777777`, `lw=0.55`).
   - Top positive factor in `coral` (`#C84B31`), remaining significant positives in `deep_teal` (`#264653`), significant negative in `jade` (`#1E7B70`), non-significant (`n.s.`) in hollow `#666666`.
   - Right-aligned exact effect size + significance stars (`+0.184***`) + subtle p-value footnote in bottom-right.
3. **Distribution Comparison (Boxplot + Stripplot)**:
   - Low-opacity filled boxplot (`alpha=0.20`, `showfliers=False`, crisp `#111111` median line) + overlaid jittered raw points (`edgecolors="white", lw=0.35`) + clean 0.7pt significance bracket.
4. **Correlation / Confusion Heatmap**:
   - Diverging data centered at 0 → `cmap="RdBu_r", vmin=-1, vmax=1`.
   - Single-direction matrix (e.g., confusion matrix / attention) → `cmap="Blues"` or `viridis`.
   - Add crisp white grid borders (`linewidth=1.2`) and auto-contrasted value labels (`white` when `|v| > 0.62`, else `#1A1A1A`).

## 4. Manual Post-Editing Workflow (Layout & Fonts)
After code generates 90% of the figure, the user can manually polish the final 10%:
- **Inkscape (+ Scientific Inkscape extension)**:
  - Open the exported `.svg` (`svg.fonttype='none'` preserves live editable text strings).
  - Double-click any text to edit font/size/wording, drag annotations/legends, then `Save As -> PDF` into `figures/`.
- **Pylustrator (Reproducible Python GUI)**:
  - `pip install pylustrator`
  - Pass `maybe_start_pylustrator(enabled=True)` before creating figures; drag subplots/labels in the Qt window; saving automatically writes clean Matplotlib layout lines back into the script.
- **draw.io (Architecture Diagrams)**:
  - Open `figures/*.drawio` in draw.io Desktop or app.diagrams.net, drag boxes/arrows/fonts, and export cropped `PDF` (`File -> Export as -> PDF`, check `Crop`).
- **Ipe (LaTeX-native GUI)**:
  - Best for geometry/economics diagrams where LaTeX compiles all text directly inside the GUI.
