"""Run the portfolio regression checks against a local static server.

Set PORTFOLIO_URL to override the default address. Set PORTFOLIO_BROWSER to
chromium, webkit, or another installed Playwright browser. AXE_PATH optionally
enables axe-core audits. Each engine writes to its own directory under PORTFOLIO_QA_DIR (default /tmp/portfolio-qa).
"""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:8000').rstrip('/')
AXE_PATH = os.environ.get('AXE_PATH')
ENGINE = os.environ.get('PORTFOLIO_BROWSER', 'chromium')
output_dir = Path(os.environ.get('PORTFOLIO_QA_DIR', '/tmp/portfolio-qa')) / ENGINE
capture_dir = output_dir / 'captures'
capture_dir.mkdir(parents=True, exist_ok=True)
ROOT = Path(__file__).resolve().parents[1]
PROJECTS = (
    ('myco', 'MyCo HRMS'),
    ('lens', 'Lens MyCo'),
    ('society', 'Smart Society'),
    ('fincasys', 'Fincasys'),
    ('association', 'My Association'),
)
REPORT = {
    'browser': ENGINE,
    'started_at': datetime.now(timezone.utc).isoformat(),
    'sha256': {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
               for name in ('index.html', 'assets/styles.css', 'assets/app.js', 'tests/browser_checks.py')},
    'passed': [],
    'accessibility': [],
    'performance': [],
}


def passed(name):
    REPORT['passed'].append(name)
    print('PASS:', name)


def audit(page, state):
    if not AXE_PATH:
        return
    if not page.evaluate("typeof axe !== 'undefined'"):
        page.add_script_tag(path=AXE_PATH)
    result = page.evaluate('''async () => axe.run(document, {runOnly: {
        type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']
    }})''')
    findings = [
        {
            'id': violation['id'],
            'impact': violation['impact'],
            'nodes': [node['target'] for node in violation['nodes']],
        }
        for violation in result['violations']
    ]
    REPORT['accessibility'].append({'state': state, 'violations': findings})
    assert not findings, findings
    passed(f'axe accessibility, {state}')


def check_viewport(page, width, height, font_size=None):
    page.set_viewport_size({'width': width, 'height': height})
    if font_size:
        page.locator('html').evaluate('(html, value) => html.style.fontSize = value', font_size)
    else:
        page.locator('html').evaluate("(html) => html.style.removeProperty('font-size')")
    page.wait_for_timeout(80)
    geometry = page.evaluate('''() => ({
        viewport: innerWidth,
        document: document.documentElement.scrollWidth,
        gallery: [...document.querySelectorAll('.gallery-card')].map(row => {
          const box = row.getBoundingClientRect();
          return {top: box.top, bottom: box.bottom, height: box.height};
        }),
        buttons: [...document.querySelectorAll('.button, .icon-button, .gallery-card')]
          .filter(item => item.getClientRects().length)
          .map(item => ({name: item.innerText.slice(0, 36), width: item.getBoundingClientRect().width,
                        height: item.getBoundingClientRect().height}))
    })''')
    assert geometry['document'] <= geometry['viewport'], (width, geometry['document'])
    assert len(geometry['gallery']) == len(PROJECTS)
    assert all(row['height'] >= 44 for row in geometry['gallery']), geometry['gallery']
    return geometry


