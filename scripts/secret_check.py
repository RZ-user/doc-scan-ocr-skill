# -*- coding: utf-8 -*-
"""Small repository secret-pattern check for CI.

This is intentionally conservative and complements, rather than replaces,
GitHub secret scanning.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"Authorization:\s*token\s+[A-Za-z0-9_-]{8,}", re.IGNORECASE),
    re.compile(r"\bapi[_-]?key\s*=\s*['\"][^'\"]+['\"]", re.IGNORECASE),
    re.compile(r"\btoken\s*=\s*['\"][A-Za-z0-9_-]{16,}['\"]", re.IGNORECASE),
]

SKIP_DIRS = {".git", ".venv", "venv", "env", "__pycache__", ".pytest_cache"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".png", ".jpg", ".jpeg", ".pdf", ".zip"}


def iter_files(root: Path):
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() not in SKIP_SUFFIXES:
            yield path


def main() -> None:
    parser = argparse.ArgumentParser(description="Check repository files for common secret patterns.")
    parser.add_argument("root", nargs="?", default=".", help="Repository root.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    findings: list[str] = []

    for path in iter_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for line_number, line in enumerate(text.splitlines(), start=1):
            for pattern in PATTERNS:
                if pattern.search(line):
                    findings.append(f"{path.relative_to(root)}:{line_number}: matched {pattern.pattern}")

    if findings:
        for finding in findings:
            print(finding)
        raise SystemExit(1)

    print("No common secret patterns found.")


if __name__ == "__main__":
    main()
