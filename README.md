# Ajit Kumar Maurya — Portfolio

A static, responsive portfolio for GitHub Pages. Plain HTML, CSS and JavaScript; no backend, runtime dependencies, package installation or build step.

## Develop

From the repository root:

```sh
python3 -m http.server 8000 --bind 0.0.0.0
```

The main page is `index.html`. Five compact project links lead directly to case studies with the contribution before each official app screenshot. The layout supports light and dark system themes, a manual theme toggle, reduced-motion preferences, keyboard navigation, and no-JavaScript links.

## Source map

- `index.html`: semantic sections, project gallery, case studies, selected repositories and metadata. Existing public section anchors are retained.
- `assets/styles.css`: theme tokens, shared components, responsive layouts and reduced-motion behavior.
- `assets/app.js`: navigation, theme and motion preferences, artwork dialogs and clipboard feedback.
- `assets/gallery/`: responsive AVIF hero artwork with WebP fallbacks and five editorial project covers, with smaller sources for phones.
- `assets/screenshots/`: official app artwork shown in the case studies.
- `assets/repositories.json`: former repository-browser snapshot. The curated open-source entries are rendered directly in `index.html`.
- `assets/products.json`: original artwork URLs and store links retained for provenance and local caching.
- `resume.html`: editable professional profile source. It intentionally contains no invented employment dates, employers or education.
- `assets/ajit-kumar-maurya-profile.pdf`: downloadable, single-page tagged profile generated from `resume.html`.
- `assets/social-card.html` / `.png`: sharing card source and export.
- `PORTFOLIO_UPGRADE_PLAN.md`: design notes, implementation history, and reproducible Miro-board handoff.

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

The suite checks direct project links, contribution order, the native screenshot dialog and recovery, keyboard/mobile navigation, clipboard success and failure, both themes and system preferences, reduced motion, image decoding, JavaScript-disabled navigation, and responsive layouts through 200% text sizing. It includes optional axe-core scans and saves reports and captures in a separate directory for each engine under `/tmp/portfolio-qa/`. Set `PORTFOLIO_QA_DIR` to choose another output root. [QA.md](QA.md) records verification for the redesigned portfolio and the earlier release.

## Generate assets

With the server running on port 8000 and Python Playwright available:

```sh
python3 tools/generate_exports.py
```

The export script uses Playwright's managed Chromium. Set `PORTFOLIO_CHROMIUM_EXECUTABLE` to use a local system browser instead.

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

- **Hero**. Square editorial hero artwork for a senior mobile software engineer's portfolio. Show a mobile app under inspection: a single graphite Android-style handset in a precise three-quarter exploded view, floating over a deep midnight-blue work surface. Above the main chassis separate two wafer-thin glass UI layers by small, clear gaps: a crisp cobalt interface grid with an ivory activity graph and amber touch point, and a translucent wireframe displaying component bounds and alignment guides. Beneath them, reveal a realistic printed circuit board, a square silicon processor, finely etched copper traces and machined metal edges. Fine cyan registration lines connect matching points across the three layers, like an engineer's layout inspector made physical. Strong central diagonal rising from lower left to upper right, generous clearance around the core assembly; center the key chip and interface inside the middle 60 percent for portrait and landscape crops. A tight closeup with a clear silhouette even at thumbnail size. Premium industrial product photography meets a technical cutaway, crisp machined details, cool cobalt and teal rim light, a few warm copper highlights, restrained matte studio backdrop, luminous but legible. No people, buildings, city scene, text, logos, labels, laptops, decorative symbols or watermarks. Full bleed, no border.
- **MyCo HRMS**. Landscape 4:3 high-end editorial campaign photograph for an enterprise workforce management project's cover. A close-up human hand holding a contemporary graphite smartphone just above a worktable, with a sharply silhouetted employee badge on chartreuse fabric and out-of-focus colleagues crossing a modern office lobby behind. The phone catches a precise diagonal acid-lime reflection across a rich black screen; generic blank glass, no software UI. Visual story is clocking in for a shift, human and grounded. Mostly silver-gray and deep charcoal with restrained bright yellow-green accents, smooth daylight from one side, finely detailed textures, strong shape separation and crisp photographic realism. Place main subject near the horizontal center and upper half, leave lower 23% quieter and darker for independent overlay captions. No text, numbers, logos, borders, watermark, visible employer branding, or generated app interface.
- **Lens MyCo**. Landscape 4:3 premium commercial editorial photograph for an Android face-attendance project cover. Show an unbranded freestanding tablet at a clean industrial workplace entrance, lit from above. The dark glass catches an understated natural reflection of the person facing the kiosk, visible in profile on the left side. Four precise chartreuse optical corner marks subtly suggest capture on the glass, with no other interface. Give the scene a clean diagonal viewpoint, high separation between the dark kiosk and slatted silver architectural backdrop, dramatic natural light, rich charcoal and olive-neutral palette with lime as a single functional accent. The tablet and human interaction should read at thumbnail size, centered slightly above mid-frame. Leave the lowest 23% in darker tones for overlay text. Realistic photographic materials, no logos, text, numbers, captions, watermarks, fake app UI, or graphic borders.
- **Smart Society**. Landscape 4:3 premium architectural editorial photograph representing an Android platform for residents. Look across a modern Ahmedabad apartment courtyard from a low pedestrian viewpoint with contemporary sandstone and charcoal concrete facades, residents as small candid silhouettes on the path, mature plants, and dusk light in a few windows. A quiet lime-colored wayfinding strip traces the path toward the center and creates depth. The architecture should feel real and lived-in, with strong perspectives and a clearly readable central courtyard in thumbnail crops. Mostly warm gray olive and black with restrained amber window light and bright yellow-green accent. Beautiful ambient contrast without crushed shadows. Keep important content centered and above mid-frame, darker simple foreground below. No lettering, logos, watermarks, visible addresses, captions, or borders.
- **Fincasys**. Landscape 4:3 editorial studio photograph for a property operations and maintenance project cover. Top-down view of a tactile architectural site model for a gated apartment complex made of charcoal graphite and soft silver concrete, with crisp building blocks and recognizable miniature entrance gates. A continuous thin chartreuse inlay traces entrance to courtyard, and a dark access fob provides a subtle real-world cue. Strong carefully directed light from upper left, crisp top-down geometry and tonal separation, realistic micro-texture, premium architectural photography rather than a digital map. Gray and black surfaces with one sharp yellow-green accent, composition centered above the lower quarter and readable as a thumbnail. Leave the lowest portion relatively quiet and dark for website captions. No text, numbers, labels, logos, borders, UI panels or watermark.
- **My Association**. Landscape 4:3 premium editorial documentary photograph for a professional association and membership platform cover. An overhead view of a small working group around a graphite meeting table, with distinct hands collaborating over one blank chartreuse paper centered near the top-middle. Add understated notebooks, a water glass and a dark unbranded smartphone to suggest an in-person membership meeting. Realistic warm skin tones in otherwise muted charcoal and silver-gray, natural window light, controlled long shadows, precise simple composition and clear subject at thumbnail size. Reserve the lower quarter for darker table surface. Do not show faces, written marks, words, UI, employer branding, graphic borders, or watermark.

</details>