def project_checks(page):
    ids = page.locator('[id]').evaluate_all('(elements) => elements.map(element => element.id)')
    assert len(ids) == len(set(ids)), 'Duplicate IDs'
    for link in page.locator('a[href^="#"]').all():
        assert link.get_attribute('href')[1:] in ids
    for anchor in (
        'top', 'main', 'apps', 'project-gallery', 'case-studies', 'about',
        'now', 'skills', 'work', 'repositories', 'contact',
        *(f'panel-{name}' for name, _ in PROJECTS),
    ):
        assert anchor in ids

    assert page.locator('main > section').count() == 7
    assert page.locator('.gallery-card').count() == len(PROJECTS)
    assert page.locator('.product').count() == len(PROJECTS)
    assert page.locator('.repo-card').count() == 6
    assert page.locator('.repo-top').count() == 0
    assert page.locator('.gallery-stage, .gallery-meter, .gallery-count').count() == 0

    for (key, name), link in zip(PROJECTS, page.locator('.gallery-card').all()):
        assert link.get_attribute('href') == f'#panel-{key}'
        assert link.locator('strong').inner_text() == name
        story = page.locator(f'#panel-{key}')
        assert story.locator('.product-name h4').inner_text() == name
        assert story.locator('.contribution').count() == 1
        assert story.locator('.product-story, .compact-body').evaluate('''(story) => {
            const contribution = story.querySelector('.contribution').getBoundingClientRect();
            const title = story.querySelector('h4').getBoundingClientRect();
            const article = story.closest('article').getBoundingClientRect();
            return title.top < contribution.top && contribution.top < article.bottom;
        }''')
        assert story.locator('.screenshot img').count() == 1
        assert story.locator('.product-cover').count() == 0
        for outgoing in story.locator('a[target="_blank"]').all():
            assert 'noopener' in outgoing.get_attribute('rel')

    for link in page.locator('a[target="_blank"]').all():
        assert 'noopener' in link.get_attribute('rel')
    for link in page.locator('a[download]').all():
        response = page.request.get(f"{BASE}/{link.get_attribute('href')}")
        assert response.status == 200 and response.body().startswith(b'%PDF')

    for href in (
        '#top', '#main', '#apps', '#project-gallery', '#case-studies', '#panel-myco',
        '#panel-lens', '#panel-society', '#panel-fincasys', '#panel-association',
        '#about', '#now', '#skills', '#work', '#contact',
    ):
        assert page.locator(f'a[href="{href}"]').count() > 0, href

    passed('seven sections, five case studies and anchors, six repositories, and PDF downloads')


def verify_geometry(page):
    for width in (649, 650, 651, 784, 899, 900, 901):
        page.set_viewport_size({'width': width, 'height': 844})
        for story in page.locator('.product').all():
            geometry = story.evaluate("""story => {
                const body = story.firstElementChild.getBoundingClientRect();
                const media = story.lastElementChild.getBoundingClientRect();
                const ordered = ['h4', '.product-summary', '.contribution', '.screenshot', '.art-caption', '.store-action']
                    .map(s => story.querySelector(s));
                return {
                    stacked: media.top >= body.bottom - 1,
                    paired: media.left >= body.right - 1,
                    inOrder: ordered.every((el, i) => i === 0 ||
                        Boolean(ordered[i-1].compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING))
                };
            }""")
            assert geometry['stacked' if width < 900 else 'paired'] and geometry['inOrder'], (width, geometry)
            expect(story.locator('.screenshot img')).to_have_css('object-fit', 'contain')
    passed('all five stories stack below 900px, pair at 900px, and expose evidence before store links')

    for width in (320, 390, 784, 1440):
        page.set_viewport_size({'width': width, 'height': 844})
        page.evaluate('scrollTo(0, 0)')
        menu = page.locator('.menu-toggle')
        if menu.is_visible():
            menu.click()
        small = page.locator('a[href], button').evaluate_all("""controls => controls
            .filter(el => el.getClientRects().length)
            .map(el => ({name: el.textContent.trim(), box: el.getBoundingClientRect()}))
            .filter(({box}) => box.width < 44 || box.height < 44)
            .map(({name, box}) => [name, box.width, box.height])""")
        assert not small, (width, small)
        if menu.is_visible():
            page.keyboard.press('Escape')
        if width == 390:
            art = page.locator('.hero-visual').bounding_box()
            assert abs(art['height'] - art['width'] * .75) <= 1
            for link in page.locator('.hero-actions a').all():
                expect(link).to_be_in_viewport(ratio=1)
                assert link.bounding_box()['y'] + link.bounding_box()['height'] <= art['y']
            expect(page.locator('.hero-actions [download]')).to_have_text('Download résumé')
    passed('standalone controls meet 44px in both dimensions; phone hero and both actions fit')


def verify_large_text_navigation(page):
    for width, height in ((320, 575), (390, 844)):
        check_viewport(page, width, height, '32px')
        for target, content in (('about', 'h2'), ('skills', 'h2'), ('project-gallery', '.gallery-card'),
                                ('panel-lens', 'h4'), ('contact', 'h2')):
            if target in ('about', 'skills', 'contact'):
                page.locator('.menu-toggle').click()
                link = page.locator(f'.nav-links a[href="#{target}"]')
            else:
                link = page.locator(f'a[href="#{target}"]').first
            link.click()
            section = page.locator('#' + target)
            expect(section).to_be_focused()
            box = section.locator(content).first.bounding_box()
            header = page.locator('.header').bounding_box()
            assert header['height'] - 1 <= box['y'] < height, (width, target, box, header)
            if width == 320 and target == 'skills':
                page.screenshot(path=str(capture_dir / 'enlarged-expertise.png'))
    page.locator('html').evaluate("el => el.style.removeProperty('font-size')")
    passed('five enlarged-text destinations land visibly below the sticky header at both phone sizes')


