# Portfolio QA report

## Mobile engineering artwork · 3 December 2026

Chromium and WebKit each decoded one hero image at 390, 660 and 1440 CSS px. The 390 px phone at DPR 3 selected the 46,908-byte AVIF. A visual inspection of the 660 px layout confirmed that the interface layers and processor are both visible. The share card was regenerated with the same illustration.

## Earlier street illustration · 3 December 2026

This version showed a miniature street and an attendance kiosk inside a blue phone. The share card uses the same illustration. Chromium 148 and WebKit 26.4 each decoded exactly one hero image per fresh load at 390, 631, 660, 784 and 1440 CSS px. Both engines selected the 55,562-byte AVIF on a 390 px phone at DPR 3. Both hero actions fit in the phone’s first viewport, reduced motion kept the artwork opaque, and no tested layout overflowed horizontally. A separate forced-format check decoded the WebP fallback in each engine. The performance comparison and captures in the following entry describe the earlier artwork.

## Verification follow-up · 3 December 2026

**Chromium 148.0.7778.96 and WebKit 26.4 each passed 37 browser check groups with exit code 0.** Tested the local working tree on `7e7aea0` using Playwright 1.60.0. Each engine ran six axe-core 4.14.1 scans. All six returned zero violations in desktop light, desktop dark, actual dark with reduced motion, the open screenshot dialog, the open phone menu, and the mobile HTML résumé. The previous redesign entry's scan labeled dark with reduced motion had used the light theme. The updated runner asserts the rendered color and motion state before that scan.

The browser reports include UTC timestamps, engine versions, tested interactions, and SHA-256 hashes for the page, CSS, JS and suite. The tested homepage hash begins `84a637bb39fc`. [Chromium report](tests/evidence/2026-12-03-followup/chromium/results.json) · [WebKit report](tests/evidence/2026-12-03-followup/webkit/results.json)

### UI, keyboard and motion

| Check | Observed result |
| --- | --- |
| Phone and desktop layout | At 390 × 844 both hero actions fit above the 4:3 image. Visible standalone actions reached 44 × 44 px at 320, 390, 784 and 1440 px, including the open mobile menu. The first MyCo contribution starts 817 px below the work section on the phone and 819 px at 1440 × 900. Both fit within the specified distance. |
| Story reading order | All five stories stack below 900 px and pair text and artwork at 900 px. Checked 649, 650, 651, 784, 899, 900 and 901 px. Title, purpose and contribution precede the official image, caption and store link. Each original screenshot still opens. |
| Enlarged text and fragments | At 320 × 575 and 390 × 844 with a 32 px root font, following links to About, Expertise, the index, Lens and Contact focused each target and exposed meaningful content below the header. At 320 × 575, Expertise’s heading started at about 396 px in Chromium and 388 px in WebKit. The suite also checks native hash URLs, reload visibility and Back. |
| Keyboard and touch | Keyboard opening the compact menu focuses Work. Real Tab moves to About, Shift+Tab returns to Work, Enter follows it, and Escape restores focus to the trigger. All five project rows were activated by keyboard and emulated touch at 390 px. The dialog close button and Escape returned focus to the invoking screenshot. |
| Animation and theme | A delayed hero showed one 240 ms entrance after its image decoded. A failed image, manual pause and OS reduced motion produced no entrance. Toggling motion did not replay it. At the same width the arrow translated 3 px for a fine pointer and stayed still on touch. Section and project rules used 200 ms opacity cues with an immediate still state. The icon, button label, pressed state and theme color agreed for system and explicit themes. |
| Copy email | Controlled clipboard writes covered both out-of-order completions, rejection, retry and timeout. Only the newest result remained visible. The textarea fallback cleaned up and restored keyboard focus on success, denial and exception. Spoken announcements await human verification. |

### Recorded views

