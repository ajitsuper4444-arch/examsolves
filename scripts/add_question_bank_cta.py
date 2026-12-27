#!/usr/bin/env python3
"""Adds a soft CTA banner for the paid Question Bank product to every Class 10
Science and Maths chapter page, right before the pager/footer. Idempotent:
skips files that already have the CTA (marker: id="qbCta")."""
import glob

CTA_MARKER = 'id="qbCta"'

CTA_HTML = (
    '<div class="key-points" id="qbCta" style="margin-top:20px;background:linear-gradient(120deg,var(--c1-bg),var(--c2-bg));text-align:center;">'
    '<h2 style="margin-bottom:6px;font-size:18px;">📦 Want the complete question bank for this subject?</h2>'
    '<p style="color:var(--text-light);font-size:14px;margin-bottom:14px;">All chapters, every CBSE question type (MCQ, Assertion-Reason, Short &amp; Long Answer, Case-Based), real 5-mark questions, full solutions &mdash; one PDF, instant download.</p>'
    '<a href="{root}question-bank-class10.html" class="btn btn-primary">Get it for ₹149 →</a>'
    '</div>\n'
)

def process(path, root_prefix):
    with open(path, encoding="utf-8") as f:
        content = f.read()
    if CTA_MARKER in content:
        return False
    marker = '<div class="pager">'
    idx = content.find(marker)
    if idx == -1:
        print(f"  SKIP (no pager marker): {path}")
        return False
    cta = CTA_HTML.format(root=root_prefix)
    new_content = content[:idx] + cta + content[idx:]
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_content)
    return True

def main():
    changed = 0
    for path in sorted(glob.glob("class10/science/*.html")) + sorted(glob.glob("class10/maths/*.html")):
        if process(path, "../../"):
            changed += 1
    print(f"Updated {changed} files.")

if __name__ == "__main__":
    main()
