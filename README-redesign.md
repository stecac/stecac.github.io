# Oxford Noir / 2027 academic website

This is the production source based on the approved Editorial V13. It does not deploy until explicitly enabled. The initial copy is for January 2027 (Postdoctoral Associate); review the role before publication. The PDF is the supplied 6 December CV; no public last-updated field is shown.

## Install on the existing repository

1. Create a branch `redesign-2027` from `main` in GitHub (or GitHub Desktop). Keep the existing website and all legacy files untouched for now.
2. Copy the **contents** of this package (including hidden `.pages.yml` and `.github/workflows/academic-site.yml`) into the repository on that branch. Commit and push. Do not overwrite unrelated workflow files. The new sources live under `site-src/`; the old root index stays untouched during development.
3. In Pages CMS select `stecac/stecac.github.io`, branch `redesign-2027`. Open the new sections, edit a test entry, save, then verify the GitHub commit and the Actions build. The CMS configuration follows the documented JSON file and media fields; the hosted editor still needs this integration test.
4. In GitHub Actions open **Academic website**. The workflow generates a preview artifact, even on the redesign branch. The existing secret `OPENALEX_API_KEY` is read at build time, never exposed to visitors. The daily schedule will run once the workflow is on the default branch. Check the first successful sync against the CV; if OpenAlex is unavailable, the last cached data is retained. The initial fallback has five records, not the full bibliography.
5. For launch, first verify that existing redirects, domain and other workflows are compatible. Merge only when ready. Set Settings > Pages > Source to GitHub Actions, then Settings > Secrets and variables > Actions > Variables: `ENABLE_ACADEMIC_SITE_DEPLOY` = `true`. Run the workflow on `main`. Do not enable before the January appointment starts unless the copy is updated accordingly. The workflow deploys only the new single-page `dist/` site. Old URLs need a redirect inventory before cutover. Existing workflows should not compete with this one.
6. Cloudflare Web Analytics: create a site for `stefanocacciatore.org` at Cloudflare Web Analytics and enter only the public beacon site token in Pages CMS > Site settings & SEO. Analytics is disabled when the field is empty. For Google Search Console, add the domain and verify ownership using DNS or the optional HTML verification field; submit `/sitemap.xml`. No tracking is active out of the box.

## Edit in Pages CMS

- Hero: name (two lines), role, affiliation, lead, institutional profile and the original headshot (also used as downloadable speaker headshot).
- About: paragraph list.
- Research: heading, intro and reorderable list of research areas, questions and keywords.
- Selected publications: up to three entries, journal/repository, year, type, DOI or preprint, optional full text/code/materials. Profiles and OpenAlex exclusions are editable. The feed is independent and automatic.
- Recognition: list of awards.
- On stage: add an event, date, location, role and optional original photograph, alt text and link. Entries sort by date and photographs show in the gallery; image copies are optimized at build time.
- Speaker resources & CV: edit short biography, select or upload a replacement PDF. All CV links point to the selected file. No last-updated label.
- Recent updates: title, date, short description, optional URL and thumbnail, Featured toggle. If more than three are flagged, the three newest flagged items are pinned; the first five include pinned news. All other entries are available in the expandable archive.
- Collaborate: text, email address and contact button label, LinkedIn, optional GitHub profile (hidden when blank), collaboration topics.
- Site settings & SEO: logo, brand, navigation, copyright, SEO title/description, OG image, institution, job title and keywords.

## Build locally

```sh
python3 -m pip install -r requirements.txt
python3 scripts/build.py
python3 -m http.server 8000 --directory dist
```

Open `http://localhost:8000/`. The bundled standalone HTML preview is a separate convenience artifact; the website sources above are authoritative. Do not commit `dist/` or any API key.

## Notes

- The production source preserves the V13 typography, colors and responsive structure. The Open Graph image is 1200 x 630, generated from the original portrait, name and website address. The headshot itself is unchanged.
- No public OpenAlex profile link is necessary. The optional GitHub link and extra publication links are hidden unless populated.
- Live CMS login/save, OpenAlex API and GitHub Actions deployment require testing in the repository. The local build and responsive preview were tested independently; external fonts were unavailable and fallback fonts were used.
