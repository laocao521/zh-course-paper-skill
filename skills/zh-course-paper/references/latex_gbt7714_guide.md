# Chinese Course Paper LaTeX & GB/T 7714-2015 Guide

## 1. Standard Chinese Course Paper Typography (`ctexart`)
- **Paper & Margins**: A4 (`210mm × 297mm`), top/bottom `2.54cm`, left/right `3.0cm`.
- **Body Text**: 小四号宋体 (`zihao=-4`), 1.35× line spacing (`linespread=1.35`), Latin text in `Times New Roman`.
- **Headings**:
  - Level 1 (`\section`): 四号黑体加粗 (`\zihao{4}\heiti\bfseries`)
  - Level 2 (`\subsection`): 小四号黑体加粗 (`\zihao{-4}\heiti\bfseries`)
  - Level 3 (`\subsubsection`): 小四号楷体加粗 (`\zihao{-4}\kaishu\bfseries`)
- **Captions**: 五号 (`\small`), label bold sans (`图 1` / `表 1`), **Table captions ABOVE tables; Figure captions BELOW figures**.

## 2. Three-Line Tables (`booktabs`)
- Use ONLY `\toprule`, `\midrule`, `\bottomrule`. Never use vertical rules (`|`) or double horizontal lines (`\hline\hline`).
- Report uncertainty transparently in caption or column headers (`均值 ± 95% CI, n=5`), bold the best value per column.

## 3. GB/T 7714-2015 BibTeX Citation Rules
The template uses `\usepackage[sort&compress]{gbt7714}` + `\bibliographystyle{gbt7714-numeric}`:
- Superscript numeric citation `[1]`: `\cite{key}`
- Inline textual citation `文献[1]`: `\cite[]{key}` or `\citet{key}`
- Standard BibTeX entry types:
  - Journal article: `@article` (`author`, `title`, `journal`, `year`, `volume`, `number`, `pages`)
  - Conference paper: `@inproceedings` (`author`, `title`, `booktitle`, `year`, `pages`)
  - Book: `@book` (`author`, `title`, `address`, `publisher`, `year`)
  - Thesis: `@phdthesis` / `@mastersthesis` (`author`, `title`, `address`, `school`, `year`)
  - Online resource: `@misc` (`author`, `title`, `url`, `urldate`, `year`)

## 4. Windows MiKTeX Notes (Verified Locally)
- Always compile with `xelatex -interaction=nonstopmode` (handled automatically by `scripts/build_paper.py` and `scripts/build_tikz.py`).
- If MiKTeX has a newer `expl3` package alongside an older cached `xelatex.fmt`, `l3backend-xetex.def` may print a benign `\g__pdf_backend_object_int already defined` notice—`nonstopmode` compiles cleanly to a valid PDF, and `build_paper.py` filters only this known benign notice while flagging all real errors and undefined references.
- Always run the full 4-pass chain (`xelatex -> bibtex -> xelatex -> xelatex`) whenever `refs.bib` or `\cite{}` changes so `[?]` never appears.
