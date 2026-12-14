# IGNITE Media

**Inspiring Enterprise. Empowering Futures.**

IGNITE Media is an independent, student-led digital publishing project for the Internet and Electronic Publishing course at Rongo University. Rongo University does not operate or endorse it.

- [Public website](https://s-altachi.github.io/ignite/)
- [Magazine archive](https://s-altachi.github.io/ignite/magazine.html)
- [Volume 1, Issue 1 reader](https://s-altachi.github.io/ignite/magazine-volume-1-issue-1.html)
- [Original magazine PDF](https://s-altachi.github.io/ignite/ignite-volume-1-issue-1.pdf)
- [Image sources and licences](https://s-altachi.github.io/ignite/credits.html)
- [RSS](https://s-altachi.github.io/ignite/rss.xml) and [sitemap](https://s-altachi.github.io/ignite/sitemap.xml)

## Architecture

Python 3.10+ and its standard library render the publication from Markdown stories, a source index, a photo credit index and issue manifests under `editorial/`. The published HTML is committed alongside the shared assets. Native browser JavaScript supplies search, filtering, theme switching, link copying and the magazine controls. GitHub Pages serves the site from `main` and the repository root. The `.nojekyll` marker preserves the generated output. Real static pages, including article and category URLs, each have their own metadata. Search and the reader work without a server API, analytics or third-party scripts.

For a local test at the same path as production, run `python3 build.py` from the checkout. Then serve its parent directory with `python3 -m http.server 8000` and open `http://localhost:8000/ignite/`. Use a checkout named `ignite` for this preview.

## Publish a story

1. Copy an existing `editorial/*.article.md` file and change its slug (the filename before `.article.md`).
2. Set `title`, `dek`, `category`, `kind`, ISO `date` and `sources`. `rank`, `image` and `byline` are optional. The Markdown body accepts paragraphs and second-level headings.
3. Use a real publication date and select the genre that describes the work. Source keys in `editorial/sources.json` must resolve to authoritative HTTPS URLs. For a photo, save a WebP at the repository root, add its alt text, photographer, original source and licence to `editorial/media.json`, and set `image` to its key.
4. Build with `python3 build.py`. Review the story, section, search result and RSS item. Commit the source, generated pages and new media together. Review Pages under **Actions** after the change reaches `main`.

The homepage intentionally has editor-curated lead and featured story slugs in `build.py`. The chronological archive and RSS update from the structured dates and optional same-day rank. For article removals, also remove their generated HTML explicitly. Do not recycle a published URL.

## Add a magazine issue

1. Clear reuse rights, check the cover details and preserve the original PDF unchanged. Save it at the repository root.
2. Render each original PDF page in order as WebP at roughly 1700 px wide, naming files with a stable prefix such as `issue-2-page-01.webp`. Render a separate small cover WebP. If using Poppler, render every page before converting to WebP.
3. Copy the existing `editorial/*.edition.json` manifest. Set the printed issue date, title, issue number, description, page count, PDF filename, cover filename and page filename prefix.
4. Rebuild. Test the first, middle and last page, direct PDF, keyboard navigation, mobile full-screen and download. Commit the manifest, previews, PDF and generated HTML together.

The reader loads page previews individually for mobile viewing. The original tagged PDF remains available for selectable text and native reading tools.

## Assessment and archive

This deployment is for academic assessment. Publishing the PDF in a public repository makes the file available through Git as well as Pages. To end public website access, use the repository’s Pages settings. Old Git commits and third-party copies can remain available after a deployment is taken down. The archive does not imply rights to third-party materials in the supplied magazine.

See [QA.md](QA.md) for release checks, editorial reference points and the magazine credit review.
