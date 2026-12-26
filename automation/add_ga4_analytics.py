#!/usr/bin/env python3
"""
One-time, idempotent, reusable sitewide-edit script (per CLAUDE.md convention)
to add the Google Analytics 4 (gtag.js) snippet to every page.

- Inserts the gtag.js loader + config snippet as the first thing inside <head>,
  per Google's own recommended placement, using the real GA4 Measurement ID
  created for the ExamSolves property (G-GQ8NHR7B88).
- Skips updates_drafts/ (unpublished automation drafts) and .git, same as the
  AdSense script.
- Safe to re-run: if the Measurement ID is already present in a file, that file
  is reported as "already-enabled" and left untouched (no duplicate snippets).
- Supports --dry-run to preview the change count before writing anything.

Usage:
    python3 -I automation/add_ga4_analytics.py --dry-run
    python3 -I automation/add_ga4_analytics.py
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MEASUREMENT_ID = "G-GQ8NHR7B88"

HEAD_RE = re.compile(r"^<head>$", re.MULTILINE)

SNIPPET = (
    '<head>\n'
    '<!-- Google tag (gtag.js) -->\n'
    f'<script async src="https://www.googletagmanager.com/gtag/js?id={MEASUREMENT_ID}"></script>\n'
    '<script>\n'
    "  window.dataLayer = window.dataLayer || [];\n"
    "  function gtag(){dataLayer.push(arguments);}\n"
    "  gtag('js', new Date());\n"
    f"  gtag('config', '{MEASUREMENT_ID}');\n"
    '</script>'
)

SKIP_DIR_PARTS = {"updates_drafts", ".git"}


def should_skip(path: Path) -> bool:
    return any(part in SKIP_DIR_PARTS for part in path.parts)


def process_file(path: Path, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")

    if MEASUREMENT_ID in text:
        return "already-enabled"

    if not HEAD_RE.search(text):
        return "no-head-found"

    new_text = HEAD_RE.sub(SNIPPET, text, count=1)

    if not dry_run:
        path.write_text(new_text, encoding="utf-8")

    return "updated"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    counts = {"updated": 0, "already-enabled": 0, "no-head-found": 0}
    problem_files = []

    for path in sorted(ROOT.rglob("*.html")):
        if should_skip(path):
            continue
        status = process_file(path, args.dry_run)
        counts[status] = counts.get(status, 0) + 1
        if status == "no-head-found":
            problem_files.append(path)

    print(f"{'[DRY RUN] ' if args.dry_run else ''}Results:")
    for status, count in counts.items():
        print(f"  {status}: {count}")

    if problem_files:
        print("\nFiles with no <head> match (not modified):")
        for p in problem_files:
            print(f"  {p.relative_to(ROOT)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