| Capture | Chromium | WebKit |
| --- | --- | --- |
| Desktop light · 1440 × 900 | [View](tests/evidence/2026-12-03-followup/chromium/desktop-light-home.png) | [View](tests/evidence/2026-12-03-followup/webkit/desktop-light-home.png) |
| Desktop dark · 1440 × 900 | [View](tests/evidence/2026-12-03-followup/chromium/desktop-dark-home.png) | [View](tests/evidence/2026-12-03-followup/webkit/desktop-dark-home.png) |
| Phone light · 390 × 844 | [View](tests/evidence/2026-12-03-followup/chromium/mobile-light-home.png) | [View](tests/evidence/2026-12-03-followup/webkit/mobile-light-home.png) |
| Phone dark · 390 × 844 | [View](tests/evidence/2026-12-03-followup/chromium/mobile-dark-home.png) | [View](tests/evidence/2026-12-03-followup/webkit/mobile-dark-home.png) |
| Tablet Lens story · 784 × 725 | [View](tests/evidence/2026-12-03-followup/chromium/tablet-lens.png) | [View](tests/evidence/2026-12-03-followup/webkit/tablet-lens.png) |
| Expertise at 200% · 320 × 575 | [View](tests/evidence/2026-12-03-followup/chromium/enlarged-expertise.png) | [View](tests/evidence/2026-12-03-followup/webkit/enlarged-expertise.png) |

### Cold mobile comparison

Compared the saved **pre-fix redesign** with the fixed working tree, alternating three loads of each on identical Python loopback servers. Each load used a new Chromium context with cache disabled, 390 × 844, DPR 3, touch, 4× CPU slowdown, 150 ms latency, 200,000 bytes/s down and 93,800 bytes/s up. Recorded image transfers after network idle, fonts ready and a further 1.2 seconds, before scrolling. [All six measurements and per-image bytes](tests/evidence/2026-12-03-followup/mobile-performance.json)

| Metric | Before fixes | After fixes |
| --- | ---: | ---: |
| LCP samples (ms) | 1060 / 1056 / 1060 | 1064 / 1064 / 1064 |
| Median LCP | 1.060 s | 1.064 s |
| Median CLS | 0.00050 | 0.00059 |
| Initial image transfer | 414,801 bytes | 180,137 bytes |
| Five index thumbnails | 256,168 bytes | 21,504 bytes |
| Hero requests per load | 1 | 1 |

Initial image transfer fell by **234,664 bytes (56.6%)**. The five 144 px candidates account for the full reduction. The remaining transfers were the hero (48,926 bytes), MyCo icon (12,967) and official screenshot (96,740). Both snapshots met the local targets of 2.5 s LCP and 0.10 CLS. Fresh DPR 1 contexts selected the five 48 px candidates. WebKit exposed response payloads of 3,580 bytes at DPR 1 and 20,004 at DPR 3. Its resource timing API reported zero transfer size for those thumbnails, so the transfer comparison above uses Chromium.

### Reproduce and interpret the checks

