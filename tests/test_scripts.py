#!/usr/bin/env python3
"""End-to-end unit tests for zh-course-paper-skill scripts, examples, and templates."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "zh-course-paper"
SCRIPTS_DIR = SKILL_DIR / "scripts"
EXAMPLES_DIR = SKILL_DIR / "examples"
TESTS_DIR = REPO_ROOT / "tests"

for p in (SCRIPTS_DIR, TESTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import build_paper  # noqa: E402
import check_figure  # noqa: E402
import check_license  # noqa: E402
import check_privacy  # noqa: E402
import csv_to_three_line_table as c2t  # noqa: E402
import paper_plot_style as pps  # noqa: E402
import tikz_qa  # noqa: E402


class TestCsvToThreeLineTable(unittest.TestCase):
    def test_sample_csv_conversion_and_direction_aware_bolding(self) -> None:
        sample_csv = EXAMPLES_DIR / "sample_results.csv"
        tex = c2t.convert_csv_to_latex(
            sample_csv,
            caption="多样本规模性能对比（均值 ± 95% CI）",
            label="tab:sample",
            bold_row="本文方法",
            note="注：↑ 越大越优，↓ 越小越优。",
        )
        self.assertIn(r"\begin{table}[htbp]", tex)
        self.assertIn(r"\toprule", tex)
        self.assertIn(r"\midrule", tex)
        self.assertIn(r"\bottomrule", tex)
        self.assertNotIn("|", tex)
        self.assertNotIn(r"\hline", tex)
        # Caption must appear ABOVE \begin{tabular}
        self.assertLess(tex.index(r"\caption{"), tex.index(r"\begin{tabular}"))
        # Math span preserved, percent escaped, arrows formatted
        self.assertIn(r"$N=100$ $\uparrow$", tex)
        self.assertIn(r"ECE (\%) $\downarrow$", tex)
        # Higher-is-better column bolds max (74.2), lower-is-better bolds min (2.18 and 14.2)
        self.assertIn(r"\textbf{本文方法}", tex)
        self.assertIn(r"\textbf{74.2 $\pm$ 1.7}", tex)
        self.assertIn(r"\textbf{2.18 $\pm$ 0.21}", tex)
        self.assertIn(r"\textbf{14.2}", tex)

    def test_gb18030_csv_and_precision_and_tabular_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "gbk_results.csv"
            raw_csv = "方法,准确率 (%) ↑,均方根误差 RMSE ↓\n基线_A,81.234,0.412\n本文模型,88.916,0.205\n"
            csv_path.write_bytes(raw_csv.encode("gb18030"))

            tex = c2t.convert_csv_to_latex(
                csv_path,
                precision=2,
                tabular_only=True,
            )
            self.assertTrue(tex.startswith(r"\begin{tabular}{lcc}"))
            self.assertNotIn(r"\begin{table}", tex)
            self.assertIn(r"基线\_A", tex)
            self.assertIn(r"\textbf{88.92}", tex)
            self.assertIn(r"\textbf{0.21}", tex)

    def test_vertical_rule_rejected(self) -> None:
        rows = [["方法", "F1"], ["A", "80.0"], ["B", "85.0"]]
        with self.assertRaises(ValueError):
            c2t.render_three_line_table(rows, align="l|c")

    def test_cli_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_tex = Path(tmp) / "out_table.tex"
            rc = c2t.main([str(EXAMPLES_DIR / "sample_results.csv"), "-o", str(out_tex)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_tex.is_file())
            self.assertIn(r"\toprule", out_tex.read_text(encoding="utf-8"))


class TestPaperPlotStyleAndExamples(unittest.TestCase):
    def test_apply_theme_ocean_dusk_and_nature_clean(self) -> None:
        cfg_od = pps.apply_theme(theme="ocean_dusk", lang="zh")
        self.assertEqual(cfg_od["palette"]["coral"], "#C84B31")
        self.assertEqual(cfg_od["palette"]["deep_teal"], "#264653")
        self.assertEqual(plt.rcParams["svg.fonttype"], "none")
        self.assertEqual(plt.rcParams["pdf.fonttype"], 42)
        self.assertFalse(plt.rcParams["axes.spines.top"])
        self.assertFalse(plt.rcParams["axes.spines.right"])
        self.assertFalse(plt.rcParams["axes.grid"])

        cfg_nc = pps.apply_theme(theme="nature_clean", lang="zh")
        self.assertEqual(cfg_nc["theme"], "nature_clean")
        self.assertEqual(plt.rcParams["svg.fonttype"], "none")

        with self.assertRaises(ValueError):
            pps.apply_theme(theme="unknown_neon_ai")

    def test_all_four_example_scripts_run_and_pass_strict_qa(self) -> None:
        expected_scripts = [
            ("plot_learning_curve_ci.py", "fig_01_learning_curve"),
            ("plot_ablation_forest.py", "fig_02_ablation_forest"),
            ("plot_distribution_boxstrip.py", "fig_03_distribution_boxstrip"),
            ("plot_correlation_heatmap.py", "fig_04_correlation_heatmap"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for script_name, stem in expected_scripts:
                script_path = EXAMPLES_DIR / script_name
                self.assertTrue(script_path.is_file(), f"Missing example script: {script_name}")
                proc = subprocess.run(
                    [sys.executable, str(script_path), "--out-dir", tmp],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    f"{script_name} failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
                )
                for ext in ("pdf", "svg", "png"):
                    out_file = Path(tmp) / f"{stem}.{ext}"
                    self.assertTrue(out_file.is_file(), f"Missing {out_file.name}")
                    self.assertGreater(out_file.stat().st_size, 1000)

                svg_path = Path(tmp) / f"{stem}.svg"
                svg_text = svg_path.read_text(encoding="utf-8")
                self.assertIn("<text", svg_text, f"{stem}.svg must keep editable live <text> nodes")
                svg_issues, _ = check_figure.check_figure(str(svg_path))
                self.assertEqual(svg_issues, [], f"SVG QA issues in {stem}.svg: {svg_issues}")

                png_path = Path(tmp) / f"{stem}.png"
                png_issues, _ = check_figure.check_figure(str(png_path), min_dpi=300)
                self.assertEqual(png_issues, [], f"PNG QA issues in {stem}.png: {png_issues}")


class TestPaletteAuditAndTikzQA(unittest.TestCase):
    def test_ocean_dusk_wcag_aa_contrast(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "palette_audit.py"),
                "--palette",
                "ocean_dusk",
                "--role",
                "normal-text",
                "--fail-on",
                "background",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_tikz_qa_static_checks(self) -> None:
        template_tex = SKILL_DIR / "resources" / "tikz_template" / "arch_ocean_dusk.tex"
        self.assertEqual(tikz_qa.check_static(template_tex), [])

        with tempfile.TemporaryDirectory() as tmp:
            bad_tex = Path(tmp) / "unsafe.tex"
            bad_tex.write_text(
                "\\documentclass{standalone}\n\\begin{document}\n"
                "\\immediate\\write18{whoami}\n"
                "\\begin{tikzpicture}\\node {x};\\end{tikzpicture}\n\\end{document}\n",
                encoding="utf-8",
            )
            issues = tikz_qa.check_static(bad_tex)
            self.assertTrue(any(sev == "FAIL" for sev, _ in issues))


class TestLatexTemplateAndRepoHygiene(unittest.TestCase):
    def test_latex_template_has_coverpage_toggle(self) -> None:
        main_tex = (SKILL_DIR / "resources" / "latex_template" / "main.tex").read_text(encoding="utf-8")
        self.assertIn(r"\newif\ifcoverpage", main_tex)
        self.assertIn(r"\coverpagetrue", main_tex)
        self.assertIn(r"% \coverpagefalse", main_tex)
        self.assertIn(r"\begin{titlepage}", main_tex)
        self.assertIn(r"\UniversityName", main_tex)
        self.assertIn(r"\NoCoverPage", main_tex)

    def test_build_paper_log_auditor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            log_file = Path(tmp) / "paper.log"
            log_file.write_text(
                "! LaTeX Error: Command \\g__pdf_backend_object_int already defined.\n"
                "LaTeX Warning: Citation `missing2026' on page 1 undefined on input line 12.\n",
                encoding="utf-8",
            )
            errors, warnings = build_paper._audit_log(log_file)
            self.assertEqual(errors, [])
            self.assertEqual(len(warnings), 1)

    def test_privacy_scanner_detects_synthetic_leaks_and_passes_repo(self) -> None:
        win_leak = check_privacy.scan_text_for_privacy_leaks("path = 'D:" + "\\Users\\Alice\\secret.csv'")
        unix_leak = check_privacy.scan_text_for_privacy_leaks("src = '/Users/" + "alice/paper/main.tex'")
        user_leak = check_privacy.scan_text_for_privacy_leaks(
            "author = 'SecretLocalHandle'",
            extra_usernames=["SecretLocalHandle"],
        )
        clean_tilde = check_privacy.scan_text_for_privacy_leaks("Copy to ~/.agents/skills/zh-course-paper")
        self.assertTrue(win_leak)
        self.assertTrue(unix_leak)
        self.assertTrue(user_leak)
        self.assertEqual(clean_tilde, [])

        # Full repository must be 100% clean
        self.assertEqual(check_privacy.main(), 0)

    def test_license_compliance_passes_repo(self) -> None:
        self.assertEqual(check_license.check_repo_licenses(REPO_ROOT), [])


if __name__ == "__main__":
    unittest.main()
