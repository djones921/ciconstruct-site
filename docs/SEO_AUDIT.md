# SEO audit, ciconstruct.com

Audited 2026-12-23 against the archived site on branch `archive/v1.0.0-pre-seo`.

## Findings, in priority order

| # | Finding | Impact | Effort | Status |
| --- | --- | --- | --- | --- |
| 1 | All six capabilities shared one page. No page could rank for a single service. | High | Medium | Fixed: 8 service pages |
| 2 | No sector pages for pharmaceutical, biotech or industrial buyers | High | Medium | Fixed: 3 market pages |
| 3 | No location signal beyond the city name in the footer | High | Medium | Fixed: service-area hub, Clayton and Raleigh pages, towns on home page |
| 4 | No articles, so no way to rank for informational searches | High | Medium | Fixed: 3 launch articles |
| 5 | Projects were cards on one page with no page of their own | Medium | Low | Fixed: 6 project pages. They are short until real photos and details arrive |
| 6 | Home title was 96 characters and most descriptions were outside 140 to 160 | Medium | Low | Fixed and enforced by the build |
| 7 | Structured data on the home page only, one type, staff e-mail inside it | Medium | Low | Fixed: one linked graph on every page, e-mail removed |
| 8 | No breadcrumbs, no in-body links between related pages | Medium | Low | Fixed |
| 9 | No FAQ content | Medium | Low | Fixed: FAQ page plus FAQs on 13 pages |
| 10 | Phone, hours, license number, Business Profile and LinkedIn links absent | High | Owner | Open: needs facts from Drew |
| 11 | No project photographs. Every project shows a drawn placeholder | High | Owner | Open: needs photos |
| 12 | Security headers (HSTS, frame options) cannot be set on GitHub Pages | Low | Owner | Open: set in Cloudflare, see action plan |
| 13 | Stylesheet and script could be served stale after a deploy | Low | Low | Fixed: content-hashed asset addresses |
| 14 | Small label text in sage on white failed contrast (2.6 to 1) | Low | Low | Fixed: brand slate on light surfaces, sage kept on dark |

## Already right, do not regress

- Static HTML, no trackers, no third-party scripts, self-hosted font
- Strict Content-Security-Policy with no inline script or style
- Brand palette and logo files from the logo package
- Contact form with honeypot, success and failure states
- Client names never published
- Lighthouse on the rebuilt site: performance 99 to 100, accessibility 100 expected after finding 14, best practices 100, SEO 100

## Not done, and why

- Design-build page: the company offers design-assist, not design-build. A page would claim a service that is not sold.
- Town pages for Holly Springs, Durham and RTP, Sanford and Wilson: the playbook allows these only where real projects exist. All published projects are in Clayton.
- Map embed on the contact page: needs the Business Profile link, and the Content-Security-Policy would have to allow Google frames.
- IndexNow: deferred until the site is live.
