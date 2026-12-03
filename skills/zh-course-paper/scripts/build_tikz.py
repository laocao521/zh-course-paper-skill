#!/usr/bin/env python3
r"""zh-course-paper :: build_tikz.py (MIT License)
==================================================
Compile a standalone XeLaTeX/TikZ diagram into:
  1. Vector PDF   (.pdf) — directly for LaTeX \includegraphics
  2. Editable SVG (.svg) — via dvisvgm --pdf for manual polishing in Inkscape
  3. High-DPI PNG (.png) — 300 DPI via pdftoppm for visual QA inspection

Automatically runs tikz_qa.py static safety checks BEFORE compilation and
tikz_qa.py PDF collision/margin QA AFTER compilation.

Usage:
    python build_tikz.py path/to/arch.tex [--out-dir figures] [--mode research]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile standalone XeLaTeX/TikZ figure with editable SVG export and visual QA."
    )
    parser.add_argument("tex_file", help="Path to standalone .tex file")
    parser.add_argument("--out-dir", default=None, help="Optional directory to copy final .pdf/.svg/.png")
    parser.add_argument("--mode", default="research", choices=["research", "teaching", "compact"])
    parser.add_argument("--dpi", type=int, default=300)
    args = parser.parse_args()

    tex_path = Path(args.tex_file).resolve()
    if not tex_path.exists():
        print(f"[ERROR] File not found: {tex_path}", file=sys.stderr)
        return 1

    work_dir = tex_path.parent
    stem = tex_path.stem
    pdf_path = work_dir / f"{stem}.pdf"
    png_stem = work_dir / stem
    png_path = work_dir / f"{stem}.png"
    svg_path = work_dir / f"{stem}.svg"

    # 1. Static safety & hygiene check
    safety = _run([sys.executable, str(HERE / "tikz_qa.py"), "static", str(tex_path)])
    print("=== [1/4] tikz_qa static ===")
    print(safety.stdout.strip() or safety.stderr.strip())
    if safety.returncode != 0:
        return safety.returncode

    # 2. XeLaTeX compile (-interaction=nonstopmode avoids benign MiKTeX l3backend duplicate-int stop)
    print("=== [2/4] xelatex compile ===")
    if pdf_path.exists():
        pdf_path.unlink()
    comp = _run(["xelatex", "-interaction=nonstopmode", tex_path.name], cwd=work_dir)
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        print("[ERROR] xelatex failed to produce PDF. Tail of output:", file=sys.stderr)
        print("\n".join(comp.stdout.splitlines()[-25:]), file=sys.stderr)
        return 2
    print(f"PDF generated: {pdf_path} ({pdf_path.stat().st_size} bytes)")

    # 3. Render 300 DPI PNG via pdftoppm + Editable SVG via dvisvgm --pdf
    print("=== [3/4] Render PNG (pdftoppm) + Editable SVG (dvisvgm) ===")
    if shutil.which("pdftoppm"):
        ppm = _run(["pdftoppm", "-png", "-r", str(args.dpi), "-singlefile", str(pdf_path), str(png_stem)])
        if ppm.returncode == 0 and png_path.exists():
            print(f"PNG generated: {png_path}")
        else:
            print(f"[WARN] pdftoppm failed: {ppm.stderr.strip()}", file=sys.stderr)
    else:
        print("[INFO] pdftoppm not found on PATH; skipping PNG render.")

    if shutil.which("dvisvgm"):
        svg = _run(["dvisvgm", "--pdf", "--no-fonts", "-o", str(svg_path), str(pdf_path)])
        if svg.returncode == 0 and svg_path.exists():
            print(f"SVG generated: {svg_path} (vector SVG for Inkscape)")
        else:
            print(f"[WARN] dvisvgm SVG export warning: {svg.stderr.strip()}")
    else:
        print("[INFO] dvisvgm not found on PATH; skipping SVG export.")

    # 4. Compiled PDF layout & collision QA
    print(f"=== [4/4] tikz_qa pdf (--mode {args.mode}) ===")
    vqa = _run([sys.executable, str(HERE / "tikz_qa.py"), "pdf", str(pdf_path), "--mode", args.mode])
    print(vqa.stdout.strip() or vqa.stderr.strip())

    # Copy outputs to --out-dir if requested
    if args.out_dir:
        out_dir = Path(args.out_dir).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        for p in (pdf_path, png_path, svg_path):
            if p.exists() and p.parent != out_dir:
                shutil.copy2(p, out_dir / p.name)
        print(f"Copied outputs to: {out_dir}")

    return vqa.returncode


if __name__ == "__main__":
    sys.exit(main())
