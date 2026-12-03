#!/usr/bin/env python3
"""License & third-party attribution compliance checker for zh-course-paper-skill."""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

EXPECTED_THIRD_PARTY_FILES = {
    "nature.mplstyle": "MIT",
    "color_palettes.py": "MIT",
    "palette_audit.py": "MIT",
    "_common.py": "MIT",
    "visual_qa.py": "Apache",
    "check_figure.py": "Apache",
}

FORBIDDEN_LICENSE_MARKERS = [
    re.compile(r"GNU\s+(?:AFFERO\s+)?GENERAL\s+PUBLIC\s+LICENSE", re.IGNORECASE),
    re.compile(r"SPDX-License-Identifier:\s*(?:A?GPL|LGPL)", re.IGNORECASE),
    re.compile(r"All\s+Rights\s+Reserved", re.IGNORECASE),
]


def check_repo_licenses(root: Path = REPO_ROOT) -> list[str]:
    errors: list[str] = []

    license_file = root / "LICENSE"
    if not license_file.is_file():
        errors.append("Missing root LICENSE file.")
    else:
        lic_text = license_file.read_text(encoding="utf-8")
        if "MIT License" not in lic_text:
            errors.append("Root LICENSE must declare 'MIT License'.")
        if "Permission is hereby granted, free of charge" not in lic_text:
            errors.append("Root LICENSE is missing standard MIT grant text.")

    notices_file = root / "THIRD_PARTY_NOTICES.md"
    if not notices_file.is_file():
        errors.append("Missing root THIRD_PARTY_NOTICES.md file.")
    else:
        notices_text = notices_file.read_text(encoding="utf-8")
        if "MIT License" not in notices_text:
            errors.append("THIRD_PARTY_NOTICES.md must document MIT upstream components.")
        if "Apache License, Version 2.0" not in notices_text:
            errors.append("THIRD_PARTY_NOTICES.md must document Apache-2.0 upstream components.")

        scripts_dir = root / "skills" / "zh-course-paper" / "scripts"
        for filename in EXPECTED_THIRD_PARTY_FILES:
            if filename not in notices_text:
                errors.append(f"THIRD_PARTY_NOTICES.md omits bundled file: {filename}")
            if not (scripts_dir / filename).is_file():
                errors.append(f"Bundled file listed in notices does not exist: scripts/{filename}")

    skill_md = root / "skills" / "zh-course-paper" / "SKILL.md"
    if not skill_md.is_file():
        errors.append("Missing skills/zh-course-paper/SKILL.md.")
    else:
        skill_text = skill_md.read_text(encoding="utf-8")
        if not skill_text.startswith("---\n") or "name: zh-course-paper" not in skill_text:
            errors.append("SKILL.md is missing valid YAML frontmatter with 'name: zh-course-paper'.")

    # Scan source files for incompatible copyleft or proprietary headers
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(root).parts)
        if ".git" in rel_parts or "__pycache__" in rel_parts or "_output" in rel_parts:
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix.lower() in {".py", ".md", ".tex", ".bib", ".mplstyle", ".yml", ".yaml"}:
            text = path.read_text(encoding="utf-8", errors="ignore")
            for pattern in FORBIDDEN_LICENSE_MARKERS:
                if pattern.search(text):
                    rel = path.relative_to(root).as_posix()
                    errors.append(f"Incompatible license marker ({pattern.pattern}) in {rel}")

    return errors


def main() -> int:
    errors = check_repo_licenses(REPO_ROOT)
    if errors:
        print("[FAIL] License compliance check failed:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print("[PASS] License & third-party notices verified (MIT + Apache-2.0 attributions intact).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
