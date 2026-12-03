# Ajit Kumar Maurya’s portfolio redesign

**Start here.** Make it easy to answer three questions on a phone or laptop. Who is Ajit? What did he personally contribute to a shipped product? How can I see his work or contact him? Use his name as the headline, show five directly selectable projects, and put his contribution beside the official app artwork. Keep the responsive images, keyboard navigation, motion preferences, and static GitHub Pages delivery that already work.

This is an implementation brief. The **Review** section records observations from 3 December 2026 at commit `7e7aea0`. The design values, sketches, and acceptance targets below are proposals. For a first work session, follow **Step 0**, then give the implementing AI one numbered step at a time.

**Implementation and follow-up, 3 December 2026.** The [verification follow-up](PORTFOLIO_VERIFICATION_FOLLOWUP.md) fixes are implemented. The latest [QA results](QA.md) include desktop and mobile captures, motion checks, cold mobile measurements, and outstanding native Safari and human VoiceOver verification. Use the numbered steps as the implementation record and the Miro handoff as the optional board outline.

[Review](#review) · [Content sources](#source-map-and-content-rules) · [Visual specification](#visual-specification) · [Miro handoff](#miro-handoff) · [Implementation steps](#implementation-steps) · [Verification](#verification) · [AI prompt](#prompt-for-the-implementing-ai)

## Review

The public homepage, its versioned stylesheet, and its JavaScript returned the same bytes as the checkout. I inspected local renders at 1440 × 900, 784 × 725, and 390 × 844, including both themes, project details, and contact. The following measurements are from local Chromium with default text size, motion enabled, a fine pointer on desktop, and touch on the phone. Distances are document coordinates, measured before following a shortcut. [Public portfolio](https://ajitkumarmaurya.github.io/)

| Priority | What a visitor encounters | Change and success measure |
| --- | --- | --- |
| 1 | The hero gives the largest type to “Mobile work. Built to last.” Ajit’s full name appears in the smaller introduction. The light theme blends dark campaign art into the paper with a wide gray gradient. See `.hero-copy`, `.hero-visual::after`. | Give the name the H1, place the role beside it, and give the art its own bounded image area. At 390 × 844 the name, role, Android/Flutter context, and both hero actions should be visible together at first paint. |
| 1 | The desktop gallery has a 1,608 px scroll track. At phone width the five full-width covers take 1,134 px. MyCo’s first “My contribution” starts **2,468 px** below the top of `#apps` on desktop and **2,054 px** below it on the phone. “Skip to case studies” works, but a visitor reading straight down sees five covers before the first contribution. | Use five compact project links in normal flow. Bring the top of the first contribution to within **one viewport height** of `#apps` at both reference sizes. Each name must also link directly to its own story. |
| 1 | In four compact stories the media comes first in the DOM. On a phone, Lens MyCo opens with a framed screenshot on top of the same cover just seen in the gallery. The project title and contribution follow the image. | Put title, product purpose, and contribution first in reading order. Display the official screenshot uncropped on a quiet surface. A shared `#panel-lens` link should show the name and contribution before scrolling at 390 × 844. |
| 2 | About, Now, and Expertise repeat leadership language. The six source-code cards also repeat “Original work,” and several repeat the language above and below the description. | Give each section a distinct job. Keep factual detail once at the point where it helps a decision. Use name, purpose, and one language field per repository. |
| 2 | On a forced clipboard rejection, the button still said “Copy email.” The error went into a visually clipped 1 × 1 px live region. A sighted user gets no failure explanation beside the action. | Give success and failure visible text in the same polite status region. The email address must stay selectable and usable as a mail link. |

**Working baseline.** The existing suite passed 20 check groups in Chromium and 20 in WebKit, including four axe scans per engine with axe-core 4.14.1. It exercised all five artwork dialogs, direct links, focus return, copy success, both themes, motion, responsive image selection, enlarged text, and JavaScript disabled. The PDF metadata reports one tagged A4 page and the share PNG measures 1200 × 630. This review did not measure production performance, run Firefox, or observe users. The Lighthouse numbers and repository explorer in the *earlier portfolio* section of [QA.md](QA.md) describe a different version.

## Source map and content rules

| Open first | What it establishes |
| --- | --- |
| [index.html](index.html) | Published copy, exact anchors, navigation, all five product articles, six repository links, contact, metadata, and native dialog. This HTML renders the portfolio content. |
| [assets/styles.css](assets/styles.css) | Theme tokens, local fonts, responsive and container queries, sticky-header offsets, focus, gallery geometry, and reduced-motion rules. |
| [assets/app.js](assets/app.js) | Menu, preferences, image error handling, dialog, scroll tracking, 3D transforms, reveals, and clipboard feedback. Many selectors are read on startup. Change a selector and its callers together. |
| [assets/products.json](assets/products.json) and [README.md](README.md) | Product keys, store URLs, publishers, artwork provenance, and owner-supplied profile facts. Gallery WebPs are editorial illustrations. Files in `assets/screenshots/` show official store artwork. |
| [resume.html](resume.html) and [assets/social-card.html](assets/social-card.html) | Editable résumé, project deep links, and share-image composition. Their delivered outputs are [the PDF](assets/ajit-kumar-maurya-profile.pdf) and [the PNG](assets/social-card.png). |
| [tests/browser_checks.py](tests/browser_checks.py), [QA.md](QA.md), [tools/generate_exports.py](tools/generate_exports.py) | Executable behavior, dated test history, and export process. The export script currently assumes port 8000 and `/usr/bin/chromium`. |

**Facts to carry forward.** Use “Ajit Kumar Maurya,” “Senior Software Developer & Technical Lead,” “7+ years,” “Ahmedabad, India,” the existing GitHub profile, and **`ajitmauray@gmail.com`** exactly as supplied. Keep “7+” until the owner updates it. Keep Flutter as a profile-level skill. The five product articles substantiate Android work. Preserve the distinction between implementing, contributing with a team, leading delivery, and exploring AI workflows.

| Key and existing destination | Evidence a reader should find there | Publisher recorded in the manifest |
| --- | --- | --- |
| `myco` → `#panel-myco` · MyCo HRMS | Core Android implementation and backend integration across attendance, leave, and reporting with the team | Communities Heritage Limited (CHL Group) |
| `lens` → `#panel-lens` · Lens MyCo | Face-attendance capture on phones/tablets and synchronization with MyCo | Communities Heritage Limited (CHL Group) |
| `society` → `#panel-society` · Smart Society | Android resident workflows and API integration for visitors, directories, events, and maintenance | Communities Heritage Limited (CHL Group) |
| `fincasys` → `#panel-fincasys` · Fincasys | Android resident modules, maintenance collections, and security workflow integrations | Fincasys Heritage Private Limited |
| `association` → `#panel-association` · My Association | Member-facing Android directories, circulars, polls, and communication | Communities Heritage Limited (CHL Group) |

Copy story text from its existing article and cross-check the store URL by key. Use the existing accessible descriptions of the actual screenshots. Employment dates, client names beyond the supplied attribution, performance improvements, download counts, credentials, availability, and a LinkedIn URL require owner evidence. If a fact is missing, omit that claim and record what evidence would resolve it. A Miro sticky, a generated image, and an old test report cannot establish a career fact.

**Navigation contract.** Keep `#top`, `#main`, `#apps`, `#project-gallery`, `#case-studies`, the five `#panel-*` IDs above, `#about`, `#now`, `#skills`, `#work`, `#repositories`, and `#contact`. In this repository **Work in the main menu links to `#apps`; Open source links to `#work`**. Preserve unique IDs, the existing heading/label associations, native fragments, and focusable section/article targets. Keep all six existing repository destinations, including the exact spelling `flutter_ai_scrapper`. [assets/repositories.json](assets/repositories.json) is a historical snapshot. The six displayed entries come from HTML.

## Visual specification

Use a typeset project index as the visual reference. Let the full name anchor the page, use blue ink for actions, and keep the green reflection in the existing phone photograph. On desktop, place that photograph in a distinct rectangular plate with an edge aligned to the text grid. On mobile, put the actions above the image. Use a thin rule and generous space between sections. Reserve filled surfaces for the hero image, the screenshot well, and the contact panel. This gives the real app screens their own visual weight.

| Role | Light | Dark | Implementation detail |
| --- | --- | --- | --- |
| Page / surface | `#F7F5F0` / `#FFFFFF` | `#13191E` / `#1D252C` | Apply to the canvas and actual surfaces. Rework the full-lime About block and dark gallery overrides. |
| Primary / secondary text | `#19232B` / `#505C65` | `#E9EEF1` / `#AAB6BF` | Map to existing `--ink`, `--muted`. Secondary text against the canvas calculates to 6.30:1 light and 8.56:1 dark. |
| Action / text on filled action | `#264DA1` / `#FFFFFF` | `#AEC7FF` / `#13191E` | Use for the primary CTA, text links, and focus. Filled pairs calculate to 7.90:1 and 10.47:1. |
| Decorative rule / control boundary | `#D7DCD9` / `#7C878E` | `#364149` / `#74838D` | Use the stronger boundary where recognizing the control depends on its outline. |

- **Typography.** Reuse the bundled Bricolage Grotesque for identity, headings, and body text. Use the bundled italic Instrument Serif for one short editorial phrase if it helps the composition. Start the H1 at `clamp(2.75rem, 6.5vw, 6rem)` with line-height 1.02, H2 at `clamp(1.85rem, 3.6vw, 3.25rem)`, story titles at 1.5–2rem, body at 1–1.125rem/1.55, and labels at 0.875rem. Keep paragraphs around 45–65 characters wide. Allow the name and actions to wrap at word boundaries.
- **Layout.** Cap the content at 76rem. Use 16 px minimum gutters, 24 px from 650 px, and 40 px from 1024 px. Use a 4/8/12/16/24/32/48/64/96 px spacing scale, expressed in rem. Use 48 px between major mobile sections and 80 px on desktop as starting values. Give actionable controls a 44 × 44 CSS px target or larger. Use a 2 px focus outline with 3 px clearance on a solid contrasting background.
- **Hero.** At 1024 px and wider, use a 7:5 text/image split. Show role, full-name H1, one sentence drawn from the existing introduction, `View projects` → `#apps`, and `Download résumé` → existing PDF. Present years and location once in a compact fact line. At 650–1023 px use two columns only if both fit comfortably. Below 650 px stack copy, actions, then the cropped 4:3 decorative image. Keep text outside the photograph in both themes.
- **Work.** Build one five-row index with a small cover, project name, domain, and direction cue. Allow the domain to wrap under the name. Use a single anchor per row. The first detailed article is MyCo; give it a text column and a larger official screenshot. The other four use the same reading order at a smaller scale. At 900 px and above, pair text and image. Below that, show title → purpose → contribution → evidence image and links in a single column. Display the entire official screen with `object-fit: contain` and its actual aspect ratio.
- **Lower page.** About covers background and location. Now covers delivery responsibilities and current AI work. Expertise uses the real grouped skills in a definition list. Open source uses six aligned entries with an external link, a one-sentence purpose, and language. The contact panel exposes an email link, Copy email, GitHub, and PDF. Keep the readable HTML résumé available via a labeled link. Align text to the same left edge as the project stories.

### Motion and interaction details

Use motion to show where an action went. Start from visible HTML in its final layout. Most interactions need only CSS. Use the existing preference handling and native dialog. “Still” below means a stored manual pause **or** an active OS reduced-motion preference.

| Trigger | Normal behavior | Still, touch, or failure behavior |
| --- | --- | --- |
| Hero loads | Text and actions render immediately. Fade the decorative image from 0.85 to 1 over 240 ms once after it is available. | Full opacity immediately in still mode. The name and actions work with image loading blocked. |
| Project row hover or keyboard focus | Change the rule to the action color and underline the name in 140 ms. On a fine pointer, the arrow may move 3 px in the inline direction. Keep the native focus indicator visible immediately. | On touch, a single tap follows the link. In still mode, underline and border change immediately. The focused row never changes dimensions. |
| Follow a project or section | Native hash navigation, header offset, and target focus. Use a 200 ms fade of a decorative target rule to identify the destination. | Instant final rule in still mode. Direct address-bar visits, reload, Back, and Skip to content land immediately. |
| Open or close screenshot | Native `showModal()`; fade the surface in for 160 ms. Escape, close button, and backdrop dismissal restore focus to the invoking link. Close immediately. | Instant open/close in still mode. Raw image link works without JS. On load failure, display the existing error and allow the next valid screenshot to open normally. |
| Change motion or theme | Keep `portfolio-motion` and `portfolio-theme` storage keys and accepted values. Manual pause persists on reload. OS reduce takes precedence and live changes take effect. Theme switches immediately. | In reduced motion show the disabled “Reduced motion” state. A blocked storage API still permits current-page interaction. |
| Copy email | Show “Copied” and announce success once. Reset the label after the existing 2.2 s. | On rejection, show “Copy failed. Select the email address below.” Keep the mail link and keyboard focus. Clear obsolete success state/timers on each attempt. |

Use `cubic-bezier(.2,.7,.2,1)` for entrances and ease-out for feedback. Animate opacity and transforms on decorative elements only. Remove the camera motion, scroll-linked cover/hero movement, and group entrance delays as their replacements land. The active nav link and useful back-to-top action can continue using the existing scheduled scroll update.

## Miro handoff

This is a reproducible board specification. The Markdown contains all implementation decisions, so an engineer can follow it with or without a board. If assembling it in Miro, name the board **Ajit Maurya · Portfolio redesign**. Add the six frames below with the Frame tool, number them in the listed order, and place them in two rows of three. Use rectangles for screens, labeled arrows between shapes for actions, and text-labeled notes for evidence, proposed changes, and open questions. Use frame links for navigation. [Miro frames](https://help.miro.com/hc/en-us/articles/360018261813-Frames) · [Connection lines](https://help.miro.com/hc/en-us/articles/360017730733-Connection-lines) · [Object and frame links](https://help.miro.com/hc/en-us/articles/360017572354-Internal-and-external-linking)

| Frame | Place on the board | Handoff check |
| --- | --- | --- |
| 01 · Current site | Desktop 1440 × 900 and phone 390 × 844 captures of hero, work index, Lens story, and contact from Step 0. Label viewport, theme, commit, and “Observed.” Pin the measured distances next to their screens. | Every review issue above points to a screen or to a file and selector. |
| 02 · Visitor paths | Draw three rows of shapes. Hiring path: Home → Download résumé → PDF. Engineer path: View projects → Lens MyCo → contribution → screenshot → Escape → invoking link. Contact path: Let’s talk → Copy email → success or failure → visible address. Label each arrow with the actual action. | Include `#apps` vs `#work`, the direct-entry case `/#panel-lens`, and the no-JS route to the original image. |
| 03 · Desktop and phone | Draw 1440 px and 390 px home canvases at the same scale. Stack header, identity, project index, flagship, four compact stories, About, Now, Expertise, Open source, Contact, and footer. Next to each, enlarge one story and mark DOM/focus order. | Show real project names, the new CTA destinations, one wrapping title, and the first contribution location. Annotate breakpoint behavior from the visual spec. |
| 04 · Components and themes | Two columns for light and dark. Draw header/menu trigger, project row, story, primary/secondary action, focus outline, dialog, and email status. Add token names and dimensions beside each sample. | Include default, hover, keyboard focus, menu open, disabled motion, failed screenshot, and denied clipboard. Each state has a text label. |
| 05 · Motion | Draw before/after pairs for hero image, project row, fragment target, and dialog. Under each write trigger, property, duration, and still behavior from the motion table. | Each pair has one keyboard or touch equivalent. Every final state is readable on its own. |
| 06 · Build and QA | One card per numbered step below, with columns Ready, In progress, Verify, Done. Include the dependency, file, selector, acceptance check, and evidence location on each card. Add a separate “Needs evidence” area for content questions. | Move a card to Done only with a checked outcome. Use a real frame link or capture filename when available. |

Example sticky to copy: **Observed · Work discovery** — “At 390 × 844, `#apps` to `#panel-myco .contribution` measures 2,054 px at `7e7aea0`. Step 3 shortens the index. Step 4 passes when the same measurement is ≤844 px.” Example open question: **Needs evidence · Product outcome** — “No owner-supplied outcome metric for Lens MyCo. Use the documented synchronization contribution.”

## Implementation steps

Work in order. Complete the stated check before taking the next step. Use repository-relative paths below from the project root. Keep a small diff per step so a failed experiment can be undone without touching unrelated work.

### Step 0 — Capture the baseline

1. Run `git status --short` and `git rev-parse --short HEAD`. Note pre-existing edits. If the commit differs from this review, locate the named selectors with `rg -n` and remeasure the affected claims.
2. Serve the checkout and run the commands under **Verification**. Save before screenshots outside the repository, e.g. `before-390x844-dark-work.png`. Capture the states in Miro frame 01, plus open menu, dialog, and reduced motion. Wait for fonts/images to settle.
3. At 1440 × 900 and 390 × 844 measure the work-to-contribution distance with the console expression below. Record browser, viewport, pointer, theme, motion, commit, and result. Inspect any baseline failure before changing the matching component.

```js
Math.round(
  document.querySelector('#panel-myco .contribution').getBoundingClientRect().top -
  document.querySelector('#apps').getBoundingClientRect().top
)
```

**Done when** the old site can be reproduced, its measured outcomes are recorded, and each future assertion has a baseline or a clearly labeled new target.

### Step 1 — Establish both themes and the layout grid

1. In `assets/styles.css`, change the semantic colors, type scale, `.wrap`, section spacing, buttons, and focus style. Search for `--lime`, `--stage`, literal colors, and theme-specific gradients. Map each use by its job. Audit `.about-section`, `.brand-mark`, selection, dialog backdrop, and links on filled surfaces.
2. In the head of `index.html` and in `syncTheme()` in `assets/app.js`, set first visit to the system color preference. An explicit stored light/dark choice wins. Replace the hard-coded dark theme on `<html>` with an early resolver. Let CSS honor the system when the attribute is absent, and synchronise `meta[name="theme-color"]` and the toggle’s name/state. In the browser suite explicitly request dark for the existing dark-to-light test, then add a fresh light-system context and a storage-denied context.
3. Check the header, primary/secondary actions, body copy, focus ring, and a full story in both themes. Recalculate contrast for text, controls, and focus indicators on their rendered backgrounds.

**Done when** the chosen theme survives reload, first paint matches the resolved preference, and both themes pass the text/interaction checks under **Verification**.

### Step 2 — Rebuild the hero and entry navigation

1. In `index.html` replace the text in `#hero-title` with the full name. Use the existing role and revise the introduction to avoid repeating the name. Sample copy supported by the current page: “I build Android and Flutter products and lead the teams that deliver them.” Reuse the existing PDF and work hrefs.
2. In `assets/styles.css` implement the hero layout above. Keep `.hero-visual img`, the responsive `picture`, intrinsic dimensions, high fetch priority, and decorative empty alt. Update `sizes` to match the new slot. If the high-DPR hero candidate changes, adapt its test here and inspect `currentSrc` and the network response. Remove the hero parallax write in `updateScroll()` and its matching CSS. Give the display type room to wrap at 320 px and at 200% text size.
3. Retain the sticky header, skip link, current-section indicator, native navigation, and menu button with `aria-controls`/`aria-expanded`. When the menu closes via Escape, return focus to its trigger. Selecting a section should focus the target below the header. Keep navigable links available without JS.

**Done when** the 390 px first-viewport target passes, the two hero links work by keyboard, and neither theme places text over a busy image.

### Step 3 — Replace the animated gallery with the project index

1. In `#project-gallery`, keep the five `.gallery-card` anchors in their current order and preserve their hashes. Use the existing small covers as thumbnails and current category text as the domain. Keep the motion button, the jump to `#case-studies`, and the return link. Update gallery instructions and the return link’s visible name to match “Project index.”
2. In `assets/styles.css`, replace the sticky stage, absolute card positions, gradients, and meter with normal-flow rows. Start with a 48 × 36 px thumbnail, flexible text, and a small arrow. Use roughly 56–64 px row heights at default text size and allow growth. Remove the meter markup, scroll hints, and transform variables when consumers are gone.
3. In `assets/app.js`, remove `cameraSlots`, gallery geometry/media gating, `updateGallery()`, and its pointer handlers and call sites. Simplify `syncMotion()` to apply the OS/manual state and button feedback. Preserve the separate header measurement, hash navigation, active section, progress, and back-to-top behavior. Remove assignments to deleted elements in the same change.
4. Update the gallery-specific tests in the same step using the migration table below. Leave the existing case-study image tests in place until Step 4 changes that markup.

**Done when** all five links can be seen in normal flow and activated with a single tap or Enter, including at 784 × 725 with a fine pointer. No pointer or scroll handler repositions rows. All five original hashes open the correct articles with JS on and off.

### Step 4 — Put the contribution and evidence together

1. Edit `.product-flagship` first. Order the existing project title, purpose, contribution, official image and its caption, and store action. Place the attribution close to the evidence. Keep the white-label explanation and publisher catalogue link. Give the existing `.contribution` enough visual contrast to be read as body content.
2. Apply the same reading order to the other four articles. Move `.compact-body` content before the media in the DOM. Reuse each project’s exact icon, `*-screen.jpg`, `data-image`, `data-caption`, `data-alt`, raw-image href, and store link. Separate thumbnails used in the index from official screens used as evidence. Retire repeated `.product-cover` backgrounds and their obsolete `picture` sources in the stories.
3. Keep one native `.image-dialog`. Test all five, then block `myco-screen.jpg`, open the failed image, close, and open Lens. Use a visible text affordance such as “Enlarge screenshot” in the existing link, with an accessible name identifying the project. Keep the project title, story, and store link usable if artwork fails.
4. Replace the high-density test that expects the old repeated case cover with checks for the selected index thumbnail and the correct decoded official story image. Retain the test for smaller hero sources. Remeasure the Step 0 expression after both layouts are in place.

**Done when** the measured distance is ≤900 px at 1440 × 900 and ≤844 px at 390 × 844 with default text size. Direct phone entry at `/#panel-lens` exposes its contribution above the fold. Enlarged text can extend these distances and must remain fully readable.

### Step 5 — Simplify the supporting sections and contact

1. In `#about`, `#now`, and `#skills`, keep the existing section IDs and semantic headings. Use About for Ajit’s background, Now for current delivery and applied AI, and Expertise for tools and disciplines. Consolidate repeated text while preserving the specific responsibilities and the scope of each technical claim.
2. In `#repositories .repo-grid`, keep the six linked articles and existing slugs/destinations. Give the project purpose the space currently taken by repeated metadata. Retain a language label; use the existing framework name where it conveys additional meaning. Keep the all-repositories link.
3. In `#contact`, use the existing mailto address as the primary action, display the selectable address, and keep Copy email adjacent. Expose `#copy-status` visually and keep its polite live announcement. Reserve space for one wrapped status without clipping at larger text sizes. In the copy handler reset previous timers and visual state before retrying. Keep the GitHub/PDF actions and add a quiet `resume.html` link.

**Done when** an engineer can find a repository, a recruiter can read or download the résumé, and a visitor can recover from denied clipboard access on a phone. Reproduce success, repeated click, then denial and retry. Check for stale “Copied” messages.

### Step 6 — Finish motion and keyboard details

1. Apply the motion table in CSS. Replace the current 700 ms `arrive` sequence and delay ladder. Remove obsolete `[data-reveal]` hooks and their observer if no remaining effect uses them. The first frame must contain fully readable text and actionable links.
2. In `assets/app.js`, keep one source of truth for effective motion. Ensure both `[data-motion="off"]` and `prefers-reduced-motion: reduce` suppress decorative transitions. Keep instant skip-link/direct-entry navigation. Update the old smooth-scroll test to verify the new fragment/focus and target-rule behavior.
3. Exercise Tab, Shift+Tab, Enter, Escape, pointer, and touch. Open the dialog from each story, check focus containment, then restore focus on close. Verify manual pause → reload → change OS preference → resume, including changing the OS setting while the page is open.

**Done when** every interaction has a still and keyboard path, a visible focus indicator, and equivalent access to the destination or feedback.

### Step 7 — Align the résumé, share card, and metadata

1. In `resume.html`, carry across the new identity hierarchy and accent in screen styles. Keep the existing A4 print layout, selectable text, résumé links, and fact-checked content. In `assets/social-card.html`, use the full-name headline, role, and bounded image composition. Inspect at both 1200 × 630 and thumbnail size.
2. For exports, run the site on port 8000. `tools/generate_exports.py` currently hard-codes a Linux Chromium path. Support the installed Playwright Chromium via `p.chromium.launch()` and allow an explicit executable path for existing system-Chromium users. Wait for `document.fonts.ready` on both pages and for the share image to decode before capture. From Terminal B in the setup below run `"$QA_DIR/venv/bin/python" tools/generate_exports.py`.
3. Visually inspect the regenerated PNG and PDF. Confirm PDF title, links, one A4 page, and tagging with a PDF inspector. Check OG title, description, image dimensions and alt, Twitter card, canonical, Person JSON-LD, and contact values against the final page. Refresh the existing asset query strings where bytes changed. Keep the current public URLs and print/download behavior.

**Done when** the real downloadable PDF and share PNG open from the server and display the reviewed design. Both binary exports should be inspected before recording the result.

### Step 8 — Verify the change and hand it off

Run the matrix below. Compare before/after at identical viewport, motion, and theme settings. Record actual test groups, axe version, browser, commit, measurements, and remaining untested cases in a new dated entry in `QA.md` during implementation. Update `README.md` where its description of the 3D gallery or development commands has become stale. Hand off the reviewable diff and a list of completed checks. Publication is a separate owner action.

## Verification

Run from the repository root. The site itself has no build step. These commands reproduce the browser-test environment in a temporary directory on macOS/Linux. For an existing suitable environment, use its Python and axe paths.

```sh
# Terminal A
python3 -m http.server 8000 --bind 127.0.0.1
```

```sh
# Terminal B
QA_DIR="$(mktemp -d)"
python3 -m venv "$QA_DIR/venv"
"$QA_DIR/venv/bin/python" -m pip install 'playwright==1.60.0'
"$QA_DIR/venv/bin/python" -m playwright install chromium webkit
npm install --prefix "$QA_DIR" --ignore-scripts --no-audit --no-fund axe-core@4.14.1
export AXE_PATH="$QA_DIR/node_modules/axe-core/axe.min.js"
export PORTFOLIO_URL=http://127.0.0.1:8000
PORTFOLIO_BROWSER=chromium "$QA_DIR/venv/bin/python" tests/browser_checks.py
PORTFOLIO_BROWSER=webkit "$QA_DIR/venv/bin/python" tests/browser_checks.py
```

The runner writes `results.json`, `performance.json` and captures under `/tmp/portfolio-qa/chromium/` or `/tmp/portfolio-qa/webkit/`. Save each baseline report before running the changed site. Confirm the exit status and timestamp. If an engine or axe is unavailable, log that specific gap. A manual smoke test can still establish the outcomes it actually exercises.

### Migrate tests alongside the behavior

| Existing assumption in `tests/browser_checks.py` | Replacement assertion |
| --- | --- |
| Exact root class string `js gallery-motion`, sticky stage, `set_gallery_position()`, camera geometry, and `01 / 05` counter | Check that JS enhancement is present by class membership. At 1440, 784, and a short wide viewport, all five row bounds are distinct, vertically ordered, and individually clickable. Scrolling moves the index with the page. Verify each destination and focus. |
| Pause/resume switches sticky positioning, and touch scroll changes a cover transform | Toggle pause and reload. Assert stored/effective preference, correct text/pressed state, OS override, and no decorative translation in still mode. Touch taps directly. Keep pointer and touch cases even at the same viewport width. |
| Back-to-gallery link name, animated intermediate scroll frames, `.gallery-toolbar` visibility | Assert the new return label, `#project-gallery` URL and focus, and visibility below the sticky header. Verify Back returns to the previous fragment. |
| High-DPR case cover reuses the gallery image; exact old hero candidate | Check that the index chooses a suitable small local thumbnail, the hero uses an appropriate local candidate for the new slot/DPR, and each story requests its own official screenshot. Validate decoded pixels via `naturalWidth > 0`. Check transfer size separately. |
| Happy-path clipboard only, default theme assumed dark | Add denied-clipboard and retry checks for **visible** status and accessible announcement. Set `color_scheme` explicitly in theme-specific tests, then exercise system first visit, saved override, and storage denial. |

Keep the existing checks for seven main sections, unique/resolvable fragments, five stories, six repositories, both themes, valid PDF bytes, safe external link attributes, all dialogs including failure recovery, mobile menu, direct focus, 200% text, and JS-off access. Update individual selectors where changed. A removed feature needs a replacement behavior assertion in the same diff.

### Final acceptance matrix

| Area | Pass condition and evidence |
| --- | --- |
| Viewports | Inspect 320, 390, 650, 784, 900, 1024, 1440, and 1920 CSS px widths. Check a short landscape viewport and both sides of any changed breakpoint. Capture 390 × 844 and 1440 × 900 in both themes. At 200% text size all content and actions wrap without document-level horizontal scroll, clipping, or focus hidden by the header. |
| Usability | From the hero, find a named product in two link activations. From a shared product hash, read the contribution and open the real screenshot. From contact, use mailto or copy the exact supplied address. Perform the three Miro paths with keyboard and touch. Record any blocked action. |
| Accessibility | Check heading order, dialog naming, focus return, menu state, skip link, and announced copy success/failure. Use 4.5:1 for ordinary text, 3:1 for large text and meaningful control boundaries, and the project’s 44 px target size. Run axe in both themes and check an open dialog manually with a screen reader. Record automated and manual results separately. [WCAG 2.2](https://www.w3.org/TR/WCAG22/) |
| Resilience | With JS disabled, section links, five project links, six repo entries, five raw screenshots, mailto, HTML résumé, and PDF work. With images blocked, names, contributions, store links, and contact remain legible. With storage denied, theme/motion still work during the visit. |
| Performance | On the baseline and final commit, use the same browser, mobile lab preset, cold cache, and server. Record median LCP and CLS across three runs and actual image transfer sizes. Proposed targets: LCP ≤2.5 s, CLS ≤0.10, no new runtime dependency, and no extra above-the-fold image download from serving multiple hero candidates. Investigate regressions against the new baseline. Field INP or production speed requires separate measurements. |
| Delivery | No new console errors or local asset 4xx responses. Check five store hrefs against the manifest, six GitHub hrefs against the reviewed HTML, every public anchor, the PDF signature and print result, and the 1200 × 630 share PNG. Record remote URLs that could not be independently reached as unverified. |

## Prompt for the implementing AI

```text
Implement Step [number] from PORTFOLIO_UPGRADE_PLAN.md at the repository root.
Read its dependencies, the source map, and only the relevant design or motion rows.
First report the current commit, existing uncommitted files, and the exact selectors
or functions you found. Use the existing HTML as the authority for portfolio copy.
Make the smallest complete change that satisfies this step. Preserve public hashes,
store URLs, contact spelling, accessibility behavior, and other people's edits.
When source and plan disagree, inspect the current caller and its tests.
For an unsupported factual claim, omit it and name the evidence needed.
Run the step's acceptance check and applicable existing browser checks.
Report files changed, commands actually run, observed results, and untested items.
If a check fails, isolate the cause and correct the step before calling it done.
End with the next numbered step and any real dependency it still has.
```
