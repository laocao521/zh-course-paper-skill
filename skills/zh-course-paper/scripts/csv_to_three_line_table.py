#!/usr/bin/env python3
"""zh-course-paper :: csv_to_three_line_table.py (MIT License)
==============================================================
Convert an experimental results CSV/TSV file into a publication-ready Chinese
`booktabs` three-line LaTeX table (`.tex`).

Key Features:
  - Strict `booktabs` three-line geometry (`\\toprule`, `\\midrule`, `\\bottomrule`),
    zero vertical rules (`|`), and caption placed ABOVE the table per Chinese
    academic standard (GB/T 7713 /高校课程论文规范).
  - Smart encoding detection (`utf-8-sig` for Windows Excel BOM CSVs, fallback `gb18030`).
  - Safe LaTeX escaping (`%`, `&`, `#`, `_`) outside inline math spans (`$...$`),
    plus automatic formatting of `±` / `+/-` into `$\\pm$` and `↑`/`↓` into math arrows.
  - Automatic per-column best-value bolding (`--best auto|max|min|none`):
    recognizes `↓` or error/loss/latency headers as lower-is-better and accuracy/F1
    headers as higher-is-better.

Usage:
    python csv_to_three_line_table.py results.csv -o tables/tab_main.tex \\
        --caption "不同模型在测试集上的综合性能对比（均值 $\\pm$ 95\\% CI，n=5）" \\
        --label "tab:main_results" --bold-row "本文方法"
"""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import math
import re
import sys
from pathlib import Path
from typing import Sequence

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

_MATH_SPLIT_RE = re.compile(r"((?<!\\)\$.*?(?<!\\)\$)")
_PM_RE = re.compile(
    r"^\s*([+-]?\d+(?:\.\d+)?)\s*(?:±|\+/-|\\pm)\s*([+-]?\d+(?:\.\d+)?)(\s*%?)\s*$"
)
_PAREN_ERR_RE = re.compile(
    r"^\s*([+-]?\d+(?:\.\d+)?)\s*\(\s*([+-]?\d+(?:\.\d+)?)\s*\)(\s*%?)\s*$"
)
_PLAIN_NUM_RE = re.compile(r"^\s*([+-]?\d+(?:\.\d+)?)(\s*%?)\s*$")

_LOWER_IS_BETTER_HINTS = (
    "↓",
    "\\downarrow",
    "rmse",
    "mae",
    "mse",
    "mape",
    "nll",
    "loss",
    "error",
    "err",
    "perplexity",
    "ppl",
    "fid",
    "ece",
    "brier",
    "latency",
    "time",
    "params",
    "flops",
    "误差",
    "损失",
    "延迟",
    "耗时",
    "参数量",
    "困惑度",
)

_HIGHER_IS_BETTER_HINTS = (
    "↑",
    "\\uparrow",
    "acc",
    "f1",
    "auc",
    "auroc",
    "ap",
    "map",
    "precision",
    "recall",
    "iou",
    "dice",
    "psnr",
    "ssim",
    "bleu",
    "rouge",
    "r2",
    "准确率",
    "精确率",
    "召回率",
    "得分",
    "增益",
)


def _escape_plain_segment(text: str) -> str:
    """Escape LaTeX special characters in plain text (outside `$...$`)."""
    out = text
    out = out.replace("&", r"\&")
    out = out.replace("%", r"\%")
    out = out.replace("#", r"\#")
    out = out.replace("_", r"\_")
    out = out.replace("~", r"\textasciitilde{}")
    out = re.sub(r"\s*(?:±|\+/-)\s*", r" $\\pm$ ", out)
    out = out.replace("↑", r"$\uparrow$")
    out = out.replace("↓", r"$\downarrow$")
    # Collapse accidental double spaces around \pm while keeping single space
    out = re.sub(r" {2,}", " ", out).strip()
    return out


