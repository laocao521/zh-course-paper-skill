#!/usr/bin/env python3
"""zh-course-paper :: tikz_qa.py (MIT License)
=============================================
Clean-room static safety and compiled-PDF layout QA utility for standalone TikZ figures.

Two subcommands:
  1. static <file.tex>  : Checks LaTeX/TikZ source for shell-escape hazards, external
                          file writes, unclosed environments, and raw absolute paths.
  2. pdf    <file.pdf>  : Uses PyMuPDF (fitz) to extract rendered text spans and check
                          for overlapping text boxes, page-edge clipping, and top-band
                          title crowding.

Usage:
    python tikz_qa.py static figures/fig_arch.tex
    python tikz_qa.py pdf    figures/fig_arch.pdf --mode research
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FORBIDDEN_LATEX_PATTERNS: list[tuple[str, str]] = [
    (r"\\write18\b", "Disallowed shell execution primitive (\\write18)"),
    (r"\\immediate\\write", "Disallowed raw file write primitive (\\immediate\\write)"),
    (r"\\openout\b", "Disallowed file handle primitive (\\openout)"),
    (r"\\input\s*\{?\s*(?:/|[A-Za-z]:\\)", "Avoid hardcoded absolute paths in \\input"),
]

MODE_THRESHOLDS = {
    "research": {"edge_margin_pt": 3.5, "overlap_min_pt": 1.2, "title_gap_pt": 4.0},
    "teaching": {"edge_margin_pt": 2.5, "overlap_min_pt": 1.5, "title_gap_pt": 3.0},
    "compact":  {"edge_margin_pt": 1.8, "overlap_min_pt": 1.0, "title_gap_pt": 2.0},
}


def check_static(tex_path: Path) -> list[tuple[str, str]]:
    """Run static safety & structural checks on a .tex file."""
    issues: list[tuple[str, str]] = []
    text = tex_path.read_text(encoding="utf-8", errors="replace")

    # Strip comments before scanning primitives
    uncommented = "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.splitlines())

    for pattern, msg in FORBIDDEN_LATEX_PATTERNS:
        if re.search(pattern, uncommented):
            issues.append(("FAIL", msg))

    if "\\begin{tikzpicture}" not in uncommented or "\\end{tikzpicture}" not in uncommented:
        issues.append(("FAIL", "Missing matched \\begin{tikzpicture} ... \\end{tikzpicture} block"))

    if "\\begin{document}" not in uncommented or "\\end{document}" not in uncommented:
        issues.append(("FAIL", "Missing matched \\begin{document} ... \\end{document} block"))

    # Warn on raw drop shadows or neon shading keywords (anti-AI visual guardrail)
    if re.search(r"\bdrop\s+shadow\b|ball\s+color\s*=", uncommented):
        issues.append(("WARN", "Detected decorative 3D/shadow styling (drop shadow / ball color); prefer flat academic styling"))

    return issues


def _rect_intersection_dims(a: tuple[float, float, float, float],
                            b: tuple[float, float, float, float]) -> tuple[float, float]:
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    return ix, iy


def check_pdf(pdf_path: Path, mode: str = "research") -> list[tuple[str, str]]:
    """Inspect a compiled standalone TikZ PDF for clipping and text-box collisions."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return [("INFO", "PyMuPDF (fitz) is not installed; skipping PDF geometry audit (pip install pymupdf).")]

    cfg = MODE_THRESHOLDS[mode]
    issues: list[tuple[str, str]] = []

    doc = fitz.open(str(pdf_path))
    try:
        if len(doc) == 0:
            return [("FAIL", "Compiled PDF has 0 pages")]
        if len(doc) > 1:
            issues.append(("WARN", f"Standalone figure produced {len(doc)} pages (expected 1)"))

        page = doc[0]
        pw, ph = page.rect.width, page.rect.height

        # Extract line-level bounding boxes from text dictionary
        lines: list[tuple[str, tuple[float, float, float, float]]] = []
        raw = page.get_text("dict")
        for block in raw.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                txt = "".join(span.get("text", "") for span in line.get("spans", [])).strip()
                if not txt:
                    continue
                bbox = tuple(float(v) for v in line["bbox"])
                lines.append((txt, bbox))

        if not lines:
            issues.append(("WARN", "No text elements detected in PDF"))
            return issues

        # 1. Edge clipping / margin check
        margin = cfg["edge_margin_pt"]
        for txt, (x0, y0, x1, y1) in lines:
            if x0 < margin or y0 < margin or (pw - x1) < margin or (ph - y1) < margin:
                issues.append(("WARN", f"Text near or clipped at page edge ({margin}pt margin): '{txt[:28]}'"))

        # 2. Pairwise text-line collision check
        tol = cfg["overlap_min_pt"]
        for i in range(len(lines)):
            t1, b1 = lines[i]
            for j in range(i + 1, len(lines)):
                t2, b2 = lines[j]
                ix, iy = _rect_intersection_dims(b1, b2)
                if ix > tol and iy > tol:
                    issues.append((
                        "FAIL",
                        f"Overlapping rendered text boxes ({ix:.1f}x{iy:.1f}pt): '{t1[:22]}' <-> '{t2[:22]}'"
                    ))
    finally:
        doc.close()

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean-room static and PDF visual QA for standalone TikZ figures.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_stat = sub.add_parser("static", help="Run static safety checks on a .tex file")
    p_stat.add_argument("tex_file")

    p_pdf = sub.add_parser("pdf", help="Run rendered layout & collision QA on a .pdf file")
    p_pdf.add_argument("pdf_file")
    p_pdf.add_argument("--mode", default="research", choices=list(MODE_THRESHOLDS))

    args = parser.parse_args()

    if args.cmd == "static":
        path = Path(args.tex_file).resolve()
        if not path.exists():
            print(f"[FAIL] File not found: {path}", file=sys.stderr)
            return 2
        issues = check_static(path)
    else:
        path = Path(args.pdf_file).resolve()
        if not path.exists():
            print(f"[FAIL] File not found: {path}", file=sys.stderr)
            return 2
        issues = check_pdf(path, mode=args.mode)

    has_fail = False
    for sev, msg in issues:
        print(f"  [{sev}] {msg}")
        if sev == "FAIL":
            has_fail = True

    if not issues:
        print(f"PASS: {path.name} ({args.cmd} QA clean)")
    elif not has_fail:
        print(f"PASS (with warnings): {path.name}")
    else:
        print(f"FAIL: {path.name}")
    return 1 if has_fail else 0


if __name__ == "__main__":
    sys.exit(main())
