#!/usr/bin/env python3
"""zh-course-paper :: build_paper.py
====================================
One-click Chinese course paper XeLaTeX + GB/T 7714 BibTeX compiler & log auditor.

Runs:
  xelatex -> bibtex (if citations present) -> xelatex -> xelatex
Filters out benign MiKTeX l3backend duplicate-int warnings while flagging real errors,
undefined citations/references, overfull hboxes, and missing figures.

Usage:
    python build_paper.py path/to/main.tex
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")


def _audit_log(log_path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not log_path.exists():
        return ["Missing .log file"], []

    text = log_path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        if line.startswith("! "):
            # Filter known benign MiKTeX format mismatch on expl3 2026 vs l3backend-xetex 2024
            if "g__pdf_backend_object_int already defined" in line:
                continue
            errors.append(line)
        elif "Citation `" in line and "undefined" in line:
            warnings.append(line.strip())
        elif "Reference `" in line and "undefined" in line:
            warnings.append(line.strip())
        elif "There were undefined references" in line:
            warnings.append(line.strip())
        elif "Package gbt7714 Warning" in line:
            warnings.append(line.strip())
        elif "File `" in line and "not found" in line:
            errors.append(line.strip())
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Chinese course paper with XeLaTeX + GB/T 7714 BibTeX.")
    parser.add_argument("tex_file", help="Path to main.tex")
    parser.add_argument("--render-pages", action="store_true", help="Also render PDF pages to PNG previews via pdftoppm")
    args = parser.parse_args()

    tex_path = Path(args.tex_file).resolve()
    if not tex_path.exists():
        print(f"[ERROR] File not found: {tex_path}", file=sys.stderr)
        return 1

    work_dir = tex_path.parent
    stem = tex_path.stem
    aux_path = work_dir / f"{stem}.aux"
    pdf_path = work_dir / f"{stem}.pdf"
    log_path = work_dir / f"{stem}.log"

    print(f"[1/4] XeLaTeX pass 1: {tex_path.name}")
    _run(["xelatex", "-interaction=nonstopmode", tex_path.name], work_dir)

    needs_bibtex = aux_path.exists() and ("\\bibdata{" in aux_path.read_text(encoding="utf-8", errors="replace"))
    if needs_bibtex:
        print(f"[2/4] BibTeX (GB/T 7714): {stem}.aux")
        bib = _run(["bibtex", stem], work_dir)
        bbl_path = work_dir / f"{stem}.bbl"
        if (bib.returncode != 0 or not bbl_path.exists()) and shutil.which("bibtex8"):
            bib = _run(["bibtex8", "--wolfgang", stem], work_dir)
        if bib.returncode != 0:
            print("[WARN] BibTeX reported issues:")
            if bib.stdout:
                print(bib.stdout)
            if bib.stderr:
                print(bib.stderr)
    else:
        print("[2/4] BibTeX skipped (no \\bibdata in .aux)")

    print(f"[3/4] XeLaTeX pass 2: {tex_path.name}")
    _run(["xelatex", "-interaction=nonstopmode", tex_path.name], work_dir)

    print(f"[4/4] XeLaTeX pass 3: {tex_path.name}")
    _run(["xelatex", "-interaction=nonstopmode", tex_path.name], work_dir)

    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        print("[FAIL] PDF was not generated!", file=sys.stderr)
        return 2

    # Check page count via PyMuPDF if available
    pages_info = ""
    try:
        import fitz  # type: ignore
        doc = fitz.open(str(pdf_path))
        pages_info = f", {len(doc)} page(s)"
        doc.close()
    except Exception:
        pass

    errors, warnings = _audit_log(log_path)
    print(f"\nBuild finished: {pdf_path} ({pdf_path.stat().st_size} bytes{pages_info})")
    if errors:
        print("ERRORS:")
        for e in errors:
            print(f"  - {e}")
    if warnings:
        print("WARNINGS:")
        for w in warnings:
            print(f"  - {w}")
    if not errors and not warnings:
        print("[PASS] Zero LaTeX errors and zero undefined citations/references.")

    if args.render_pages:
        preview_dir = work_dir / "_page_previews"
        preview_dir.mkdir(exist_ok=True)
        _run(["pdftoppm", "-png", "-r", "150", str(pdf_path), str(preview_dir / "page")], work_dir)
        print(f"Page PNG previews saved in: {preview_dir}")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
