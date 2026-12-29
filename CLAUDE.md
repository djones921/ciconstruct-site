# ciconstruct.com — how this site is built and edited (through Claude)

Public website of Cameron Industrial Construction (formerly StratX Industrial Construction), Raleigh NC.
Static HTML on GitHub Pages at the apex `ciconstruct.com` (DNS on Cloudflare, HTTPS enforced). No framework,
no third-party scripts, no trackers.

## Where things live
- `content/*.yml` and `content/projects/*.yml`: every word on the site, the project list, the people, the stats.
  **Edit these, not the HTML.** The HTML files at the root are generated.
- `tools/build.py`: renders the pages from `content/`. Run `python3 tools/build.py` (needs `pyyaml`). Layout and
  page structure live here; colours and type in `assets/site.css`; the menu, current-page marker and the contact
  form in `assets/site.js`.
- `.github/workflows/pages.yml`: on every push to `main`, rebuilds from `content/`, writes `assets/config.js`
  from the repository variables `SUPABASE_URL` and `SUPABASE_ANON_KEY` (public values), and deploys. Edits appear
  on the live site within about two minutes.
- `assets/img/uploads/`: photos. Project photos: landscape, at least 1280 px wide; people: square.

## Brand
Palette from the logo package: sage `#88A180`, slate `#546D83` on light / `#6F88A0` on dark, ink `#101820`,
black `#050505`, white. Type: Montserrat (self-hosted in `assets/fonts`). Logo files in `assets/img`.
Tone: short, concrete, uppercase headlines; no exclamation marks; client names are never published.

## Rules
- Do not publish the project platform's address, the AP/AR mailboxes, or staff e-mail addresses on the site
  (Drew, 2026-12-10). The contact form is the only way in; it posts to the platform's `submit_contact` function.
- Keep the Content-Security-Policy meta as is: no inline styles or scripts, no external script or style hosts.
- Every change goes through a commit on `main`; the deploy is automatic. Check the Actions tab if the site does
  not update, and re-run the workflow once before investigating (GitHub's artifact store occasionally hiccups).
- The contact form backend lives in the `stratx-platform` repository (migration 0049, `engine/contact.py`,
  Admin → Website inquiries); changes to what happens after submit belong there.

## Editing
Changes are made through Claude: Claude Code on this repository (any collaborator with a Claude account), or the
Website assistant on the project platform's Admin page once built. There is no form editor by decision (Drew,
2026-12-10).

## For Claude
Read `content/site.yml` first for names, addresses and shared blocks. After editing content, run the build, open
the changed page in a browser (Playwright) at desktop and phone widths, and check nothing overflows or overlaps.

## Taking the site down and putting it back

`status` in `content/site.yml`: `live` builds the full site; `offline` makes every page the neutral holding page in
`tools/build.py` (logo, one sentence from `offline_message`, no links or e-mail, `noindex`, robots Disallow). Change the
value, run the build, commit; the Pages workflow deploys it. Taken offline 2026-12-15 at Drew's request. Put back live 2026-12-29 at Drew's request.

## Private preview while offline

While `status: offline`, the repository secret `PREVIEW_PASSWORD` (set by Drew, never in the repo or chat) turns on a
private preview: the build encrypts each real page into `assets/preview/*.bin` (AES-256-GCM, PBKDF2-SHA256) and the
holding page loads `assets/gate.js`. Five quick clicks on the logo show a password box; the pages are decrypted in the
browser for that tab. No secret, or `status: live`, and none of it is built. The committed HTML is always the plain
holding page; the gated copy exists only in the deployed build. Images under `assets/img` are not encrypted, and this
repository's `content/` is as private as the repository itself. To test locally: `PREVIEW_PASSWORD=... python3 tools/build.py`
(needs `cryptography`), then rebuild without it before committing.

## SEO program (2026-12-23)

- Pages live in folders with a trailing slash (`/capabilities/cleanroom-construction/`). Content: `content/services`, `content/markets`,
  `content/areas`, `content/insights`, `content/projects`, plus `faq.yml`, `areas.yml`, `insights.yml`, `subcontractors.yml`.
- To add a service, market, town or article: copy a file in the matching folder, change the words, run the build. The page, footer link,
  sitemap entry, llms.txt line and structured data follow from the file.
- The build stops on: title over 60 characters, description outside 140 to 160, more or fewer than one h1, an em dash, placeholder text,
  or a schema `@id` that is not defined. Fix the content, do not loosen the check.
- Facts not yet confirmed (phone, hours, license, geo, profiles) are empty keys in `content/site.yml`. Never invent them. Do not add a town
  page without a real project there, and do not claim design-build.
- `SITE_STATUS=live python3 tools/build.py` builds the real pages for testing while `status: offline` stays set. Rebuild without it before committing.
- `content_date` in `content/site.yml` stamps the sitemap; change it when content changes. Plans and results are in `docs/`.