def escape_latex_preserving_math(cell: str) -> str:
    """Escape plain-text LaTeX specials while leaving balanced `$...$` math intact."""
    stripped = cell.strip()
    if not stripped:
        return "--"
    parts = _MATH_SPLIT_RE.split(stripped)
    rendered: list[str] = []
    for idx, part in enumerate(parts):
        if not part:
            continue
        if idx % 2 == 1 and part.startswith("$") and part.endswith("$"):
            rendered.append(part)
        else:
            # Keep raw plain segment spacing around math spans
            escaped = part
            escaped = escaped.replace("&", r"\&")
            escaped = escaped.replace("%", r"\%")
            escaped = escaped.replace("#", r"\#")
            escaped = escaped.replace("_", r"\_")
            escaped = escaped.replace("~", r"\textasciitilde{}")
            escaped = re.sub(r"\s*(?:±|\+/-)\s*", r" $\\pm$ ", escaped)
            escaped = escaped.replace("↑", r"$\uparrow$")
            escaped = escaped.replace("↓", r"$\downarrow$")
            rendered.append(escaped)
    return re.sub(r" {2,}", " ", "".join(rendered)).strip()


def parse_numeric_lead(cell: str) -> float | None:
    """Extract leading scalar metric value from a cell, or None if non-numeric."""
    raw = cell.strip()
    if not raw or raw in {"-", "--", "—", "N/A", "n/a", "nan", "NaN"}:
        return None
    for pattern in (_PM_RE, _PAREN_ERR_RE, _PLAIN_NUM_RE):
        m = pattern.match(raw)
        if m:
            try:
                val = float(m.group(1))
                return val if math.isfinite(val) else None
            except ValueError:
                return None
    return None


def _round_str(num_str: str, precision: int) -> str:
    """Format a decimal string using standard academic half-up rounding."""
    quant = Decimal("1") if precision <= 0 else Decimal("1." + "0" * precision)
    try:
        return str(Decimal(num_str.strip()).quantize(quant, rounding=ROUND_HALF_UP))
    except InvalidOperation:
        return f"{float(num_str):.{precision}f}"


def format_cell_value(cell: str, precision: int | None = None) -> str:
    """Format a single CSV cell into clean LaTeX text/math without bolding."""
    raw = cell.strip()
    if not raw or raw in {"-", "--", "—"}:
        return "--"

    m_pm = _PM_RE.match(raw)
    if m_pm:
        mean_s, err_s, pct_s = m_pm.group(1), m_pm.group(2), m_pm.group(3)
        if precision is not None:
            mean_s = _round_str(mean_s, precision)
            err_s = _round_str(err_s, precision)
        suffix = r"\%" if "%" in pct_s else ""
        return f"{mean_s} $\\pm$ {err_s}{suffix}"

    m_paren = _PAREN_ERR_RE.match(raw)
    if m_paren:
        mean_s, err_s, pct_s = m_paren.group(1), m_paren.group(2), m_paren.group(3)
        if precision is not None:
            mean_s = _round_str(mean_s, precision)
            err_s = _round_str(err_s, precision)
        suffix = r"\%" if "%" in pct_s else ""
        return f"{mean_s} ({err_s}){suffix}"

    m_num = _PLAIN_NUM_RE.match(raw)
    if m_num:
        val_s, pct_s = m_num.group(1), m_num.group(2)
        if precision is not None and ("." in val_s or precision > 0):
            val_s = _round_str(val_s, precision)
        suffix = r"\%" if "%" in pct_s else ""
        return f"{val_s}{suffix}"

    return escape_latex_preserving_math(raw)


def infer_column_direction(header: str, default_mode: str = "auto") -> str:
    """Return 'max', 'min', or 'none' for a given metric column header."""
    if default_mode in {"max", "min", "none"}:
        return default_mode
    lowered = header.lower()
    # Explicit arrow takes highest priority
    if "↓" in header or r"\downarrow" in header:
        return "min"
    if "↑" in header or r"\uparrow" in header:
        return "max"
    for hint in _LOWER_IS_BETTER_HINTS:
        if hint in lowered:
            return "min"
    for hint in _HIGHER_IS_BETTER_HINTS:
        if hint in lowered:
            return "max"
    return "max"


