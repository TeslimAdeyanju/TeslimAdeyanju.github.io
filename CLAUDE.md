# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Teslim Adeyanju's personal portfolio site: static HTML/CSS/vanilla JS with no build step, framework or package manager. GitHub Pages deploys it from `main` to a custom domain (see `CNAME`: adeyanjuteslim.co.uk).

## Commands

There is no build, lint, or test tooling. To preview, serve the directory statically (the project pages fetch READMEs over the network, so use a server, not `file://`):

```bash
python3 -m http.server 8000
```

`.vscode/launch.json` attaches VS Code's debugger to Chrome on port 9222.

## Pages

- `index.html`: the main single-page site. Sections are linked by in-page anchors (`#hero`, `#skills`, …). The homepage section order is hero → About (`#about`) → Tools (`#skills`) → Projects → Experience → Certifications (`#certifications`) → Education → Contact (certifications first on purpose: they carry more weight for finance/data roles) (`#connect`); the nav mirrors it, except that Education has no menu link: the Certifications link covers both sections and the scrollspy keeps it active while Education is in view.
  - The hero (`.hero.hero-net`, `hn-*` classes) is centred, white in light mode and slate in dark mode. It uses the `--hn-font` stack: `'Avenir Next', Avenir, 'Nunito Sans'`. Avenir Next ships with Apple devices, and Nunito Sans loads from Google Fonts as the fallback elsewhere. It is transparent, so the site-wide network background shows behind it (see below).
  - Tools (`#skills`) is an open 3 × 2 grid of `tl-col` columns (no boxes): hairline, category title in its accent colour (`tk-<category>` sets `--tk`), tools as a two-column dotted list.
  - Projects uses the original `.proj-*` / `.ptag` card markup (featured FDA card, numbered cards). There is no filter and no "View all on GitHub" header button; the user removed it on purpose.
  - About (`ab-*`), Experience and Education (shared animated `xp-*` timeline) and Certifications (`cr-*`) use the "Homepage sections" CSS block. Its `--sx-*` tokens are redefined for dark mode.
  - Certifications is deliberately curated: 4 large badge cards in a 2×2 grid (ACA, PL-300, DP-900, SQL Analytics on Databricks) plus an "Additional certifications" text line (DataCamp SQL, HackerRank SQL Advanced, Databricks AI/BI) and a "Currently pursuing" line. Lesser credentials (AAT, the other Databricks accreditations, DataCamp, HackerRank, SuperDataScience) were removed on purpose; don't re-add them. Official badge images go in `assets/img/badges/`. The `.cr-card .cr-badge` selector is needed because the older `.badge-*` rules later in the file would otherwise shrink the badges.
  - Experience and Education share the `xp-*` timeline. `script.js` ("Timeline animation") toggles `.is-drawn` on each `.xp-timeline` and `.is-visible` on each `.xp-item` as they scroll into view; the line draws, entries slide in, dots pop and cards fade up. Reduced-motion users get the final state with no animation. The older `.timeline-*` and `.ed-*` styles are no longer used on the homepage.
- `about.html`, `blog.html`: standalone top-level pages. `study-notes.html` is only a redirect stub to `blog.html#notes`.
  - The homepage Projects grid ends with a full-width `.proj-more` card (kicker, title, skill tags in the same plain `|` separated style as the other project cards, and the GitHub pill `.gh-pill` reading "Explore my other GitHub work"; everything in it is centred, as the user asked) that links to `portfolio.html`; it is the last child of `.proj-grid`, not a separate banner.
  - The Study Notes tab on `blog.html` (`#bl-notes`, URL hash `#notes`) holds what used to be the Study Notes page: the eight journals in three groups (`.ap-group`, `.ap-card`, `.ap-soon` for journals not started), the Notion study notes library box (`.notes-inline`, placed after Machine Learning and AI) and the podcast library band (`.pod-band`). Facts come from each repository README or folder layout, so keep them accurate.