def verify_copy_retries(page):
    button = page.locator('.copy-email')
    status = page.locator('#copy-status')
    expect(status).to_have_css('visibility', 'visible')
    page.evaluate("""() => {
        window.writes = [];
        Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {
            writeText: () => new Promise((ok, fail) => writes.push({ok, fail}))
        }});
    }""")
    for latest, stale in [('fail', 'ok'), ('ok', 'fail')]:
        page.evaluate('writes.length = 0')
        button.click()
        button.click()
        page.evaluate(f'writes[1].{latest}()')
        page.evaluate(f'writes[0].{stale}()')
        if latest == 'fail':
            expect(button).to_have_text('Copy email')
            expect(status).to_contain_text('Copy failed')
            page.wait_for_timeout(2250)
            expect(status).to_contain_text('Copy failed')
        else:
            expect(button).to_have_text('Copied')
            expect(status).to_contain_text('copied to clipboard')
            expect(button).to_have_text('Copy email', timeout=3500)
            expect(status).to_have_text('')
    page.evaluate("Object.defineProperty(navigator, 'clipboard', {value:undefined, configurable:true})")
    for result in ('return false', "throw Error('denied')", 'return true'):
        page.evaluate("() => { document.execCommand = () => {" + result + "}; }")
        button.focus()
        button.press('Enter')
        expect(status).to_contain_text('copied to clipboard' if result == 'return true' else 'Copy failed')
        expect(button).to_be_focused()
        expect(page.locator('textarea')).to_have_count(0)
    passed('clipboard races keep the latest result; retry, timer, fallback cleanup and focus pass')


def verify_theme(page, light):
    button = page.locator('.theme-toggle')
    expect(button).to_have_attribute('aria-pressed', str(light).lower())
    expect(button).to_have_attribute('aria-label', 'Switch to dark theme' if light else 'Switch to light theme')
    expect(button.locator('svg:visible use')).to_have_attribute('href', 'assets/icons.svg#' + ('moon' if light else 'sun'))
    expect(page.locator('meta[name="theme-color"]')).to_have_attribute('content', '#F7F5F0' if light else '#13191E')


def verify_image_entrance(browser):
    for mode in ('playing', 'paused', 'reduced', 'failed'):
        ctx = browser.new_context(reduced_motion='reduce' if mode == 'reduced' else 'no-preference')
        p = ctx.new_page()
        p.add_init_script("""window.heroStarts = [];
            document.addEventListener('animationstart', e => {
                if(e.animationName === 'hero-image') heroStarts.push(getComputedStyle(e.target).animationDuration);
            });""")
        if mode == 'paused':
            p.add_init_script("localStorage.setItem('portfolio-motion','paused')")
        waiting = []
        p.route('**/gallery/hero*', lambda route: waiting.append(route))
        p.goto(BASE, wait_until='domcontentloaded')
        p.wait_for_function("document.documentElement.hasAttribute('data-motion')")
        p.wait_for_timeout(300)
        assert waiting and p.evaluate('heroStarts.length') == 0
        if mode == 'failed':
            waiting[0].abort()
        else:
            waiting[0].continue_()
            p.locator('.hero-visual img').evaluate('img => img.decode()')
        p.wait_for_timeout(350)
        expected = ['0.24s'] if mode == 'playing' else []
        assert p.evaluate('heroStarts') == expected
        if mode != 'reduced':
            p.locator('.motion-toggle').click()
            p.locator('.motion-toggle').click()
        expect(p.locator('.hero-visual img')).to_have_css('opacity', '1')
        p.wait_for_timeout(280)
        assert p.evaluate('heroStarts') == expected
        ctx.close()
    passed('hero waits for artwork, enters once for 240ms, and stays still on failure, pause or OS reduce')


