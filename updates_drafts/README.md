# Draft update posts (not live)

Files in this folder are automation-generated drafts, not published pages.
They are not linked from updates.html, sitemap.xml, or search-index.json,
and are not reachable from the live site.

Workflow:
1. The scheduled CBSE-updates check drops a draft .html here plus a
   one-line entry in DRAFTS_LOG.md whenever it finds a genuinely new,
   student-relevant circular not in automation/cbse_updates_seen.json.
2. The site owner reviews the draft (accuracy, citation, tone).
3. On approval, the draft is moved into updates/, linked from updates.html,
   and sitemap.xml / search-index.json are updated — as a normal
   feature-branch change, per CLAUDE.md. Nothing here goes live by itself.
