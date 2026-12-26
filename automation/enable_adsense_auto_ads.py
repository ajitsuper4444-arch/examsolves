#!/usr/bin/env python3
"""
One-time sitewide edit: enable AdSense Auto ads on every page that already
loads the AdSense script, by inserting the enable_page_level_ads push call
right after the existing loader <script> tag.

Per examsolves CLAUDE.md: sitewide markup changes go through a script, never
hand-edited file by file, and must be idempotent / safe to re-run.

Usage: python3 automation/enable_adsense_auto_ads.py [--dry-run]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOADER_RE = re.compile(
    r'(<script async src="https://pagead2\.googlesyndication\.com/pagead/js/adsbygoogle\.js\?client=ca-pub-6832812892247483" crossorigin="anonymous"></script>)'
)
ENABLE_SNIPPET = (
    '\n<script>'
    '(adsbygoogle = window.adsbygoogle || []).push({'
    'google_ad_client: "ca-pub-6832812892247483", enable_page_level_ads: true'
    '});'
    '</script>'
)

def process(path: Path, dry_run: bool) -> str:
    text = path.read_text(encoding="utf-8")
    if "enable_page_level_ads" in text:
        return "already-enabled"
    if not LOADER_RE.search(text):
        return "no-loader-found"
    new_text = LOADER_RE.sub(lambda m: m.group(1) + ENABLE_SNIPPET, text, count=1)
    if not dry_run:
        path.write_text(new_text, encoding="utf-8")
    return "updated"

def main():
    dry_run = "--dry-run" in sys.argv
    counts = {}
    for html_file in sorted(ROOT.rglob("*.html")):
        # Skip anything under updates_drafts/ (unpublished automation drafts) and .git
        if "updates_drafts" in html_file.parts or ".git" in html_file.parts:
            continue
        status = process(html_file, dry_run)
        counts[status] = counts.get(status, 0) + 1
        if status == "updated" and dry_run:
            print(f"[dry-run] would update: {html_file.relative_to(ROOT)}")
    print("\nSummary:", counts)

if __name__ == "__main__":
    main()
