ARAGONA 2023 - dedicated branch package

Preview locally: open site-src/archive/aragona-2023/index.html.

From a clean clone of stecac/stecac.github.io:
  git switch main
  git pull --ff-only
  git switch -c media/aragona-2023
Copy this package's site-src/archive folder and apply_aragona.py into the repository root (preserve existing files).
  python apply_aragona.py
  python scripts/build.py
Review dist/media/aragona-2023/index.html and the home page.
  git add site-src/archive/aragona-2023 site-src/content/media.json scripts/build.py
  git commit -m "Add bilingual Aragona editorial archive"
  git push -u origin media/aragona-2023

The existing workflow only automatically runs for main and redesign-2027; use a local build or run the workflow manually for the new branch if available. Do not merge until satisfied. The source scan is unmodified; the portrait is optimized for the web. No PDF. Confirm reproduction permission before public distribution.
