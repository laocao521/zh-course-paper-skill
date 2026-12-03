#!/usr/bin/env python3
"""Repository privacy & hardcoded-path scanner for CI and pre-commit QA.

Ensures no tracked or workspace file leaks:
  - Windows drive absolute paths (e.g. C:\\Users\\..., D:/work/...)
  - macOS / Linux personal home paths (e.g. /Users/<name>/..., /home/<name>/...)
  - Local file:/// URIs pointing to host drives or user directories
  - IDE / agent scratch or AppData paths
  - The current host machine's local account username (checked dynamically at runtime
    without hardcoding any personal identifier in this script)
"""
from __future__ import annotations

import getpass
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

GENERIC_CI_USERS = {
    "",
    "runner",
    "github",
    "ubuntu",
    "root",
    "admin",
    "administrator",
    "user",
    "guest",
    "docker",
    "codespace",
    "vscode",
    "default",
    "test",
}

TEXT_EXTENSIONS = {
    ".py",
    ".md",
    ".tex",
    ".bib",
    ".csv",
    ".tsv",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".txt",
    ".mplstyle",
    ".svg",
    ".drawio",
    ".xml",
    ".html",
    ".sh",
    ".ps1",
    ".gitignore",
}

PRIVACY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "Windows absolute path",
        re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:[\\/](?:Users|Documents and Settings|Program Files|Windows|Temp|tmp|home|work)[\\/]", re.IGNORECASE),
    ),
    (
        "Windows drive path literal",
        re.compile(r"(?<![A-Za-z0-9_\[])[A-Za-z]:\\[A-Za-z0-9_\u4e00-\u9fff.-]+\\"),
    ),
    (
        "Unix/macOS personal home path",
        re.compile(r"(?<![A-Za-z0-9_:])/(?:Users|home)/(?!(?:runner|github)\b)[A-Za-z0-9_.\u4e00-\u9fff-]+/"),
    ),
    (
        "Local file:// URI",
        re.compile(r"file:///(?:[A-Za-z]:|Users/|home/)", re.IGNORECASE),
    ),
    (
        "Host AppData or agent scratch path",
        re.compile(r"(?:AppData[\\/](?:Local|Roaming)|\.gemini[\\/]antigravity[\\/](?:scratch|brain))", re.IGNORECASE),
    ),
]


def _detect_local_usernames() -> list[str]:
    candidates: set[str] = set()
    for getter in (
        lambda: getpass.getuser(),
        lambda: Path.home().name,
        lambda: os.environ.get("USERNAME", ""),
        lambda: os.environ.get("USER", ""),
    ):
        try:
            val = (getter() or "").strip()
        except Exception:
            val = ""
        if len(val) >= 2 and val.lower() not in GENERIC_CI_USERS:
            candidates.add(val)
    return sorted(candidates)


def scan_text_for_privacy_leaks(
    text: str,
    *,
    rel_path: str = "<memory>",
    extra_usernames: list[str] | None = None,
) -> list[str]:
    """Scan text content and return human-readable violation strings."""
    findings: list[str] = []
    usernames = extra_usernames if extra_usernames is not None else []

    for line_no, line in enumerate(text.splitlines(), start=1):
        for label, pattern in PRIVACY_PATTERNS:
            match = pattern.search(line)
            if match:
                snippet = match.group(0)
                findings.append(f"{rel_path}:{line_no}: {label} -> {snippet!r}")
        for uname in usernames:
            if uname and uname in line:
                findings.append(f"{rel_path}:{line_no}: leaked local username (<redacted-user>)")
    return findings


def _scan_binary_file(path: Path, rel_path: str, usernames: list[str]) -> list[str]:
    findings: list[str] = []
    data = path.read_bytes()
    binary_probes: list[tuple[str, bytes]] = [
        ("Windows Users path in binary metadata", b":\\Users\\"),
        ("Windows forward-slash Users path in binary metadata", b":/Users/"),
        ("Agent scratch path in binary metadata", b".gemini/antigravity/scratch"),
        ("Agent scratch backslash path in binary metadata", b".gemini\\antigravity\\scratch"),
    ]
    for label, needle in binary_probes:
        if needle.lower() in data.lower():
            findings.append(f"{rel_path}: {label}")
    for uname in usernames:
        for enc in ("utf-8", "utf-16le", "gb18030"):
            try:
                encoded = uname.encode(enc)
            except Exception:
                continue
            if encoded and encoded in data:
                findings.append(f"{rel_path}: binary metadata contains local username (<redacted-user>)")
                break
    return findings


def _iter_repo_files(root: Path) -> list[Path]:
    """List all tracked and non-ignored untracked files via git, with filesystem fallback."""
    try:
        proc = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=str(root),
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        files = [root / line.strip() for line in proc.stdout.splitlines() if line.strip()]
        return [p for p in files if p.is_file()]
    except Exception:
        out: list[Path] = []
        for p in root.rglob("*"):
            if not p.is_file():
                continue
            parts = set(p.relative_to(root).parts)
            if ".git" in parts or "__pycache__" in parts or "_output" in parts or "_page_previews" in parts:
                continue
            out.append(p)
        return out


def main() -> int:
    usernames = _detect_local_usernames()
    files = _iter_repo_files(REPO_ROOT)
    all_findings: list[str] = []

    for file_path in sorted(files):
        rel = file_path.relative_to(REPO_ROOT).as_posix()
        suffix = file_path.suffix.lower()
        is_text = suffix in TEXT_EXTENSIONS or file_path.name in {"LICENSE", ".gitignore"}
        if is_text:
            try:
                content = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                all_findings.extend(_scan_binary_file(file_path, rel, usernames))
                continue
            # Do not flag regex definitions inside this scanner itself unless a real username leaked
            if rel == "tests/check_privacy.py":
                for line_no, line in enumerate(content.splitlines(), start=1):
                    for uname in usernames:
                        if uname and uname in line:
                            all_findings.append(
                                f"{rel}:{line_no}: leaked local username (<redacted-user>)"
                            )
                continue
            all_findings.extend(
                scan_text_for_privacy_leaks(content, rel_path=rel, extra_usernames=usernames)
            )
        else:
            all_findings.extend(_scan_binary_file(file_path, rel, usernames))

    if all_findings:
        print("[FAIL] Privacy / hardcoded path scan failed:", file=sys.stderr)
        for item in all_findings:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"[PASS] Privacy scan clean across {len(files)} repository files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