Use the pinned environment commands in the [upgrade plan](PORTFOLIO_UPGRADE_PLAN.md#verification). With the local server, configured Python and `AXE_PATH` ready, run:

```sh
PORTFOLIO_BROWSER=chromium python tests/browser_checks.py
PORTFOLIO_BROWSER=webkit python tests/browser_checks.py
# With the pre-fix redesign and candidate served on the indicated local ports:
python tests/mobile_performance.py http://127.0.0.1:49584/ http://127.0.0.1:49575/
```

The browser runner defaults to port 8000. Use `PORTFOLIO_URL` for another address and `PORTFOLIO_QA_DIR` to choose the engine-specific reports and screenshot root. The saved reports above came from port 49575. These measurements describe local browser and emulated mobile behavior.

**Pending manual checks.** Human VoiceOver announcement verification was deferred at the owner's request. Physical-device behavior remains unverified. Native Safari 27.2 WebDriver timed out creating an automation session. The OS keyboard UI mode was 0 and the Safari Tab-to-links preference had no explicit override. The native Safari run with full keyboard navigation enabled remains open. The separate Playwright WebKit keyboard test passed without forcing focus onto the first menu link in the test.

## Portfolio redesign · 3 December 2026

Implemented the redesigned light/dark system, name-led hero, five-row project index, contribution-first case studies, responsive official screenshots, updated share card and tagged résumé export. This release replaces the 3D scroll gallery with direct links and keeps the static, no-build GitHub Pages setup.

Chromium 148 and WebKit 26.4 each passed **29 browser check groups** using Playwright 1.60, including **five axe-core 4.14.1 scans per engine with zero reported violations**. The suite covers 320–1920 px layouts, short landscape, keyboard and touch project links, mobile menu and direct project links, 200% text size, reduced motion, both themes and live system preferences, all five screenshot dialogs, image failure recovery, storage denial, clipboard success/failure, JavaScript-disabled access, résumé printing and the tagged PDF download. Main-page browser runs had no uncaught JavaScript errors or missing local resources.

The first MyCo contribution appeared 797 px below the work section at 1440 px and 785 px below it on a 390 px phone. The final local Chromium run recorded LCP 88 ms, CLS 0.00014, and 911,733 transfer bytes for local images loaded during that page run. Those timing and byte counts are local lab results from the Python development server, not production or field measurements.

Regenerated and inspected the 1200 × 630 PNG share card. The résumé PDF is one tagged A4 page and retains selectable contact, experience, projects, and links. A human screen-reader session and production deployment were not part of this verification.

## Redesigned portfolio · 30 November 2026

Chromium and WebKit each passed 20 local check groups, including four axe scans. Animation checks cover the 3D gallery at a 784px pane width, smooth in-page navigation, and scroll-driven gallery covers at tablet and phone sizes. A high-density phone check verifies that the hero, gallery, and case studies select smaller WebP assets. The suite covers scroll-driven gallery depth, keyboard navigation, all five screenshot dialogs, image-load recovery, theme and motion preferences, shared project links, and the résumé download. It also checks viewport widths from 320px to 1920px, 200% text sizing, and the gallery with JavaScript disabled.

Firefox’s Playwright browser failed to start on this Mac. Run the [browser checks](tests/browser_checks.py) against the local server to reproduce the completed checks.

## Earlier portfolio · 4 November 2026

Validated 4 November 2026 against the local working tree in Chromium 155. The checks below were completed locally before publication. Deployment status is separate from these local validation results. Machine-readable results are in [tests/qa-results.json](tests/qa-results.json).

## Delivered

- Charcoal/indigo visual system and persistent light/dark themes; local system typography, technology logos and original interface illustration.
- Complete hero, five published product stories, about, eight skill categories, leadership journey, open-source explorer, engineering highlights and contact sections.
- Confirmed email, GitHub links and downloadable one-page tagged profile PDF. No invented career dates, employers, credentials, testimonials, metrics or per-product technology assignments.
- Genuine existing Google Play image URLs, screenshot dialogs and explicit image fallbacks. Personal contributions are separated from publisher ownership.
- Search, technology/language filters, sorting, curated original work first and opt-in forks. Local JSON snapshot, bounded public refresh, timeouts, and safe handling of API text and URLs.
- Sticky navigation, keyboard/mobile interactions, section reveals, motion controls, reduced-motion support, progress indicator and back-to-top control.
- Canonical/OG/Twitter metadata, sharing image, Person structured data, favicon, sitemap, robots.txt and static GitHub Pages compatibility.

## Browser regression: passed

All 14 check groups completed using `tests/browser_checks.py`, including four axe scans:

- All sections, five products, eight skills and five leadership practice areas render.
- Repository search, no-results state, reset, Android/Flutter/Kotlin/experiment filters, language filters, fork separation and alphabetical sorting.
- Every in-page fragment resolves; original public section and product anchors remain. PDF CTAs return a real PDF; email CTAs use the supplied address. New-tab links include `noopener`.
- Screenshot dialog opens, Escape closes it, focus returns to the initiating link, and original artwork remains linked.
- Theme switching, updated accessible labels and preference persistence across reload.
- Every section inspected at 320, 360, 390, 768, 1024, 1440 and 1920px widths. No document horizontal overflow. Mobile navigation opens, closes via Escape and closes after selecting a section.
- Reduced-motion behavior, pause/resume and live changes to the system motion preference.
- All products, selected repositories and mobile navigation remain usable without JavaScript.
- Valid SEO/structured data and no local HTTP errors or uncaught JavaScript exceptions.
- Controlled successful public API response renders safely; unsafe URLs are rejected and HTML in descriptions is treated as text. This is an integration fixture, not a claim of live API access.

Accessibility scans found **zero automated violations** against WCAG 2 A/AA, WCAG 2.1 A/AA and axe best-practice rules in desktop dark, desktop light, mobile light with navigation open, and mobile dark states. Manual keyboard focus was exercised. These checks do not establish complete WCAG conformance or replace screen-reader/real-device testing.

Fixed during QA: visible-label/accessible-name mismatches, the back-to-top landmark placement, and narrow-phone overflow from decorative orbits.

## Lighthouse lab results

Lighthouse 13.6.0, default mobile and desktop presets, local Python HTTP server:

| Metric | Mobile | Desktop |
| --- | ---: | ---: |
| Performance | 100 | 100 |
| Accessibility | 100 | 100 |
| Best practices | 96 | 96 |
| SEO | 100 | 100 |
| First contentful paint | 1.2 s | 0.3 s |
| Largest contentful paint | 1.2 s | 0.3 s |
| Total blocking time | 10 ms | 0 ms |
| Cumulative layout shift | 0 | 0 |

These are local lab measurements with remote image/API requests blocked. They do not measure production image payloads, real-user Core Web Vitals or INP. Best practices is 96 because the browser logs failed remote resource requests. JavaScript exception checks passed independently. Local serving also lacks production compression/cache headers; GitHub Pages behavior remains to be measured after deployment.

## Assets and external links

- All six selected repositories passed actual read-only `git ls-remote` checks: `imdbkt`, `news_app_newsapi_io`, `galleryImagePicker`, `flutter_ai_scrapper`, `CountryCodePickerProject`, `SeasonalGreeting`.
- Local technology SVGs were fetched from Devicon and its license is included. Local profile, styles, scripts, SVG symbols, sharing image and JSON requests passed.
- The profile PDF is a single A4 page; the final export uses tagged output. Its editable HTML source remains available.
- The optimizer produced a valid 600 × 315 WebP from the 1200 × 630 local sharing PNG in a conversion check; invalid image data was rejected.
- **Remote Google Play artwork caching could not complete.** The environment proxy denies `play-lh.googleusercontent.com` with HTTP 403. The cache tool's failure path leaves references and files unchanged. Original artwork URLs remain on the page; labeled fallbacks replace broken-image displays.
- **Live API availability is unverified.** `api.github.com` is denied by the proxy; the saved collection and error state were tested.
- **Store/public-site reachability is unverified.** Actual requests to all five Play Store pages, the publisher catalogue and the public portfolio returned proxy tunnel HTTP 403. This is a policy denial, not evidence that those URLs are broken.

## Remaining actions

1. Apply the saved environment network settings for `play-lh.googleusercontent.com`, `api.github.com`, `play.google.com` and `ajitkumarmaurya.github.io`. Existing allowed domains were preserved. Saving the draft did not apply it; environment publication is separate from website deployment.
2. Run `python3 tools/cache_artwork.py` with access enabled, then recheck all real images, live API behavior, store links and Lighthouse with the actual assets. Real Google Play image optimization and successful live refresh remain outstanding.
3. Supply a verified LinkedIn URL if it should be added. None was guessed. The supplied email and public GitHub profile provide working contact links now.
4. Review the generated professional profile and deploy through the repository's GitHub Pages workflow when desired. Verify the resulting deployment independently of these local checks.
