# Ajit Kumar Maurya — Portfolio

A static, responsive portfolio for GitHub Pages. Plain HTML, CSS and JavaScript; no backend, runtime dependencies, package installation or build step.

## Develop

From the repository root:

```sh
python3 -m http.server 8000 --bind 0.0.0.0
```

The main page is `index.html`. The gallery uses native page scrolling to move project cards through a sticky 3D scene on wider screens with a pointer. Touch and narrow layouts keep a project grid and pan the covers as you scroll. The gallery controls and system reduced-motion preference can switch to a still layout, which also works without JavaScript.

## Source map

- `index.html`: semantic sections, project gallery, case studies, selected repositories and metadata. Existing public section anchors are retained.
- `assets/styles.css`: theme tokens, shared components, responsive layouts and reduced-motion behavior.
- `assets/app.js`: navigation, theme persistence, the scroll-driven gallery, motion controls and artwork dialogs.
- `assets/gallery/`: responsive WebP hero artwork and five editorial project covers.
- `assets/screenshots/`: official app artwork shown in the case studies.
- `assets/repositories.json`: former repository-browser snapshot. The curated open-source entries are rendered directly in `index.html`.
- `assets/products.json`: original artwork URLs and store links retained for provenance and local caching.
- `resume.html`: editable professional profile source. It intentionally contains no invented employment dates, employers or education.
- `assets/ajit-kumar-maurya-profile.pdf`: downloadable, single-page tagged profile generated from `resume.html`.
- `assets/social-card.html` / `.png`: sharing card source and export.

Update contact details in both the main page and profile, and regenerate exports after profile changes. The confirmed email is `ajitmauray@gmail.com`. LinkedIn is omitted because no verified URL was supplied. Skills and the 7+ years of experience are user-supplied; app descriptions, publishers, artwork links and repository descriptions are retained from the original portfolio and public profile. Product contributions are distinguished from organizational ownership. Product-specific Kotlin/Flutter stack claims are avoided where the available evidence only establishes Android.

## Browser and accessibility checks

Start the local server with Python Playwright and Chromium installed. Set `PORTFOLIO_BROWSER=webkit` to use an installed WebKit browser instead.

```sh
python3 tests/browser_checks.py
```

To include axe-core scans, set `AXE_PATH` to an installed `axe.min.js`:

```sh
AXE_PATH=/tmp/portfolio-audit/node_modules/axe-core/axe.min.js python3 tests/browser_checks.py
```

The suite checks scrolling and keyboard navigation in the gallery, the static fallback, reduced motion, both themes, screenshot loading and recovery, shared project links, and responsive layouts up to 200% text size. It writes results to `/tmp/portfolio-browser-results.json`. [QA.md](QA.md) records verification for the redesigned portfolio and the earlier release.

## Generate assets

With the server running and Python Playwright available:

```sh
python3 tools/generate_exports.py
```

To cache the original Google Play icons/screenshots as local optimized WebP files, after enabling HTTPS access to `play-lh.googleusercontent.com`:

```sh
python3 tools/cache_artwork.py
```

This optional maintenance tool requires Pillow. It verifies downloaded images, limits dimensions, and updates HTML references only after every image has decoded successfully. Original URLs remain in the manifest.

## External resources and hosting

Fonts, imagery, styles, scripts, and the résumé are served from this repository. Google Play and GitHub links lead to the original products and repositories.

Deploy the repository as a static GitHub Pages site using its existing publication workflow. `.nojekyll`, `robots.txt`, a sitemap, and canonical and Open Graph metadata are included.

## Attribution

Product names, icons and Google Play screenshots belong to their respective publishers, identified in each project story. Technology logos are from [Devicon](https://github.com/devicons/devicon); its MIT license is included at `assets/icons/LICENSE-devicon.txt`. Bricolage Grotesque and Instrument Serif are distributed under their respective SIL Open Font Licenses in `assets/fonts/`. The hero and project cover images were created for this portfolio using the built-in ImageGen tool. Cover art illustrates what each product is used for; the case studies show the official app artwork.

<details>
<summary>ImageGen prompts</summary>

- **Hero**. Landscape 4:3 full-bleed hero photograph. A single premium unbranded graphite Android smartphone standing diagonally in midair, slim machined edges and softly reflective glass with a subdued abstract green concentric radar pattern, a bright acid-lime orbital light threading past the device. Dark charcoal industrial studio with granular dark concrete textures, soft reflected light and faint, precise grid lines. Device occupies the right center, breathing room around it. High-contrast luxury technology campaign, art-directed, realistic. Near-black and muted olive gray with one vibrant yellow-green light. No letters, numbers, software UI, people, decorative typography, words, borders or watermarks.
- **MyCo HRMS**. Landscape editorial cover photograph, 4:3. Close crop of a hand holding an unbranded dark smartphone above a textured graphite office desk with soft directional light, faint silhouettes of a keyboard and ID lanyard, with one vivid chartreuse translucent stripe crossing the desk. The screen is dark glass with diffuse light only, no legible details. Black-and-white enterprise workplace imagery with minimal acidic yellow-green accent, rich grain, elegant strong geometry. Keep subject distinct at thumbnail size. No letters, text, readable app UI, logos, watermarks or borders.
- **Lens MyCo**. Landscape editorial cover photograph, 4:3. A dark tablet on a slim face-attendance kiosk stand in an industrial office entry, angled behind a sharp charcoal foreground edge. In the tablet glass a subtle reflection of a person’s face and four narrow chartreuse corner marks, without text or interface. Low-key black-and-white documentary photography, strong high contrast, fine grain, selective yellow-green accent. Subject clear at thumbnail size. No letters, numbers, captions, legible UI, logos, watermark, or graphic border.
- **Smart Society**. Landscape editorial cover photograph, 4:3. Looking across a shared courtyard of a contemporary Indian apartment development at dusk, several residents as distant silhouettes in the courtyard, textured concrete balconies and deep geometric shadows. Thin chartreuse illumination along the planted path. Architectural black-and-white photography, organic grain, distinct detail, carefully styled muted green highlight, dark but readable editorial art direction. No letters, numbers, typography, branding, border, or watermark.
- **Fincasys**. Landscape editorial cover photograph, 4:3. A top-down architectural study of a tabletop model of a residential complex, buildings and passageways formed of slate gray and black physical materials, selective luminous acid-lime accents at key access paths and a small black unbranded access fob beside the model. Tactile, high-contrast monochromatic editorial photography with fine film grain and structured light. No text, user interface, logos, watermarks, labels or border.
- **My Association**. Landscape editorial cover photograph, 4:3. Overhead candid view of several people's hands around a dark conference table, plain paper, a closed notebook and a single chartreuse sheet marking the center of the conversation. Black-and-white editorial documentary photography with controlled gray tones, grain, long directional shadow, single acid-lime accent. Designed as a distinctly legible project-cover thumbnail representing membership and professional associations. No words, numbers, visible logos, watermark or graphic border.

</details>