def verify_input_and_assets(browser):
    for dpr, touch in ((1, False), (3, True)):
        ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=dpr,
                                  has_touch=touch, is_mobile=touch)
        p = ctx.new_page()
        thumbnails = {}
        def collect_response(response):
            if '/gallery/thumbnails/' in response.url:
                thumbnails[response.url] = response
        p.on('response', collect_response)
        p.goto(BASE, wait_until='networkidle')
        first = p.locator('.gallery-card').first
        arrow = first.locator('.index-arrow')
        if touch:
            first.tap()
            expect(arrow).to_have_css('transform', 'none')
        else:
            first.hover()
            expect(arrow).to_have_css('transform', 'matrix(1, 0, 0, 1, 3, 0)')
        candidates = []
        for key, _ in PROJECTS:
            row = p.locator(f'.gallery-card[href="#panel-{key}"]')
            img = row.locator('img')
            row.scroll_into_view_if_needed()
            img.evaluate('el => el.decode()')
            src = img.evaluate('el => el.currentSrc')
            assert src.endswith(f'/{key}-{48 * dpr}.webp'), src
            assert img.evaluate('el=>el.naturalWidth') > 0
            candidates.append(src)
            if touch:
                row.tap()
            else:
                row.focus()
                row.press('Enter')
            expect(p.locator('#panel-' + key)).to_be_focused()
            expect(p.locator(f'#panel-{key} .screenshot')).to_have_attribute('href', f'assets/screenshots/{key}-screen.jpg')
        transfers = p.evaluate("""urls => performance.getEntriesByType('resource')
            .filter(r => urls.includes(r.name)).map(r => r.transferSize)""", candidates)
        hero = p.evaluate("""performance.getEntriesByType('resource').filter(r=>r.name.includes('/gallery/hero')).map(r=>r.name)""")
        assert len(hero) == 1 and len(transfers) == 5
        payload = sum(len(thumbnails[url].body()) for url in candidates)
        assert 0 < payload < 256168
        assert sum(transfers) < 256168
        if ENGINE == 'chromium':
            assert sum(transfers) >= payload
        REPORT.setdefault('responsive_images', []).append(dict(dpr=dpr, transfer_bytes=sum(transfers) or None,
            response_body_bytes=payload,
            hero=hero[0].split('/')[-1], thumbnails=[url.split('/')[-1] for url in candidates]))
        ctx.close()
    passed('five real keyboard/touch activations, pointer-specific motion and DPR 1/3 image transfers at 390px')


def verify_target_motion(page):
    page.goto(BASE)
    for key in ('about', 'panel-lens'):
        page.locator(f'a[href="#{key}"]:visible').first.click()
        target = page.locator('#' + key)
        expect(target).to_be_focused()
        cue = target.evaluate("el => [getComputedStyle(el,'::before').animationName,getComputedStyle(el,'::before').animationDuration]")
        assert cue == ['target-in', '0.2s'], cue
    page.reload(wait_until='networkidle')
    expect(page.locator('#panel-lens')).to_be_in_viewport()
    page.go_back()
    expect(page).to_have_url(BASE + '/#about')
    expect(page.locator('#about h2')).to_be_in_viewport()
    for mode in ('manual', 'system'):
        if mode == 'manual':
            page.locator('.motion-toggle').click()
        else:
            page.emulate_media(reduced_motion='reduce')
        assert page.locator('#about').evaluate("el=>getComputedStyle(el,'::before').animationDuration") == '0s'
        if mode == 'manual':
            page.locator('.motion-toggle').click()
    page.emulate_media(reduced_motion='no-preference')
    passed('section and story use 200ms opacity cues, still overrides, native reload and Back')