- `portfolio.html`: the Portfolio landing page, linked from the homepage Projects section (it replaced the old collapsible table; `all-projects.html` is only a redirect stub to it). It lists every public GitHub project that is not a featured card on the homepage. Cards are plain HTML. The first group is "Flagship Projects" (NHS Financial Analytics, Superstore Sales and Profit Prediction, NHS Waiting List Analytics), kept on purpose even though NHS Financial Analytics is also a homepage card; the other groups are by skill (Power BI, Python and finance, SQL, machine learning, AI). A sticky "Contents" bar (`.ap-toc`) of anchor links jumps to each section, and a small inline script highlights the section in view; sections are separated by a fading divider. Each card has a header row (title on the left, the GitHub pill on the right, in `.ap-card-hd`), a short overview taken from the repository README or code (the old `.ap-facts` bullets are no longer used), and tags shown as plain coloured text separated by `|`; keep them accurate to what the repo actually contains and flag early stage work honestly. Empty repositories are left out. To add a project, add one `.ap-card` inside the right `.ap-group`, then update that group's number in the contents bar and the group's `data-layout` on `.ap-grid` (`f` one card, `h` two or four, `t` multiple of three, `t1` remainder one, `t2` remainder two); the layout value makes the last row of cards stretch to fill the width. A project sits in one group only; it goes under SQL when SQL is a core part of it (MySQL models or analytical queries), not when SQLite is just a small store. Study and learning repositories are left out on purpose.
- `coreinsight.html`: only a redirect stub to coreinsightadvisory.co.uk, Teslim's consultancy. The user asked for this on 25 December 2026 instead of a separate page, so don't rebuild one here. The homepage About me text, the About page and the "Get to know me" column of the About dropdown link straight to the CoreInsight website in a new tab. It is deliberately not a top-level menu item.
- `projects/*.html`: one case-study page per featured project. Each `.html` has a sibling `.md`, which is a committed snapshot of that project repo's README. No page references the `.md` files. The live page fetches the README at runtime (see below).
- `mymotivationjournal/privacy.html`: the privacy policy for a mobile app. It is fully self-contained: it has inline `<style>`, does not use `styles.css`, and has no GA, theme or nav. Leave it out of site-wide changes.
- `sitemap.xml` lists every public page with a `lastmod`. When you add a page, add it here too, and update `lastmod` when a page changes meaningfully.

## Shared behavior is duplicated per page

Only `index.html` loads `assets/js/script.js`. It covers the sticky header shadow, mobile hamburger menu, theme toggle, count-up stats via `IntersectionObserver`, and the typed role line. **Every other site page (about, blog, study-notes, all `projects/*.html`) has its own inline `<script>` at the bottom.** That script duplicates the header-scroll, mobile-menu and theme-toggle logic, including the inline sun/moon SVGs. The count-up and typing effects belong to the index page only and exist only in `script.js`. To change shared behavior, update `script.js` **and** the inline script in each page.

One piece of shared behaviour lives in its own file: `assets/js/nav-menu.js`, loaded by all 13 pages after `network-bg.js`. It watches the `.active` class that each page's own script toggles on `#nav-links`, then keeps `aria-expanded` and the ☰/✕ icon in step, and closes the mobile menu on an outside tap, Escape, scrolling more than 40px, or widening past 920px. The menu is 4 items (About, Projects, Blog, Contact). The hamburger shows at 920px and below (the full menu tightens between 921 and 1100px).

The same file sends two Google Analytics events from every page: `cv_download` (any link to `Teslim_Adeyanju_Resume.pdf`) and `contact_click` (email and LinkedIn profile links, with `contact_method` set to `email` or `linkedin`). If the CV file or the LinkedIn address changes, update the patterns there.

The `<head>` is duplicated in the same way. Every site page inlines:

