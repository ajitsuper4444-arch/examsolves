#!/usr/bin/env python3
"""Idempotent sitewide rename of the chapter-page question-bank CTA wording
to 'Important Questions' branding, without touching the URL or any markup
structure. Run once from the repo root."""
import glob

OLD_H2 = "📦 Want the complete question bank for this subject?"
NEW_H2 = "📦 Want Important Questions for this subject?"
OLD_P = "All chapters, every CBSE question type (MCQ, Assertion-Reason, Short &amp; Long Answer, Case-Based), real 5-mark questions, full solutions &mdash; one PDF, instant download."
NEW_P = "All chapters, every CBSE question type (MCQ, Assertion-Reason, Short &amp; Long Answer, Case-Based), real 5-mark questions, full solutions &mdash; one Important Questions PDF, instant download."

files = sorted(glob.glob("class10/science/*.html")) + sorted(glob.glob("class10/maths/*.html"))
changed = 0
for f in files:
    with open(f, encoding="utf-8") as fh:
        content = fh.read()
    if OLD_H2 not in content:
        continue
    content = content.replace(OLD_H2, NEW_H2).replace(OLD_P, NEW_P)
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(content)
    changed += 1

print(f"Updated {changed} files.")