def read_csv_rows(
    csv_path: Path,
    *,
    delimiter: str = ",",
    encoding: str = "utf-8-sig",
) -> list[list[str]]:
    """Read non-empty rows from a CSV file with UTF-8-SIG / GB18030 resilience."""
    encodings_to_try = [encoding]
    if encoding.lower() in {"utf-8", "utf-8-sig"}:
        encodings_to_try.append("gb18030")

    last_err: Exception | None = None
    text = ""
    for enc in encodings_to_try:
        try:
            text = csv_path.read_text(encoding=enc)
            break
        except UnicodeDecodeError as exc:
            last_err = exc
    else:
        raise ValueError(f"Failed to decode {csv_path} with {encodings_to_try}: {last_err}")

    reader = csv.reader(text.splitlines(), delimiter=delimiter)
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if len(rows) < 2:
        raise ValueError("CSV must contain a header row and at least one data row.")

    n_cols = len(rows[0])
    normalized: list[list[str]] = []
    for idx, row in enumerate(rows, start=1):
        if len(row) != n_cols:
            raise ValueError(
                f"CSV row {idx} has {len(row)} columns, expected {n_cols} matching header."
            )
        normalized.append([c.strip() for c in row])
    return normalized


def render_three_line_table(
    rows: Sequence[Sequence[str]],
    *,
    caption: str = "实验结果定量对比",
    label: str = "tab:results",
    align: str | None = None,
    precision: int | None = None,
    best_mode: str = "auto",
    id_cols: int = 1,
    bold_row: str | None = None,
    note: str | None = None,
    tabular_only: bool = False,
    position: str = "htbp",
) -> str:
    """Render parsed CSV rows (header + data) into a `booktabs` LaTeX table string."""
    if len(rows) < 2:
        raise ValueError("Need at least 1 header row and 1 data row.")

    header = list(rows[0])
    data_rows = [list(r) for r in rows[1:]]
    n_cols = len(header)
    id_cols = max(0, min(id_cols, n_cols))

    if align is None:
        col_spec = ("l" * max(1, id_cols) + "c" * max(0, n_cols - max(1, id_cols)))[:n_cols]
    else:
        if "|" in align:
            raise ValueError("Vertical rules ('|') are forbidden in standard three-line tables.")
        if len(align) != n_cols:
            raise ValueError(f"--align length ({len(align)}) must match column count ({n_cols}).")
        col_spec = align

    # Determine winning row indices per metric column
    winners_by_col: dict[int, set[int]] = {}
    for col_idx in range(id_cols, n_cols):
        direction = infer_column_direction(header[col_idx], default_mode=best_mode)
        if direction == "none":
            continue
        parsed_vals: list[tuple[int, float]] = []
        for row_idx, row in enumerate(data_rows):
            val = parse_numeric_lead(row[col_idx])
            if val is not None:
                if precision is not None:
                    val = round(val, precision)
                parsed_vals.append((row_idx, val))
        if len(parsed_vals) < 2:
            continue
        target = (
            max(v for _, v in parsed_vals)
            if direction == "max"
            else min(v for _, v in parsed_vals)
        )
        winners_by_col[col_idx] = {
            r_idx for r_idx, v in parsed_vals if math.isclose(v, target, rel_tol=0.0, abs_tol=1e-12)
        }

    # Format header
    formatted_header = " & ".join(escape_latex_preserving_math(h) for h in header) + r" \\"

    # Format body rows
    formatted_body: list[str] = []
    for row_idx, row in enumerate(data_rows):
        row_matches_highlight = bool(
            bold_row and any(bold_row in row[c] for c in range(max(1, id_cols)))
        )
        out_cells: list[str] = []
        for col_idx, cell in enumerate(row):
            if col_idx < id_cols:
                rendered = escape_latex_preserving_math(cell)
                if row_matches_highlight and rendered != "--":
                    rendered = f"\\textbf{{{rendered}}}"
            else:
                rendered = format_cell_value(cell, precision=precision)
                if row_idx in winners_by_col.get(col_idx, set()) and rendered != "--":
                    rendered = f"\\textbf{{{rendered}}}"
            out_cells.append(rendered)
        formatted_body.append(" & ".join(out_cells) + r" \\")

    indent = "" if tabular_only else "  "
    tab_lines = [
        f"{indent}\\begin{{tabular}}{{{col_spec}}}",
        f"{indent}  \\toprule",
        f"{indent}  {formatted_header}",
        f"{indent}  \\midrule",
        *(f"{indent}  {line}" for line in formatted_body),
        f"{indent}  \\bottomrule",
        f"{indent}\\end{{tabular}}",
    ]

    if tabular_only:
        return "\n".join(tab_lines) + "\n"

    caption_tex = escape_latex_preserving_math(caption)
    lines = [
        f"\\begin{{table}}[{position}]",
        "  \\centering",
        f"  \\caption{{{caption_tex}}}",
        f"  \\label{{{label}}}",
        "  \\small",
        *tab_lines,
    ]
    if note:
        note_tex = escape_latex_preserving_math(note)
        lines.append(f"  \\par\\vspace{{3pt}}{{\\footnotesize\\raggedright {note_tex}\\par}}")
    lines.append("\\end{table}")
    return "\n".join(lines) + "\n"