- GA4 tracking (`G-4DHPYHV2EH`)
- the GDPR cookie banner (it stores acceptance in `localStorage['gdpr-consent']`)
- an anti-flash theme script that runs before the CSS loads

Keep these consistent across all pages. Pages in `projects/` reference assets with `../` paths.

## Theming

CSS custom properties in `:root` (`assets/css/styles.css`) define the light theme. Dark overrides live under `[data-theme="dark"] …` selectors throughout the stylesheet. Each page sets `data-theme="light"` on `<html>` by default (light/white is the default theme). The anti-flash script then applies the stored choice from `localStorage.getItem('theme')`.

## Project pages: live README rendering

Each `projects/*.html` contains a `<div class="readme-content" data-readme-repo="Owner/Repo" data-readme-branch="main" data-readme-autoload>`. The page loads `marked` (v12.0.2 from cdnjs) and `assets/js/readme-loader.js`. On `DOMContentLoaded`, the loader:

1. fetches `raw.githubusercontent.com/<repo>/<branch>/README.md`
2. strips the leading H1, since the page hero already shows the title
3. rewrites relative image URLs to raw URLs and relative link URLs to GitHub blob URLs
4. renders the result with `marked` and assigns slug IDs to headings
5. on failure, shows a "View it on GitHub" fallback

When a project repo is renamed or moved to another owner, update `data-readme-repo` and any GitHub links on that page. The `.md` snapshot doesn't have to be updated.

## Navigation

