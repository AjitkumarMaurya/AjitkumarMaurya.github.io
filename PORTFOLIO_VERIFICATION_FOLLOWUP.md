# Portfolio redesign verification and remaining fixes

Audited 3 December 2026. Apply this checklist to the redesign already in the working tree. Start with the navigation and clipboard fixes. The five project stories, public destinations, direct project index, résumé, and basic motion controls work.

**Implementation update, 3 December 2026.** The fixes and regression checks below have landed in the working tree. The [latest QA entry](QA.md#verification-follow-up--3-december-2026) contains the measured results, captures and remaining manual checks. The observations below describe the pre-fix audit.

## What was tested

The comparison baseline was Git commit `7e7aea0`. The candidate was the uncommitted working tree based on that commit. The SHA-256 prefixes of the candidate were `74a7607aaa06` for `index.html`, `e429ab6c8c2e` for `assets/styles.css`, `983032807d4c` for `assets/app.js`, and `4b78a67ffc88` for `tests/browser_checks.py`. Run `git status --short` and `shasum -a 256 index.html assets/styles.css assets/app.js tests/browser_checks.py` before applying these instructions. If the files have changed, reproduce each issue first.

| Check | Result for this working tree |
| --- | --- |
| Repository browser suite | Playwright 1.60.0 ran 29 passing groups in Chromium 148 and 29 in WebKit 26.4 against a loopback server. Both ran axe-core 4.14.1, with zero reported violations in five scans each. See item 7 for a mislabeled scan. Independent scans of actual dark + reduced motion and of the HTML résumé also returned zero violations in each engine. |
| Work discovery | At 1440 × 900 the first contribution begins 797 px below the work section. At 390 × 844 it begins 785 px below. Both meet the one-viewport target. On the phone the name, role, introduction, and both hero actions fit at first load. The direct Lens link exposes its title and contribution. |
| Visitor paths | In both engines, résumé download returned PDF bytes, all five index links focused their articles, screenshots opened and focus returned, and the return link focused the project index. Exercised desktop keyboard activation and emulated phone taps, including contact navigation, copy success and copy denial. Keyboard activation of individual links used explicit focus. Natural Tab traversal has a separate finding below. Backdrop click also closed the dialog and restored focus in both engines. |
| Failure paths | With image requests blocked, the identity, five contributions, five store links and contact address stayed visible in both engines. The repository suite passed its JS-disabled, storage-denied and failed-dialog-image recovery cases. Overlapping copy attempts and the clipboard fallback exposed separate issues below. |
| Delivery | Five store hrefs matched `assets/products.json`. Six repository destinations matched the baseline HTML in order. All 14 distinct external HTTPS destinations in the candidate homepage returned HTTP 200, including the publisher catalogue. The PNG is 1200 × 630. The rendered PDF is one tagged A4 page with 11 link annotations, including the five project destinations. The share thumbnail and rendered résumé were visually inspected. |

### Mobile performance comparison

Chromium 148, 390 × 844 CSS px, DPR 3, touch, light theme, motion enabled. Used the same Python static-server implementation for both snapshots. Alternated three cold loads of each, using a fresh browser context, disabled cache, 4× CPU slowdown, 150 ms latency, 200,000 bytes/s download and 93,800 bytes/s upload. Measured before input or scrolling, after network idle, font readiness, and another 1.2 seconds. Image bytes are resource timing transfer sizes for PNG, JPEG and WebP. CLS uses the largest session window.

| Measure | Baseline | Redesign | Plan target |
| --- | ---: | ---: | --- |
| LCP, three runs in ms | 1056 / 1052 / 1060 | 1072 / 1060 / 1036 | Median ≤2500 ms |
| Median LCP | 1056 ms | 1060 ms | Pass |
| Median CLS | 0.00097 | 0.00050 | ≤0.10, pass |
| Image transfer per cold load | 305,094 bytes | 414,801 bytes | Review increase of 109,707 bytes |
| Hero downloads per load | 1 × `hero-960.webp` | 1 × `hero-960.webp` | Pass |

These are controlled local measurements. Bringing the official screenshots closer to the top also brings them into lazy-loading range earlier. Item 6 targets avoidable thumbnail bytes while keeping those screenshots available.

## Implementation checklist

Complete one item at a time. Add a regression assertion for the reported failure in `tests/browser_checks.py`. Use the owned product copy, exact email, existing URLs, motion preferences and original image sources.

### 1. Make fragment destinations readable at enlarged text size

**Reproduce.** At 320 × 575, set the root font size to 32 px. Open the menu and select Expertise. The section’s top landed at 522 px in Chromium and 506 px in WebKit. Its heading started at 672 px and 656 px respectively, below the viewport. At ordinary desktop size, a project could land about 170 px from the top under a 69 px header.

**Change.** In `assets/styles.css`, both `html { scroll-padding-top: … }` and `[id] { scroll-margin-top: … }` add the measured sticky-header height. Give one rule ownership of that height and keep a single small clearance. Preserve the JS-disabled static header behavior. Check keyboard focus, direct URLs and Back. In short enlarged layouts also adjust section padding or the sticky header if needed to reveal the destination heading.

**Pass.** At 320 × 575 and 390 × 844 with 200% text, selecting Expertise shows the heading below the header without a second scroll. Repeat for About, project index, a project and Contact. Assert the heading or meaningful target content intersects the usable viewport and the focus target resolves. At normal size retain the 900/844 px contribution-distance limits.

### 2. Fix clipboard retries, fallback focus and announcements

**Reproduce.** Stub `navigator.clipboard.writeText` to return a separately controlled promise on each press. Press Copy twice. Reject the second promise, then resolve the first. The button changes from the newer failure back to “Copied”. Separately, remove `navigator.clipboard`, stub `document.execCommand` to return false, focus Copy email and press Enter. Chromium moves focus to `BODY`.

**Change.** In the copy listener in `assets/app.js`, assign each attempt a sequence number. Only the latest attempt may write status, set the label or schedule a reset. In the textarea fallback, clean up in `finally` and restore the initiating focus when the temporary control took it. Preserve the selectable `ajitmauray@gmail.com` mail link. In `assets/styles.css`, keep the empty `#copy-status` live region present in the accessibility tree before its first update. Its current `visibility: hidden` rule makes that first announcement uncertain. Keep its reserved layout space.

**Pass.** Exercise success → timeout, success → denial → successful retry, both out-of-order settlement orders, and fallback failure/throw. After 2.2 s an older timer cannot erase a newer result. The final label and visible message describe the latest attempt. Keyboard focus remains usable and no helper textarea remains. Verify spoken feedback separately in item 7.

### 3. Meet the 44 × 44 CSS px target and restore the specified CTA

**Reproduce.** At 390 px the skip-to-stories link measured 155 × 19, the return link 163 × 25, and repository title links about 23 px tall. The footer brand measured 36 × 36. At 1440 px the desktop Now link was about 30 × 44. These miss the project's explicit target independently of axe results. The hero download currently reads “Résumé”.

**Change.** In `assets/styles.css`, enlarge the actual anchor hit boxes for `.brand`, the footer brand, short desktop nav links, `.project-index-skip a`, `.case-studies-heading a`, the publisher catalogue, `.browser-heading a`, and `.repo-card h3 a`. Use minimum inline/block sizes, alignment or padding where the link stands alone. Keep every link independently clickable and the narrow menu reachable. In `index.html`, change the hero action text to “Download résumé” and retain its current href and download attribute.

**Pass.** Measure visible standalone links and buttons, including the open menu, at 320, 390, 784 and 1440 px. Both dimensions must be ≥44 CSS px. Measure the anchor itself. Verify both hero actions remain inside 390 × 844, rows wrap at 200%, and focus outlines are visible. Remeasure the work-section distances after enlarging the two project navigation links.

### 4. Correct the tablet story layout and phone hero crop

**Reproduce.** At 784 px, Lens uses two columns of about 423 and 296 px. At 899 px it still has two columns. The work specification calls for one column below 900 px. At 390 px the hero image plate measured 358 × 199 instead of the specified 4:3, because both width and height are set even though the CSS declares an aspect ratio.

**Change.** In `assets/styles.css`, move the single-column story and media-border rules for `.product-flagship` and `.compact-product` to widths **below 900 px**. Keep the two-column desktop composition at 900 px. On phones let the width and 4:3 ratio determine the hero height. In `index.html`, the store links currently precede their official artwork in the DOM. Place the store action after the evidence and caption in each article’s reading order, preserving its destination and the existing screenshot link. Use CSS grid placement for the wider layout as needed.

**Pass.** At 649, 650, 651, 784 and 899 px, each story reads title → purpose → contribution → screenshot/caption → store action. At 900 and 901 px the artwork and text sit side by side. Each image remains uncropped. At 390 px the hero plate height is approximately ¾ of its width, the actions remain above it, and shared Lens and MyCo links still pass their viewport checks.

### 5. Match motion and theme cues to their actual state

| Observed | Change and acceptance check |
| --- | --- |
| With the hero request blocked, the 240 ms animation had already finished on an image with zero decoded width. The `data-motion="on"` selector can also recreate the entrance when motion is resumed. | In `assets/app.js` and `assets/styles.css`, start the optional entrance once when the current image is available. Handle an already cached image, slow success, and failure. Leave the base image and all text visible. Delay the hero response in a test, release it, then pause/resume and check one 240 ms entrance. Reduced motion or manual pause must show the final state immediately. |
| The row arrow can translate on an emulated coarse pointer after a tap. The selector applies hover translation without a fine-pointer guard. | Restrict decorative translation to a hover-capable fine pointer. Keep focus outline, underline, and immediate one-tap navigation on touch. Test touch and fine pointer at the same width, plus reduced motion. |
| The 200 ms target rule applies only to product panels. Navigating to About produced no section cue. The product effect interpolates border color. | Apply a decorative rule to the planned section and project destinations. Animate its opacity, keep dimensions fixed, use the plan's entrance easing, and preserve native fragments and immediate focus. Check a section and a story with motion on/off, including reload and Back. |
| In a fresh light-system session, the visible icon is the sun while the action says “Switch to dark theme”. After switching away and back to the identical light appearance, the same action shows the moon. | In `assets/styles.css` or `syncTheme()`, select the icon from the resolved theme for both system and explicit choices. Keep `portfolio-theme` semantics. Assert the displayed symbol, accessible name, pressed state, and theme-color agree on first load, live OS change, and stored override. |

### 6. Reduce the work-index thumbnail transfer

All five `.gallery-card img` elements render at 48 × 36 CSS px at default size but each requests a 720 × 540 WebP. Together these five transfers were 256,168 bytes in a fresh Chromium resource trace. This is a specific optimization opportunity even though the LCP and CLS targets passed.

1. Generate small WebP derivatives from the five existing editorial covers. A practical set is 48, 96 and 144 px wide, with their original 4:3 proportions. Give them unambiguous per-project filenames.
2. Update only the five index images in `index.html` with those candidates and a slot size matching the CSS. Keep hero and official screenshot sources independent. Preserve decorative empty alt and reserved dimensions.
3. At DPR 1 and 3, inspect `currentSrc`, decoded dimensions and actual transfer sizes in fresh contexts. Confirm the five thumbnail transfers shrink, the high-density phone still downloads exactly one suitable hero candidate, and each detail link still opens its original official image.
4. Repeat the three-run mobile measurement above. Record any remaining byte increase and the contributing resources in `QA.md`. Keep lazy official images available when a visitor follows a deep link.

### 7. Close the verification gaps and update the handoff

1. Fix the scan labeled “desktop dark with reduced motion” in `tests/browser_checks.py`. It currently runs in the initial **light** context before the theme is switched. Select dark and reduced, assert the resolved colors and motion state before calling axe, and set subsequent test state explicitly. The independent dark/reduced scans in this audit passed.
2. The menu test explicitly calls `.focus()` on Work in WebKit after pressing Tab. In a fresh headless WebKit session Enter on the trigger followed by Tab focused the body. Check Safari with full keyboard navigation enabled, record the setting, and verify the actual Tab/Shift+Tab path. If browser behavior still skips the opened menu, provide intentional focus entry and Escape return. Keep a separate activation test where explicit focus is appropriate.
3. Add assertions for both hero actions in the phone viewport, high-DPR asset selection, control dimensions, heading visibility above the fold at enlarged text, resolving every row by activation, and visible failure after a retry. The existing suite checks some element counts, dimensions of gallery rows and overall overflow, which can pass while these specific interactions fail.
4. Give each engine its own capture directory and performance report from the first write. Currently both write the same screenshot filenames, and the early performance write always targets the Chromium filename. Run both engines with axe enabled using the pinned environment and commands in the original plan’s Verification section. Keep the exit status, engine, commit or working-tree fingerprint, run date and actual test count with the report.
5. Run the open-dialog and clipboard paths with a human screen reader, for example VoiceOver with Safari. Record the announced dialog name, close button, focus return, and first success/failure/retry announcements. This audit used browser automation and emulated phone input. Human screen-reader speech and physical device behavior remain unverified.
6. Add the dated results to `QA.md`. Attach matching 390 × 844 and 1440 × 900 captures in both themes plus the 784 px story and enlarged-text destination. If using the optional Miro board, put captures in frames 01/03, changed controls and motion in 04/05, and link the new evidence from frame 06. Update completion notes in the original plan once the remaining checks pass.

The plan, existing product manifest and current HTML establish content and URL facts. If a check cannot be performed, record the environment and the exact outstanding check. Keep this follow-up focused on the verified discrepancies.