with sync_playwright() as playwright:
    browser = getattr(playwright, ENGINE).launch(timeout=20000)
    REPORT['browser_version'] = browser.version
    context = browser.new_context(
        viewport={'width': 1440, 'height': 900},
        color_scheme='light',
    )
    page = context.new_page()
    errors = []
    missing = []
    page.add_init_script('''(() => {
      window.__layoutMetrics = {cls: 0, lcp: null};
      try {
        new PerformanceObserver(list => {
          for (const entry of list.getEntries()) {
            if (!entry.hadRecentInput) window.__layoutMetrics.cls += entry.value;
          }
        }).observe({type: 'layout-shift', buffered: true});
        new PerformanceObserver(list => {
          for (const entry of list.getEntries()) window.__layoutMetrics.lcp = entry.startTime;
        }).observe({type: 'largest-contentful-paint', buffered: true});
      } catch {}
    })()''')
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: (
        missing.append((response.url, response.status))
        if response.url.startswith(BASE) and response.status >= 400 else None
    ))
    response = page.goto(BASE, wait_until='networkidle')
    assert response and response.status == 200
    page.evaluate('document.fonts.ready')
    expect(page.locator('h1')).to_have_text('Ajit Kumar Maurya')
    expect(page.locator('.hero-role')).to_contain_text('Senior software developer')
    expect(page.locator('.hero-actions a[href="#apps"]')).to_have_text('View projects')
    assert page.locator('.hero-visual img').evaluate('(image) => image.naturalWidth > 0')
    assert page.locator('body').evaluate('(body) => getComputedStyle(body).color') == 'rgb(25, 35, 43)'
    project_checks(page)
    initial_performance = page.evaluate('''() => {
      const images = performance.getEntriesByType('resource').filter(entry =>
        entry.initiatorType === 'img' && /\\.(png|jpg|webp|avif)(\\?|$)/i.test(entry.name));
      return {
        lcp: window.__layoutMetrics?.lcp ?? null,
        cls: window.__layoutMetrics?.cls ?? null,
        localImageBytes: images.reduce((total, entry) => total + entry.transferSize, 0),
        decodedImages: [...document.images].filter(image => image.complete && image.naturalWidth > 0).length,
      };
    }''')
    assert initial_performance['decodedImages'] > 0, initial_performance
    assert initial_performance['localImageBytes'] > 0, initial_performance
    REPORT['performance'].append(initial_performance)
    (output_dir / 'performance.json').write_text(json.dumps(initial_performance, indent=2))
    hero_bounds = page.evaluate('''() => ({
      title: document.querySelector('h1').getBoundingClientRect().bottom,
      role: document.querySelector('.hero-role').getBoundingClientRect().top,
      projects: document.querySelector('.hero-actions a').getBoundingClientRect().bottom
    })''')
    assert hero_bounds['projects'] <= 900, hero_bounds
    audit(page, 'desktop light home')
    passed('name-led hero, role, decoded artwork, and first-screen project action')

    measurement = page.evaluate('''() => Math.round(
      document.querySelector('#panel-myco .contribution').getBoundingClientRect().top -
      document.querySelector('#apps').getBoundingClientRect().top
    )''')
    assert measurement <= 900, measurement
    REPORT['distance_apps_to_myco_contribution_px'] = measurement
    passed(f'first contribution is {measurement}px below the work section')

    page.screenshot(path=str(capture_dir / 'desktop-light-home.png'))
    keyboard_row = page.locator('.gallery-card[href="#panel-society"]')
    keyboard_row.focus()
    keyboard_row.press('Enter')
    expect(page).to_have_url(f'{BASE}/#panel-society')
    expect(page.locator('#panel-society')).to_be_focused()
    expect(page.locator('#project-society')).to_be_visible()
    page.go_back(wait_until='domcontentloaded')
    expect(page).to_have_url(BASE + '/')
    passed('keyboard project index link opens the case study and browser Back returns')

    page.locator('#panel-lens .screenshot').scroll_into_view_if_needed()
    page.locator('#panel-lens .screenshot').click()
    expect(page.locator('dialog')).to_be_visible()
    assert page.locator('#dialog-image').evaluate('(img) => img.complete && img.naturalWidth > 0')
    expect(page.locator('#image-caption')).to_have_text('Lens MyCo · Official Google Play artwork')
    audit(page, 'desktop screenshot dialog')
    page.keyboard.press('Escape')
    expect(page.locator('dialog')).not_to_be_visible()
    expect(page.locator('#panel-lens .screenshot')).to_be_focused()
    passed('native screenshot dialog, Escape, and restored focus')

    for key, _ in PROJECTS:
        artwork = page.locator(f'#panel-{key} .screenshot')
        artwork.click()
        expect(page.locator('dialog')).to_be_visible()
        assert page.locator('#dialog-original').get_attribute('href') == artwork.get_attribute('href')
        assert page.locator('#dialog-image').evaluate('(img) => img.complete && img.naturalWidth > 0')
        page.locator('.dialog-close').click()
        expect(page.locator('dialog')).not_to_be_visible()
        expect(artwork).to_be_focused()
    passed('all five official screenshots decode and dialog focus returns')

    broken_artwork = context.new_page()
    broken_artwork.route('**/myco-screen.jpg', lambda route: route.abort())
    broken_artwork.goto(f'{BASE}/#panel-myco')
    broken_artwork.locator('#panel-myco .screenshot').click()
    expect(broken_artwork.locator('.dialog-error')).to_be_visible()
    expect(broken_artwork.locator('#dialog-original')).not_to_be_visible()
    broken_artwork.keyboard.press('Escape')
    broken_artwork.locator('#panel-lens .screenshot').click()
    expect(broken_artwork.locator('.dialog-error')).not_to_be_visible()
    expect(broken_artwork.locator('#dialog-original')).to_be_visible()
    passed('failed artwork displays recovery text and the next screenshot opens')

    motion = page.locator('.motion-toggle')
    expect(motion).to_have_text('Pause motion')
    motion.click()
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    expect(motion).to_have_text('Resume motion')
    assert page.locator('.hero-visual img').evaluate('(image) => getComputedStyle(image).animationDuration') == '0s'
    page.reload(wait_until='networkidle')
    expect(motion).to_have_text('Resume motion')
    motion.click()
    expect(page.locator('html')).to_have_attribute('data-motion', 'on')
    desktop_row = page.locator('.gallery-card').first
    desktop_row.hover()
    page.wait_for_timeout(170)
    assert desktop_row.locator('.index-arrow').evaluate(
        '(arrow) => new DOMMatrix(getComputedStyle(arrow).transform).m41 > 2.8'
    )
    desktop_row.evaluate('(row) => row.blur()')
    passed('project hover animation moves the direction cue without resizing the row')
    page.emulate_media(reduced_motion='reduce')
    expect(motion).to_be_disabled()
    expect(motion).to_have_text('Reduced motion')
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    page.locator('.gallery-card').first.hover()
    assert page.locator('.gallery-card .index-arrow').first.evaluate(
        '(arrow) => getComputedStyle(arrow).transform === "none"'
    )
    page.emulate_media(color_scheme='dark')
    expect(page.locator('body')).to_have_css('color', 'rgb(233, 238, 241)')
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    audit(page, 'desktop dark with reduced motion')
    page.emulate_media(color_scheme='light')
    page.emulate_media(reduced_motion='no-preference')
    expect(motion).to_have_text('Pause motion')
    page.locator('body').hover(position={'x': 10, 'y': 10})
    passed('manual pause persists, resume works, and OS reduced motion takes effect')

    theme = page.locator('.theme-toggle')
    theme.click()
    expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
    expect(theme).to_have_attribute('aria-label', 'Switch to light theme')
    assert page.locator('meta[name="theme-color"]').get_attribute('content') == '#13191E'
    page.reload(wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
    verify_theme(page, False)
    audit(page, 'desktop dark home')
    page.evaluate('scrollTo(0,0)')
    page.screenshot(path=str(capture_dir / 'desktop-dark-home.png'))
    page.emulate_media(color_scheme='light')
    expect(page.locator('html')).to_have_attribute('data-theme', 'dark')
    passed('theme override persists and system updates keep an explicit choice')

    for width, height in (
        (320, 740), (360, 800), (390, 844), (650, 850), (768, 1024),
        (784, 725), (900, 700), (960, 540), (1024, 768), (1440, 900), (1920, 1080),
    ):
        geometry = check_viewport(page, width, height)
        page.evaluate('''async () => {
          await Promise.all([...document.querySelectorAll('.gallery-card img')].map(image => image.decode()));
        }''')
        bounds = page.evaluate('''() => [...document.querySelectorAll('.gallery-card')].map(link => {
          const rect = link.getBoundingClientRect();
          return {top: rect.top, bottom: rect.bottom};
        })''')
        assert all(bounds[i]['top'] < bounds[i + 1]['top'] and bounds[i]['bottom'] <= bounds[i + 1]['top']
                   for i in range(len(bounds) - 1)), (width, bounds)
    passed('11 screen widths from 320px to 1920px, including short landscape, reflow without overflow')

    page.set_viewport_size({'width': 390, 'height': 844})
    page.evaluate('scrollTo(0, 0)')
    mobile_measurement = page.evaluate('''() => Math.round(
      document.querySelector('#panel-myco .contribution').getBoundingClientRect().top -
      document.querySelector('#apps').getBoundingClientRect().top
    )''')
    assert mobile_measurement <= 844, mobile_measurement
    REPORT['distance_mobile_apps_to_myco_contribution_px'] = mobile_measurement
    passed(f'first contribution is {mobile_measurement}px below the work section on a 390px phone')

    page.set_viewport_size({'width': 1440, 'height': 900})
    page.evaluate('scrollTo(0, 0)')
    menu_button = page.locator('.menu-toggle')
    expect(menu_button).not_to_be_visible()
    page.set_viewport_size({'width': 784, 'height': 725})
    check_viewport(page, 784, 725)
    page.evaluate('scrollTo(0, 0)')
    page.goto(BASE + '/#panel-lens', wait_until='networkidle')
    page.screenshot(path=str(capture_dir / 'tablet-lens.png'))
    check_viewport(page, 390, 844)
    page.evaluate('scrollTo(0, 0)')
    theme.click()
    expect(page.locator('body')).to_have_css('color', 'rgb(25, 35, 43)')
    page.screenshot(path=str(capture_dir / 'mobile-light-home.png'))
    theme.click()
    expect(page.locator('body')).to_have_css('color', 'rgb(233, 238, 241)')
    page.screenshot(path=str(capture_dir / 'mobile-dark-home.png'))
    theme.click()
    expect(page.locator('body')).to_have_css('color', 'rgb(25, 35, 43)')
    menu_button.click()
    expect(menu_button).to_have_attribute('aria-expanded', 'true')
    expect(page.locator('.nav-links')).to_be_visible()
    audit(page, 'mobile light with navigation open')
    page.keyboard.press('Escape')
    expect(menu_button).to_be_focused()
    expect(menu_button).to_have_attribute('aria-expanded', 'false')
    menu_button.press('Enter')
    first_nav_link = page.locator('.nav-links a[href="#apps"]')
    expect(first_nav_link).to_be_focused()
    page.keyboard.press('Tab')
    expect(page.locator('.nav-links a[href="#about"]')).to_be_focused()
    page.keyboard.press('Shift+Tab')
    expect(first_nav_link).to_be_focused()
    page.keyboard.press('Enter')
    expect(page).to_have_url(f'{BASE}/#apps')
    expect(menu_button).to_have_attribute('aria-expanded', 'false')
    passed('mobile menu opens, closes with Escape, and follows a focused link')

    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(f'{BASE}/#panel-lens', wait_until='networkidle')
    expect(page.locator('#project-lens')).to_be_in_viewport()
    expect(page.locator('#panel-lens .contribution')).to_be_in_viewport()
    assert page.locator('#panel-lens .compact-body').evaluate('''story => {
      return story.querySelector('h4').compareDocumentPosition(story.querySelector('.contribution')) &
        Node.DOCUMENT_POSITION_FOLLOWING;
    }''')
    passed('direct Lens MyCo link exposes its title and contribution on mobile')

    for width, height in ((320, 575), (390, 844), (960, 680)):
        geometry = check_viewport(page, width, height, '32px')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    passed('200% text enlargement reflows the hero, projects, navigation, and contact')

    page.set_viewport_size({'width': 390, 'height': 844})
    page.goto(BASE, wait_until='networkidle')
    page.locator('#contact').scroll_into_view_if_needed()
    page.screenshot(path=str(capture_dir / 'mobile-light-contact.png'))

    copy_button = page.locator('.copy-email')
    page.evaluate('''() => Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: {writeText: async value => { window.__copiedEmail = value; }}
    })''')
    copy_button.click()
    expect(page.locator('#copy-status')).to_have_text('ajitmauray@gmail.com copied to clipboard.')
    assert page.evaluate('window.__copiedEmail') == 'ajitmauray@gmail.com'
    expect(copy_button).to_have_text('Copied')
    page.evaluate('''() => Object.defineProperty(navigator, 'clipboard', {
      configurable: true,
      value: {writeText: async () => { throw new Error('clipboard denied'); }}
    })''')
    copy_button.click()
    expect(page.locator('#copy-status')).to_have_text('Copy failed. Select the email address below.')
    assert page.locator('#copy-status').is_visible()
    expect(copy_button).to_have_text('Copy email')
    assert page.locator('.contact-details a[href="mailto:ajitmauray@gmail.com"]').is_visible()
    passed('copy success and denial produce visible recovery feedback')

    page.set_viewport_size({'width': 1440, 'height': 900})
    page.goto(f'{BASE}/?direct=1#panel-fincasys', wait_until='load')
    target = page.locator('#panel-fincasys')
    expect(target).to_be_in_viewport(ratio=.15)
    assert target.bounding_box()['y'] >= page.locator('.header').bounding_box()['height']
    passed('direct desktop links land below the sticky header')

    passed('performance entries recorded for the local page load')

    assert context.request.get(f'{BASE}/assets/social-card.png').status == 200
    assert not errors, errors
    assert not missing, missing
    passed('no page errors or missing local assets')

    static = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
    static_page = static.new_page()
    static_page.goto(f'{BASE}/#apps')
    expect(static_page.locator('#apps-heading')).to_be_in_viewport()
    expect(static_page.locator('.nav-links a[href="#apps"]')).to_be_visible()
    expect(static_page.locator('.gallery-card')).to_have_count(len(PROJECTS))
    expect(static_page.locator('.repo-card')).to_have_count(6)
    expect(static_page.locator('.header')).to_have_css('position', 'static')
    for key, _ in PROJECTS:
        artwork = static_page.locator(f'#panel-{key} .screenshot')
        assert artwork.get_attribute('href') == artwork.get_attribute('data-image')
    static_page.locator('.gallery-card[href="#panel-lens"]').click()
    expect(static_page).to_have_url(f'{BASE}/#panel-lens')
    expect(static_page.locator('#panel-lens .contribution')).to_be_visible()
    assert static_page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    passed('navigation, five raw screenshots, contributions, and repositories work without JS')

    touch = browser.new_context(
        viewport={'width': 390, 'height': 844},
        has_touch=True,
        color_scheme='light',
    )
    touch_page = touch.new_page()
    touch_page.goto(BASE, wait_until='networkidle')
    touch_page.locator('.gallery-card[href="#panel-lens"]').tap()
    expect(touch_page).to_have_url(f'{BASE}/#panel-lens')
    expect(touch_page.locator('#panel-lens .contribution')).to_be_in_viewport()
    touch_page.locator('#panel-lens .screenshot').tap()
    expect(touch_page.locator('dialog')).to_be_visible()
    touch_page.locator('.dialog-close').tap()
    expect(touch_page.locator('dialog')).not_to_be_visible()
    touch.close()
    passed('touch taps open a project, show its contribution, and close the screenshot')

    for color, opposite in (('light', 'dark'), ('dark', 'light')):
        first_visit = browser.new_context(
            viewport={'width': 390, 'height': 844},
            color_scheme=color,
        )
        first_page = first_visit.new_page()
        first_page.goto(BASE, wait_until='networkidle')
        expect(first_page.locator('html')).not_to_have_attribute('data-theme', 'light')
        expect(first_page.locator('html')).not_to_have_attribute('data-theme', 'dark')
        if color == 'light':
            assert first_page.locator('body').evaluate('(body) => getComputedStyle(body).color') == 'rgb(25, 35, 43)'
        else:
            assert first_page.locator('body').evaluate('(body) => getComputedStyle(body).color') == 'rgb(233, 238, 241)'
        verify_theme(first_page, color == 'light')
        first_page.emulate_media(color_scheme=opposite)
        verify_theme(first_page, opposite == 'light')
        if opposite == 'light':
            assert first_page.locator('body').evaluate('(body) => getComputedStyle(body).color') == 'rgb(25, 35, 43)'
        else:
            assert first_page.locator('body').evaluate('(body) => getComputedStyle(body).color') == 'rgb(233, 238, 241)'
        first_visit.close()
    passed('first visit follows light and dark system themes and live system changes')

    storage_denied = browser.new_context(viewport={'width': 390, 'height': 844}, color_scheme='light')
    storage_page = storage_denied.new_page()
    storage_page.add_init_script('''Object.defineProperty(window, 'localStorage', {
      configurable: true, get: () => { throw new DOMException('Storage unavailable'); }
    })''')
    storage_page.goto(BASE, wait_until='networkidle')
    storage_page.locator('.theme-toggle').click()
    expect(storage_page.locator('html')).to_have_attribute('data-theme', 'dark')
    storage_page.locator('.motion-toggle').click()
    expect(storage_page.locator('html')).to_have_attribute('data-motion', 'off')
    storage_denied.close()
    passed('theme and motion toggles still work when browser storage is denied')

    resume_page = context.new_page()
    resume_page.goto(f'{BASE}/resume.html', wait_until='networkidle')
    expect(resume_page.locator('main.resume h1')).to_have_text('Ajit Kumar Maurya')
    expect(resume_page.locator('.actions a.download')).to_have_attribute('href', 'assets/ajit-kumar-maurya-profile.pdf')
    resume_page.evaluate('window.print = () => { window.__printRequested = true; }')
    resume_page.locator('.actions button').click()
    assert resume_page.evaluate('window.__printRequested')
    resume_page.set_viewport_size({'width': 320, 'height': 740})
    assert resume_page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    passed('readable résumé page, print action, PDF link, and narrow viewport')

    audit(resume_page, 'mobile résumé')
    page.goto(BASE, wait_until='networkidle')
    verify_geometry(page)
    verify_large_text_navigation(page)
    verify_copy_retries(page)
    page.set_viewport_size({'width':1440, 'height':900})
    verify_target_motion(page)
    verify_image_entrance(browser)
    verify_input_and_assets(browser)
    assert not errors and not missing, (errors, missing)
    context.close()
    browser.close()

(output_dir / 'results.json').write_text(json.dumps(REPORT, indent=2) + '\n')
print(f"Completed {len(REPORT['passed'])} check groups. Results in {output_dir}")
