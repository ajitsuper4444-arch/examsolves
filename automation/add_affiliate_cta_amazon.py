#!/usr/bin/env python3
"""
One-time, idempotent, reusable sitewide-edit script (per CLAUDE.md convention)
that adds a single, clearly-disclosed Amazon affiliate CTA card to a small,
hand-picked set of the highest-intent pages on the site, per the monetization
plan's own rollout guidance ("first 3-5 affiliate CTAs ... highest-intent
pages only" -- not a sitewide push).

Design:
- Reuses the existing .key-points card styling already used everywhere else
  on the site (no new ad-like component invented).
- Uses Amazon.in *search* links with the real Associate tag (examsolves-21),
  not fabricated/guessed ASINs for specific products -- this avoids ever
  linking to a wrong, discontinued or out-of-stock product page.
- Every CTA carries the required affiliate disclosure line.
- Every CTA link fires a GA4 `affiliate_click` custom event if gtag() is
  present (guarded -- GA4 install is a separate, not-yet-merged PR, so this
  must not error if gtag is undefined).
- Targets each file via its single, unique closing `</div></section>` that
  immediately precedes `<footer` (verified unique per file before running).
- Safe to re-run: a file that already carries the ASSOCIATE_TAG is reported
  as "already-enabled" and left untouched.

Usage:
    python3 -I automation/add_affiliate_cta_amazon.py --dry-run
    python3 -I automation/add_affiliate_cta_amazon.py
"""
import argparse
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ASSOCIATE_TAG = "examsolves-21"

ANCHOR = "</div></section>"

# path -> (amazon search query, blurb, link text, item_name for GA4 event)
TARGETS = {
    "class10/maths-2025-board-paper-solved.html": (
        "R.D. Sharma Class 10 Maths",
        "Want more practice beyond board papers? R.D. Sharma's Class 10 Maths "
        "guide covers every chapter with extra solved examples and practice "
        "questions.",
        "Check R.D. Sharma Class 10 Maths on Amazon",
        "rd_sharma_class10_maths",
    ),
    "class10/science-2025-board-paper-solved.html": (
        "Lakhmir Singh Class 10 Science",
        "For deeper chapter-wise practice, Lakhmir Singh's Class 10 Science "
        "(Physics, Chemistry, Biology) set is a widely-used companion to "
        "NCERT.",
        "Check Lakhmir Singh Class 10 Science on Amazon",
        "lakhmir_singh_class10_science",
    ),
    "class12/maths-2025-board-paper-solved.html": (
        "NCERT Exemplar Class 12 Maths",
        "NCERT Exemplar Class 12 Maths has tougher, board-exam-style problems "
        "that go beyond the textbook -- useful once you've nailed the basics "
        "here.",
        "Check NCERT Exemplar Class 12 Maths on Amazon",
        "ncert_exemplar_class12_maths",
    ),
    "class12/physics-2025-board-paper-solved.html": (
        "H.C. Verma Concepts of Physics",
        "H.C. Verma's Concepts of Physics is a classic reference for building "
        "deeper conceptual understanding beyond NCERT.",
        "Check Concepts of Physics on Amazon",
        "hc_verma_concepts_of_physics",
    ),
    "formulas-maths.html": (
        "Casio fx-991EX scientific calculator",
        "A good scientific calculator like the Casio fx-991EX makes practicing "
        "these formulas -- especially trigonometry and statistics -- much "
        "faster.",
        "Check Casio fx-991EX on Amazon",
        "casio_fx991ex_calculator",
    ),
}


def amazon_search_url(query: str) -> str:
    q = urllib.parse.quote_plus(query)
    return f"https://www.amazon.in/s?k={q}&tag={ASSOCIATE_TAG}"


def build_cta(query: str, blurb: str, link_text: str, item_name: str) -> str:
    url = amazon_search_url(query)
    onclick = (
        "if(typeof gtag==='function'){"
        f"gtag('event','affiliate_click',"
        f"{{item_name:'{item_name}',page_location:location.href}});"
        "}"
    )
    return (
        '<div class="key-points affiliate-cta">'
        "<h2>\U0001F4D8 Study material for this chapter</h2>"
        f"<p>{blurb}</p>"
        f'<p><a href="{url}" target="_blank" rel="nofollow sponsored noopener" '
        f'onclick="{onclick}">{link_text} \u2192</a></p>'
        '<p class="note" style="font-size:13px;margin-top:8px;">'
        "Affiliate link \u2014 ExamSolves may earn a small commission if you "
        "buy through this link, at no extra cost to you.</p>"
        "</div>"
    )


def process_file(rel_path: str, dry_run: bool) -> str:
    path = ROOT / rel_path
    if not path.exists():
        return "missing-file"

    text = path.read_text(encoding="utf-8")

    if ASSOCIATE_TAG in text:
        return "already-enabled"

    count = text.count(ANCHOR)
    if count != 1:
        return f"anchor-not-unique ({count} occurrences)"

    query, blurb, link_text, item_name = TARGETS[rel_path]
    cta = build_cta(query, blurb, link_text, item_name)
    new_text = text.replace(ANCHOR, cta + ANCHOR, 1)

    if not dry_run:
        path.write_text(new_text, encoding="utf-8")

    return "updated"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    counts = {}
    problems = []

    for rel_path in TARGETS:
        status = process_file(rel_path, args.dry_run)
        counts[status] = counts.get(status, 0) + 1
        if status not in ("updated", "already-enabled"):
            problems.append((rel_path, status))

    print(f"{'[DRY RUN] ' if args.dry_run else ''}Results:")
    for status, count in counts.items():
        print(f"  {status}: {count}")

    if problems:
        print("\nProblem files:")
        for rel_path, status in problems:
            print(f"  {rel_path}: {status}")
        sys.exit(1)


if __name__ == "__main__":
    main()