All site pages share the same menu: the dropdowns first (About, Projects, Blog), then the plain link (Contact). Tools, Experience, Certifications and Education live inside the About dropdown, which has two columns: "Get to know me" (About me, My full story, a "View resume" link to the CV PDF in a new tab, and last "My consulting", which opens the CoreInsight website) and "Skills & experience" (Tools, Education, Certifications, Experience). The user chose the split, the "My consulting" label and this order. The hero has no button, only a scroll down arrow.
- About, Projects and Blog are dropdowns: a `<div class="nav-item">` holding a `button.nav-top` (chevron, `aria-expanded`) and a full width `.nav-panel` with `.nav-col` columns (heading `.nav-col-hd` with an orange underline, then links). Click opens a panel, click again, outside or Escape closes it. On phones (920px and below) the panels become an accordion in the hamburger menu. The behaviour lives in `assets/js/nav-menu.js`, the styles in the "Nav dropdowns" block of `styles.css`.
- The panel contents are the same on every page except for link prefixes (`../` inside `projects/` and `blog/`, `#hash` only for the index page's own sections). The current page's link gets `aria-current="page"` and its dropdown button `.is-current`. When a new project or blog post is added, add it to the Projects or Blog panel on every page.
- On `index.html`, the "Nav scrollspy" in `script.js` adds `.is-active` to the link for the section in view (and to the dropdown button that contains it).
- The Blog panel's "Latest post" column lists only the 6 newest posts (newest first, same on every page). When adding a post, add it at the top and drop the oldest so the list stays at 6.
- The user asked for these dropdowns explicitly. Do not otherwise change the menu unless asked.

## Site-wide network background

`assets/js/network-bg.js` is loaded by **every** site page; `mymotivationjournal/privacy.html` is the exception. It injects a fixed, full-window `<canvas id="site-network">` at `z-index: -1` that draws drifting, linked dots which reach toward the mouse. Colours come from the `--net-*` custom properties in `styles.css`, which have light and dark variants.
- It only shows through transparent or translucent backgrounds, which is why `.section-alt`, `.about-section-alt` and the hero use translucent or transparent backgrounds. Don't give full-width sections opaque backgrounds, or the effect disappears there. Cards stay opaque.
- The animation starts about 1.2s after load. A continuous `requestAnimationFrame` loop from the first frame freezes CSS animations and transitions in headless Chrome screenshots. For screenshots, use `--force-prefers-reduced-motion`; in that mode the canvas draws once and stays static.
- When adding a new page, include `<script src="assets/js/network-bg.js"></script>` before `</body>`, with a `../` prefix for pages in `projects/`.

## CSS conventions

All styles are in `assets/css/styles.css`, grouped into sections with `/* ── Section Name ── */` comment banners (Nav, Hero, Responsive, Theme toggle, Dark theme overrides, About page, Live README, etc.). Follow this convention when you add styles.
- All section headings use one size, `--h2-size`, defined in `:root`. This covers homepage `.s-title` and inner-page `.content-block h2`. Change that token rather than setting per-section sizes.
- Phone-specific fixes live at the end of the file ("Mobile refinements" and "Mobile usability" blocks), so they win over earlier responsive rules. Keep tap targets ≥ ~40px and small labels ≥ 12px on phones; re-check at 360, 390 and 430px widths for horizontal overflow before shipping.

## Blog posts

Posts live in `blog/<slug>.html` and are written from Notion notes. Always start from `blog/_template.html` (the leading underscore keeps it out of the published site). Fill the `%%PLACEHOLDERS%%` (title, description, slug, date, two tags, subtitle) and replace the example body with the post. The body uses plain tags (`h2`, `h3`, `p`, `ul`, `ol`, `pre>code`, `table`, `figure`) plus optional blocks: `.post-summary`, `.callout.tip|note|warning`, `ol.steps`, `.post-takeaways`. Numbered lists always use ordinary numbers in the text colour and size, never large numbers in coloured circles (his request, 30 December 2026). `assets/js/blog-post.js` adds the table of contents (`<div data-toc>`, shown with three or more h2 sections), read time and the LinkedIn, Facebook and copy link buttons. Styles are the "Blog posts: standard article template" block in `styles.css` (article column 860px wide, narrower on phones).
- `blog.html` is a card grid with subject tabs (`power-bi`, `sql`, `python`, `finance`; the Study Notes tab shows the journals, Notion library and podcast band inline). Every new post needs a `.bl-card` in `#bl-grid` (copy an existing one, set `data-cat` to the subject, `bl-cover-<subject>` to match, and point `.bl-pic` at `<slug>-card.png`, add the date in `.bl-date`, link `blog/<slug>.html` in the same tab) and a `sitemap.xml` entry. A new subject needs a pill, a cover colour and an `<symbol id="art-...">` in the SVG block at the top of the page.
- Each `.bl-card` ends with a "Read the full post" pill (`.bl-arrow`) so readers know to click. It also carries a `<ul class="bl-points">` of two or three short key points (taken from the post's takeaways) shown in the list view. All of Teslim's writing is justified on all screen sizes (CSS block "Blog key points and justified writing"); LinkedIn cannot justify text. The exception is table cells in posts, which are left aligned with no hyphens (CSS block "Blog tables: readable columns", his request, 2 January 2027), because justified text breaks up in narrow columns.
- The homepage has a "Latest from the blog" section (`#blog-latest`, `.bs-*` classes, between Projects and Experience, not in the menu). An inline script at the bottom of `index.html` reads the first three `.bl-card`s of `blog.html` and fills it, so a new post appears there automatically once its card is at the top of `#bl-grid`; the three rows in the HTML are only a fallback. The contact links row (`.social-line`) and the hero icons also link to the blog.
- Every post has its own picture, showing that post's idea (the user asked for this on 24 December 2026 to replace the one image per subject). Draw `tools/blog-image/art/<slug>.svg` (viewBox `0 0 560 470`, flat shapes, colours only through `var(--ink)`, `var(--ac)`, `var(--mid)`, `var(--paper)`; few or no words) and run `python3 tools/blog-image/make_post_images.py <slug>` from the repo root (needs Python Playwright with Chromium, and Pillow). It reads the title and `data-subject` from the post and writes `assets/img/blog/<slug>.png` (share image: title plus drawing, used by `og:image` and `twitter:image`) and `<slug>-card.png` (drawing only, used as `<img class="bl-pic">` in the card's `.bl-cover`). Subject colours are set in the script. Give each drawing one clear idea, different from the other posts, and look at the result before committing. The `category-<subject>.png` images and `make_category_images.py` are only a fallback. Do not use podcast cover artwork.
- Each post also has TikTok picture slides (added 25 December 2026). Write the slide text in `tools/social-slides/text/<slug>.json` (six slides at most, as he asked on 2 January 2027; X takes only the first 4; slide 1 carries the title of the post and gives something useful straight away, such as the checks to run, never abstract statements, as he asked the same day; all about the one key point of the post, mainly written information: a summary of the action points and plan of the post in flowing sentences, with `points` or bullets only where a list is clearly needed (also his request that day), and at most one small drawing in the set where it explains the fact; facts from the notes and no podcast details, written as direct information, with the last slide and the end of the caption holding back one open question that the post on the website really answers, so people want to click, and the caption mixing curiosity with fact all the way through (each question answered by a real fact, except the last), the first headline (and the first line of the caption, and the LinkedIn headline) must be a clear hook that names the reader's problem in plain words and makes sense on its own, never bare figures such as "20 to 30", the last one sending readers to the website with two `points`: "Read More:" with the blog post title under it, then "On my blog" with "Tap the link in my profile." (always say it is on the blog; the address is a clickable link in the TikTok profile; nothing on a slide can be tapped); the look is the one he chose from a screenshot on 2 January 2027, which replaced the centred and justified slides: warm textured paper, a small "#1." above a centred bold heading that is not too big, plain black text aligned to the left, all in Nunito Sans (the free stand-in for Avenir, which he asked for and which is a commercial font), and a thin line at the foot with the website address in italics on the left (no name or job title) and the slide count, such as (03/08), on the right; the script does all of this, and the title and last slides carry no "#" number) and run `python3 tools/social-slides/make_slides.py <slug>` from the repo root. It writes 1080 x 1920 JPG files to `assets/img/social/<slug>/`. No page links to them; they are in the repository so that Buffer can fetch them by public link once the post is live. Slides must be detailed notes that people can act on, not headlines (his request, 2 January 2027): what to do, the exact words to ask or write, a finished example and a check at the end, told as a short summary. `ai-can-see-your-variance-not-the-reason.json` is the model. Extra drawings for slides go in `tools/blog-image/art/<slug>-<name>.svg`.
- Every post ends with a `.post-next` block (between the article and the share row): one matching case study from `projects/`, one sentence on why it fits, and a link to `about.html`. Fill `%%CASE_SLUG%%` (file name in `projects/` without `.html`), `%%CASE_TITLE%%` and `%%CASE_WHY%%` in the template. Choose the project that shows the post's idea in practice, and check the sentence against that project's current README, not the `.md` snapshot. A draft made before this block existed needs it added before it is published.
- Every post must show Teslim as a finance analyst, financial data analyst, finance business partner and management accountant (his request, 28 December 2026): lead with a finance case, such as month end, variance, forecast or budget, and tell the data or AI topic from there.
- Copy Notion text as written, fix to UK spelling, no dashes in prose, spell out abbreviations. Screenshots go in `assets/img/blog/`.

## Page endings

Every page closes with the homepage contact block (`<section id="connect" class="section connect-end">`, the `.social-grid` cards and the `.footer`), copied from `index.html`; on project pages the case study pager (`project-page.js`) is inserted just above it. Keep the copies in step with the homepage (CV link needs a `../` prefix inside `projects/`).

## Cache busting

Every page links `styles.css` and the shared scripts with a `?v=YYYYMMDDx` suffix. Bump it on all pages whenever those files change, or visitors may see a stale stylesheet.

## Assets

`assets/img/` holds images and `assets/files/` holds the downloadable CV PDF. There is no image optimization pipeline, so assets are committed as-is (e.g. `photo.JPG`).