def convert_csv_to_latex(
    csv_path: str | Path,
    *,
    delimiter: str = ",",
    encoding: str = "utf-8-sig",
    caption: str = "实验结果定量对比",
    label: str = "tab:results",
    align: str | None = None,
    precision: int | None = None,
    best_mode: str = "auto",
    id_cols: int = 1,
    bold_row: str | None = None,
    note: str | None = None,
    tabular_only: bool = False,
    position: str = "htbp",
) -> str:
    rows = read_csv_rows(Path(csv_path), delimiter=delimiter, encoding=encoding)
    return render_three_line_table(
        rows,
        caption=caption,
        label=label,
        align=align,
        precision=precision,
        best_mode=best_mode,
        id_cols=id_cols,
        bold_row=bold_row,
        note=note,
        tabular_only=tabular_only,
        position=position,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert experimental CSV/TSV into a standard Chinese booktabs three-line LaTeX table."
    )
    parser.add_argument("csv_file", help="Path to input .csv or .tsv file")
    parser.add_argument("-o", "--output", default=None, help="Output .tex file path (stdout if omitted)")
    parser.add_argument("--caption", default="实验结果定量对比", help="Table caption (placed ABOVE table)")
    parser.add_argument("--label", default="tab:results", help="LaTeX \\label identifier")
    parser.add_argument("--align", default=None, help="Explicit column spec, e.g. 'lcccc' (no '|' allowed)")
    parser.add_argument("--precision", type=int, default=None, help="Optional fixed decimal places for numbers")
    parser.add_argument(
        "--best",
        default="auto",
        choices=["auto", "max", "min", "none"],
        help="Bold best value per metric column ('auto' detects ↑/↓ and loss/error headers)",
    )
    parser.add_argument("--id-cols", type=int, default=1, help="Number of leading identifier columns (default: 1)")
    parser.add_argument("--bold-row", default=None, help="Substring to bold matching method name in ID column(s)")
    parser.add_argument("--note", default=None, help="Optional table footnote rendered below \\bottomrule")
    parser.add_argument("--tabular-only", action="store_true", help="Emit only \\begin{tabular}...\\end{tabular}")
    parser.add_argument("--position", default="htbp", help="LaTeX float placement specifier (default: htbp)")
    parser.add_argument("--delimiter", default=",", help="Field delimiter (use '\\t' for TSV)")
    parser.add_argument("--encoding", default="utf-8-sig", help="Input file encoding (default: utf-8-sig)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    delim = "\t" if args.delimiter == r"\t" else args.delimiter

    csv_path = Path(args.csv_file)
    if not csv_path.is_file():
        print(f"[ERROR] CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    try:
        tex = convert_csv_to_latex(
            csv_path,
            delimiter=delim,
            encoding=args.encoding,
            caption=args.caption,
            label=args.label,
            align=args.align,
            precision=args.precision,
            best_mode=args.best,
            id_cols=args.id_cols,
            bold_row=args.bold_row,
            note=args.note,
            tabular_only=args.tabular_only,
            position=args.position,
        )
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(tex, encoding="utf-8")
        print(f"[OK] Three-line table written to: {out_path}")
    else:
        print(tex, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
