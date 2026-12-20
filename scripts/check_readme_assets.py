#!/usr/bin/env python3
"""Check README images, links, PNG integrity, and exported results.

Run from any working directory: python scripts/check_readme_assets.py
Requires Python 3.9+ and only standard-library modules.
"""
from __future__ import annotations

import csv
import re
import struct
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", ROOT / "Stellar-Period-Recovery" / "README.md"]
LINK_RE = re.compile(r'!?\[[^\]]*\]\(([^)]+)\)')
IMAGE_RE = re.compile(r'!\[[^\]]*\]\(([^)]+)\)')
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def relative_target(document: Path, link: str) -> Path | None:
    if link.startswith(("https://", "http://", "mailto:", "#", "data:")):
        return None
    target = unquote(link.split("#", 1)[0].split("?", 1)[0])
    return document.parent / target


def valid_png(path: Path) -> bool:
    try:
        with path.open("rb") as stream:
            header = stream.read(24)
        if len(header) < 24 or header[:8] != PNG_MAGIC:
            return False
        if header[12:16] != b"IHDR":
            return False
        width, height = struct.unpack(">II", header[16:24])
        return 0 < width <= 100000 and 0 < height <= 100000
    except OSError:
        return False


def main() -> int:
    errors: list[str] = []
    image_count = 0
    link_count = 0
    for document in DOCS:
        if not document.is_file():
            errors.append(f"Missing README: {document.relative_to(ROOT)}")
            continue
        content = document.read_text(encoding="utf-8")
        image_links = {match.group(1) for match in IMAGE_RE.finditer(content)}
        for match in LINK_RE.finditer(content):
            link = match.group(1)
            path = relative_target(document, link)
            if path is None:
                continue
            link_count += 1
            if not path.is_file():
                errors.append(f"Broken local link: {document.relative_to(ROOT)} -> {link}")
                continue
            if link in image_links:
                image_count += 1
                if path.suffix.lower() == ".png" and not valid_png(path):
                    errors.append(f"Invalid PNG: {path.relative_to(ROOT)}")
        print(f"Checked {document.relative_to(ROOT)}")

    for name in ("period_estimates.csv", "period_recovery_summary.csv", "unit_tests.csv", "estimate_checks.csv"):
        p = ROOT / "results" / name
        if not p.is_file():
            errors.append(f"Missing results file: {p.relative_to(ROOT)}")
        else:
            with p.open(newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            if not rows:
                errors.append(f"Empty results file: {p.relative_to(ROOT)}")
            else:
                print(f"Results: {p.relative_to(ROOT)} ({len(rows)} rows)")

    print(f"Validated {link_count} local README links and {image_count} image references.")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("PASS: All referenced assets and required result tables are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
