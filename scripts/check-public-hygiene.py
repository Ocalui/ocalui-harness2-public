#!/usr/bin/env python3
"""Public-record hygiene gate: blocks secrets, local user paths, NDA leaks, private raw files, and code stubs."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    ".pytest_cache",
    "__pycache__",
    "runs",
}

TEXT_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".json",
    ".yaml",
    ".yml",
    ".md",
    ".css",
    ".html",
    ".toml",
    ".txt",
    ".sh",
    ".example",
}

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_-]{20,}")),
    ("OpenAI/Stripe key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("GitHub PAT", re.compile(r"ghp_[A-Za-z0-9]{20,}")),
    ("GitLab PAT", re.compile(r"glpat-[A-Za-z0-9_-]{20,}")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("Non-empty *_API_KEY", re.compile(r"^[A-Z0-9_]*API_KEY\s*=\s*\S+", re.MULTILINE)),
)

HOME_PATH_RE = re.compile(r"(?:/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+)")
NDA_SCAN_PREFIXES = ("wiki/", "data/", "public/data/", "src/", "plugins/")
NDA_WORD = "m" + "eta"
NDA_RE = re.compile(rf"\b{NDA_WORD}\b", re.IGNORECASE)

STUB_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"//\s*" + "TODO" + r"\b"),
    re.compile(r"//\s*" + "implement here", re.IGNORECASE),
    re.compile(r"//\s*" + "rest of code", re.IGNORECASE),
    re.compile(r"//\s*" + "similar to above", re.IGNORECASE),
)

NOTEBOOK_URL_RE = re.compile(r"notebook" + r"\.google\.com/notebook/", re.IGNORECASE)
PERSONAL_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@" + r"gmail\.com\b", re.IGNORECASE)
XSS_SINK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("dangerously" + "SetInnerHTML", re.compile(r"\b" + "dangerously" + "SetInnerHTML" + r"\b")),
    ("innerHTML assignment", re.compile(r"\b" + "inner" + r"HTML\s*=")),
    ("eval() call", re.compile(r"\b" + "ev" + r"al\s*\(")),
    ("new Function() call", re.compile(r"\bnew\s+" + "Func" + r"tion\s*\(")),
)


def _iter_candidate_files(root: Path) -> list[Path]:
    git_dir = root / ".git"
    if git_dir.exists():
        res = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=root,
            capture_output=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout:
            files: list[Path] = []
            for raw_rel in res.stdout.decode("utf-8", errors="replace").split("\0"):
                if not raw_rel:
                    continue
                p = root / raw_rel
                if p.is_file() and not any(part in IGNORED_DIRS for part in p.relative_to(root).parts):
                    files.append(p)
            return sorted(files)

    files = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(root).parts
        if any(part in IGNORED_DIRS for part in rel_parts):
            continue
        files.append(path)
    return sorted(files)


def scan_repository(root: Path) -> list[str]:
    violations: list[str] = []
    for path in _iter_candidate_files(root):
        rel = path.relative_to(root).as_posix()

        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            violations.append(f"{rel}: tracked env file must not be published")
            continue

        if rel.startswith(".ustht/raw/"):
            violations.append(f"{rel}: private verbatim raw note must stay untracked")
            continue

        if path.suffix.lower() not in TEXT_EXTENSIONS and path.name not in {".gitignore", ".env.example"}:
            continue

        text = path.read_text(encoding="utf-8", errors="replace")

        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                violations.append(f"{rel}: matched {label}")

        if HOME_PATH_RE.search(text):
            violations.append(f"{rel}: contains hardcoded local home path")

        if rel.startswith(NDA_SCAN_PREFIXES) and NDA_RE.search(text):
            violations.append(f"{rel}: contains restricted NDA employer reference")

        if NOTEBOOK_URL_RE.search(text):
            violations.append(f"{rel}: contains private notebook URL")

        if rel != "python/tests/test_pipeline.py" and PERSONAL_EMAIL_RE.search(text):
            violations.append(f"{rel}: contains personal email address")

        if rel.startswith("src/"):
            for xss_label, xss_pat in XSS_SINK_PATTERNS:
                if xss_pat.search(text):
                    violations.append(f"{rel}: unsafe DOM/XSS sink ({xss_label})")

        if rel.startswith("src/") or rel.startswith("plugins/"):
            for stub_pat in STUB_PATTERNS:
                if stub_pat.search(text):
                    violations.append(f"{rel}: matched banned placeholder stub ({stub_pat.pattern})")

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify public-record hygiene rules.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    violations = scan_repository(root)
    if violations:
        print("PUBLIC HYGIENE GATE FAILED:", file=sys.stderr)
        for item in violations:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"PUBLIC HYGIENE GATE PASSED ({root.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
