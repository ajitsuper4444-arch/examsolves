# ExamSolves.in — repo guide

## What this is
A static CBSE Class 10 & 12 study site: chapter notes, solved questions, sample
papers, past papers, formula sheets. 356 plain HTML files, no server, no
database. Hosted on Vercel, deployed from `main`.

The pages here are the **build output** — there is no generator script
(`build.py` or similar) committed to this repo. Pages are edited directly as
HTML. If a generator exists, it lives outside this repo; don't assume one and
don't invent one.

## Architecture
- Root: top-level pages (`index.html`, `class10.html`, `class12.html`,
  `formulas.html`, `updates.html`, etc.)
- `class10/`, `class12/` — one HTML file per subject/chapter
- `pdf/` — static PDF assets
- `style.css`, `script.js` — shared across every page, loaded with a
  cache-busting `?v=` query string that must be bumped when either file
  changes materially
- Every page repeats the same header/nav/footer markup inline (no includes/
  templating). Changing nav or footer means editing all 356 files consistently
  — use a script, never hand-edit each file.
- Relative paths to the root vary by folder depth (`""`, `"../"`, `"../../"`)
  — any sitewide edit script must detect and preserve the correct prefix per
  file.

## Design system
- Primary colors: `--primary` blue `#2563eb`, `--c2` purple `#7c3aed`,
  `--accent` amber `#f59e0b`. Full palette in `style.css` `:root`.
- Fonts: Inter (body), Poppins (display/headings), loaded from Google Fonts.
- Icons are emoji, not an icon font or SVG icon set — keep this consistent
  unless asked to change it sitewide.
- Cards/sections use `.subject-card`, `.feature`, `.key-points`,
  `.update-card` (new, added for CBSE Updates) with existing border-radius,
  shadow, and hover conventions — reuse these classes rather than inventing
  new ad hoc styles.

## SEO preservation rules (hard constraints)
- **Never change an existing indexed URL path.** Every `.html` file's path is
  presumed indexed by Google. Renaming, moving, or deleting a file breaks
  search rankings and backlinks. If content must move, keep the old URL as a
  redirect (not yet wired up — ask before assuming 301 support) rather than
  deleting it.
- Keep `<link rel="canonical">`, `og:*` meta tags, and any
  `application/ld+json` structured data accurate and present on every new
  page.
- `sitemap.xml` and `search-index.json` must be updated whenever a new page
  is added — don't let them drift out of sync.
- `robots.txt` should not be touched without explicit instruction.

## Git workflow
- `main` is the deployed branch. Treat it as production.
- Do all feature work on a `feature/<name>` branch, never commit directly to
  `main`.
- Tag a backup before any large or risky change
  (`backup/<description>-<date>`).
- Commit at each completed, working milestone — not mid-edit.
- Never force-push, never rewrite `main` history.

## Testing / verification before any commit
- Spot-check at least: one root page, one subfolder page (to catch relative
  path bugs), and any new page type, by reading the rendered HTML or via
  Playwright if a visual check is warranted.
- For a sitewide script-based edit (e.g. nav changes across all files),
  verify the count of changed files matches the expected total (currently
  356 HTML files) and diff a couple of samples at different folder depths.
- No automated test suite exists yet. If one is added, document the run
  command here.

## Deployment restrictions
- **Do not deploy.** This repo's connection to Vercel is not configured in
  this environment (no `.vercel/` project link, no Vercel CLI installed).
  Deployment is a separate, explicit, human-approved step — never assumed as
  part of a coding task.
- Do not install or configure Vercel CLI/plugin without being asked.
- Do not purchase or enable any paid service.

## Current initiative: CBSE Updates section
Adds a recurring, dated news section (`updates.html` + `updates/*.html`) so
the site has a reason to be re-crawled regularly, with internal links back
into chapter pages. Every claim in an update post must cite an official CBSE
source (cbse.gov.in or cbseacademic.nic.in) — no invented dates, circulars,
or syllabus changes.

**Standing rule (as of 2026-12-28): check for fresh CBSE news every session
that touches this repo, not just when asked.** The owner flagged that the
section had gone stale (last post 14 days old) while real CBSE circulars kept
coming out. From now on:
- At the start of any work session on this repo, search for recent CBSE
  circulars/news (web search, or cbseacademic.nic.in's circulars page
  directly) and check whether anything newsworthy has happened since the
  latest post in `updates/`.
- If something relevant turns up, verify it against the actual official
  circular PDF (cbseacademic.nic.in or cbse.gov.in), not just a news
  aggregator, before writing a post — aggregators get dates/numbers wrong.
- Add the post following the existing template in `updates/*.html`, add its
  card to `updates.html` (newest first), and update `sitemap.xml` +
  `search-index.json` in the same pass.
- Don't invent relevance — a circular about internal school admin (e.g.
  Classes I-X project submissions) is still fair content, but tag it
  accurately (e.g. "Class 10" only, not "Class 12") rather than overstating
  which audience it affects.
