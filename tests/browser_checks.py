"""Run against a local static server with Playwright Chromium installed.

Set PORTFOLIO_BROWSER to run in another installed Playwright engine.
PORTFOLIO_URL overrides the default URL. AXE_PATH optionally enables axe-core.
"""
import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get('PORTFOLIO_URL', 'http://127.0.0.1:8000').rstrip('/')
AXE_PATH = os.environ.get('AXE_PATH')
ENGINE = os.environ.get('PORTFOLIO_BROWSER', 'chromium')
PROJECTS = ('myco', 'lens', 'society', 'fincasys', 'association')
REPORT = {'browser': ENGINE, 'passed': [], 'accessibility': []}


def passed(name):
    REPORT['passed'].append(name)
    print('PASS:', name)


def audit(page, state):
    if not AXE_PATH:
        return
    page.add_script_tag(path=AXE_PATH)
    result = page.evaluate('''() => axe.run(document, {runOnly: {
        type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice']
    }})''')
    findings = [
        {'id': violation['id'], 'nodes': [node['target'] for node in violation['nodes']]}
        for violation in result['violations']
    ]
    REPORT['accessibility'].append({'state': state, 'violations': findings})
    assert not findings, findings
    passed(f'axe accessibility, {state}')


def set_gallery_position(page, progress):
    page.locator('.gallery-track').evaluate('''(track, progress) => {
        const stage = track.querySelector('.gallery-stage');
        const top = parseFloat(getComputedStyle(stage).top);
        const distance = track.offsetHeight - stage.offsetHeight;
        scrollTo({top: scrollY + track.getBoundingClientRect().top - top + distance * progress,
                  behavior: 'instant'});
    }''', progress)


with sync_playwright() as playwright:
    browser = getattr(playwright, ENGINE).launch(timeout=20000)
    context = browser.new_context(
        viewport={'width': 1440, 'height': 900},
        permissions=['clipboard-read', 'clipboard-write'] if ENGINE == 'chromium' else [],
    )
    page = context.new_page()
    errors = []
    missing = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.on('response', lambda response: (
        missing.append(response.url) if response.url.startswith(BASE) and response.status >= 400 else None
    ))
    assert page.goto(BASE, wait_until='networkidle').status == 200
    assert page.locator('h1').count() == 1
    assert page.locator('main > section').count() == 7
    assert page.locator('.gallery-card').count() == len(PROJECTS)
    assert page.locator('.product').count() == len(PROJECTS)
    assert page.locator('.repo-card').count() == 6
    assert page.locator('.hero-visual img').evaluate('(img) => img.naturalWidth > 0')
    passed('hero, portfolio sections, five projects, and six open-source entries render')

    ids = page.locator('[id]').evaluate_all('(elements) => elements.map(element => element.id)')
    assert len(ids) == len(set(ids)), 'Duplicate IDs'
    for link in page.locator('a[href^="#"]').all():
        assert link.get_attribute('href')[1:] in ids
    for anchor in ['top', 'main', 'apps', 'work', 'about', 'repositories', 'contact', *(
        f'panel-{project}' for project in PROJECTS
    )]:
        assert anchor in ids
    for link in page.locator('a[download]').all():
        response = context.request.get(f"{BASE}/{link.get_attribute('href')}")
        assert response.status == 200 and response.body().startswith(b'%PDF')
    for link in page.locator('a[target="_blank"]').all():
        assert 'noopener' in link.get_attribute('rel')
    passed('section links, public anchors, PDF downloads, and external-link attributes')

    expect(page.locator('html')).to_have_class('js gallery-motion')
    stage = page.locator('.gallery-stage')
    card = page.locator('.gallery-card').nth(2)
    set_gallery_position(page, .05)
    expect(page.locator('.gallery-count')).to_have_text('01 / 05')
    original_top = stage.bounding_box()['y']
    original_transform = card.evaluate('(element) => getComputedStyle(element).transform')
    set_gallery_position(page, .52)
    expect(page.locator('.gallery-count')).to_have_text('03 / 05')
    assert abs(stage.bounding_box()['y'] - original_top) < 2
    assert original_transform != card.evaluate('(element) => getComputedStyle(element).transform')
    expect(card.locator('img')).to_have_js_property('complete', True)
    assert card.locator('img').evaluate('(img) => img.naturalWidth > 0')
    audit(page, 'desktop animated gallery')
    card.focus()
    card.press('Enter')
    expect(page).to_have_url(f'{BASE}/#panel-society')
    expect(page.locator('#panel-society')).to_be_focused()
    passed('desktop gallery pins and advances in 3D with native scroll and keyboard navigation')

    for project in PROJECTS:
        artwork = page.locator(f'#panel-{project} [data-image]')
        artwork.click()
        expect(page.locator('dialog')).to_be_visible()
        assert page.locator('#dialog-original').get_attribute('href') == artwork.get_attribute('href')
        expect(page.locator('#dialog-image')).to_have_js_property('complete', True)
        assert page.locator('#dialog-image').evaluate('(img) => img.naturalWidth > 0')
        page.keyboard.press('Escape')
        expect(page.locator('dialog')).not_to_be_visible()
        expect(artwork).to_be_focused()
    page.locator('.copy-email').click()
    expect(page.locator('#copy-status')).to_have_text('ajitmauray@gmail.com copied to clipboard.')
    if ENGINE == 'chromium':
        assert page.evaluate('navigator.clipboard.readText()') == 'ajitmauray@gmail.com'
    passed('all five official screenshots, Escape, restored focus, and copy email')

    def check_gallery_geometry(width, height, font_size):
        page.set_viewport_size({'width': width, 'height': height})
        page.locator('html').evaluate('(html, size) => html.style.fontSize = size', font_size)
        for progress in (.02, .24, .46, .67, .98):
            set_gallery_position(page, progress)
            bounds = stage.evaluate('''async (stage) => {
                await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                const toolbar = stage.querySelector('.gallery-toolbar').getBoundingClientRect();
                const grid = stage.querySelector('.gallery-grid');
                const canvas = grid.getBoundingClientRect();
                const activeCard = grid.querySelector('[data-current]');
                const active = activeCard.getBoundingClientRect();
                return {
                    toolbarOverlapsCanvas: toolbar.bottom > canvas.top + 1,
                    reachable: activeCard.contains(document.elementFromPoint(
                        active.left + active.width / 2, active.top + active.height / 2
                    )),
                    clippedCards: [...grid.children].filter(card => {
                        const rect = card.getBoundingClientRect();
                        return rect.top < canvas.top - 1 || rect.bottom > canvas.bottom + 1;
                    }).map(card => card.hash),
                };
            }''')
            assert not bounds['toolbarOverlapsCanvas'], (width, height, font_size)
            assert bounds['reachable'], (width, height, progress)
            assert not bounds['clippedCards'], (width, height, font_size, progress, bounds['clippedCards'])

    check_gallery_geometry(1920, 575, '')
    check_gallery_geometry(784, 725, '')
    check_gallery_geometry(960, 680, '22px')
    page.locator('html').evaluate("(html) => html.style.removeProperty('font-size')")
    page.set_viewport_size({'width': 1440, 'height': 900})
    passed('gallery cards stay within the canvas on short screens and at enlarged text sizes')

    set_gallery_position(page, .46)
    motion = page.locator('.motion-toggle')
    motion.click()
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    assert stage.evaluate('(element) => getComputedStyle(element).position') == 'relative'
    expect(motion).to_have_text('Resume motion')
    page.reload(wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    expect(motion).to_have_text('Resume motion')
    motion.click()
    expect(page.locator('html')).to_have_attribute('data-motion', 'on')
    assert stage.evaluate('(element) => getComputedStyle(element).position') == 'sticky'
    page.emulate_media(reduced_motion='reduce')
    expect(motion).to_be_disabled()
    expect(page.locator('html')).to_have_attribute('data-motion', 'off')
    assert stage.evaluate('(element) => getComputedStyle(element).position') == 'relative'
    audit(page, 'desktop dark with reduced motion')
    passed('pause, resume, and live OS motion changes switch to a static grid')

    theme = page.locator('.theme-toggle')
    theme.click()
    expect(theme).to_have_attribute('aria-label', 'Switch to dark theme')
    page.reload(wait_until='networkidle')
    expect(page.locator('html')).to_have_attribute('data-theme', 'light')
    audit(page, 'desktop light')
    passed('light theme applies and survives reload')

    for width, height in [(320, 740), (360, 800), (390, 844), (768, 1024), (1024, 768), (1920, 1080)]:
        page.set_viewport_size({'width': width, 'height': height})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Horizontal overflow at {width}px'
    page.set_viewport_size({'width': 390, 'height': 844})
    menu = page.locator('.menu-toggle')
    menu.click()
    expect(menu).to_have_attribute('aria-expanded', 'true')
    audit(page, 'mobile light with open navigation')
    page.keyboard.press('Escape')
    expect(menu).to_be_focused()
    expect(menu).to_have_attribute('aria-expanded', 'false')
    menu.press('Enter')
    first_link = page.locator('.nav-links a[href="#apps"]')
    page.keyboard.press('Alt+Tab' if ENGINE == 'webkit' else 'Tab')
    expect(first_link).to_be_focused()
    page.keyboard.press('Enter')
    expect(menu).to_have_attribute('aria-expanded', 'false')
    expect(page).to_have_url(f'{BASE}/#apps')
    expect(page.locator('#apps')).to_be_focused()
    page.emulate_media(reduced_motion='no-preference')
    assert stage.evaluate('(element) => getComputedStyle(element).position') == 'relative'
    expect(motion).to_be_visible()
    expect(motion).to_be_enabled()
    passed('responsive layouts from 320px to 1920px, mobile gallery and menu')

    for width, height in [(320, 575), (960, 680)]:
        page.set_viewport_size({'width': width, 'height': height})
        page.locator('html').evaluate("(html) => html.style.fontSize = '32px'")
        expect(menu).to_be_visible()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        expect(stage).to_have_css('position', 'relative')
        assert page.locator('.gallery-card').evaluate_all('''cards => cards.every(card => {
            const label = card.querySelector('.gallery-card-copy').getBoundingClientRect();
            const bounds = card.getBoundingClientRect();
            return label.top >= bounds.top && label.bottom <= bounds.bottom;
        })''')
    page.locator('html').evaluate("(html) => html.style.removeProperty('font-size')")
    passed('navigation and gallery labels reflow at 200% text size')

    page.set_viewport_size({'width': 1440, 'height': 900})
    page.emulate_media(reduced_motion='no-preference')
    page.goto(f'{BASE}/?direct=1#panel-fincasys', wait_until='load')
    target = page.locator('#panel-fincasys')
    expect(target).to_be_in_viewport(ratio=.15)
    assert target.bounding_box()['y'] >= page.locator('.header').bounding_box()['height']
    passed('direct project links land below the sticky header')

    assert context.request.get(f'{BASE}/assets/social-card.png').status == 200
    assert not errors, errors
    assert not missing, missing
    passed('no JavaScript exceptions or missing local assets')
    artwork_error = context.new_page()
    artwork_error.route('**/myco-screen.jpg', lambda route: route.abort())
    artwork_error.goto(f'{BASE}/#panel-myco')
    artwork_error.locator('#panel-myco [data-image]').click()
    expect(artwork_error.locator('.dialog-error')).to_be_visible()
    expect(artwork_error.locator('#dialog-original')).not_to_be_visible()
    artwork_error.keyboard.press('Escape')
    artwork_error.locator('#panel-lens [data-image]').click()
    expect(artwork_error.locator('.dialog-error')).not_to_be_visible()
    expect(artwork_error.locator('#dialog-original')).to_be_visible()
    passed('screenshot viewer recovers after an image request fails')
    context.close()

    touch = browser.new_context(viewport={'width': 784, 'height': 725}, has_touch=True)
    gallery_page = touch.new_page()
    gallery_page.goto(f'{BASE}/#case-studies')
    back_to_gallery = gallery_page.get_by_role('link', name='Back to project gallery')
    expect(back_to_gallery).to_be_in_viewport()
    positions = back_to_gallery.evaluate('''async link => {
        const frames = [Math.round(scrollY)];
        link.click();
        for (let i = 0; i < 14; i++) {
            await new Promise(resolve => requestAnimationFrame(resolve));
            frames.push(Math.round(scrollY));
        }
        return frames;
    }''')
    assert len(set(positions)) >= 4, positions
    expect(gallery_page).to_have_url(f'{BASE}/#project-gallery')
    expect(gallery_page.locator('#project-gallery')).to_be_focused()
    expect(gallery_page.locator('.gallery-toolbar')).to_be_in_viewport()
    passed('case studies link back to the gallery with a smooth native transition')

    for width, height in [(784, 725), (390, 844)]:
        gallery_page.set_viewport_size({'width': width, 'height': height})
        expect(gallery_page.locator('.gallery-stage')).to_have_css('position', 'relative')
        first_card = gallery_page.locator('.gallery-card').first

        def cover_y(center):
            return first_card.evaluate('''async (card, center) => {
                const box = card.getBoundingClientRect();
                scrollTo({top: scrollY + box.top + box.height / 2 - innerHeight * center,
                          behavior: 'instant'});
                await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
                const cover = card.querySelector('img');
                return new DOMMatrix(getComputedStyle(cover).transform).m42;
            }''', center)

        assert abs(cover_y(.73) - cover_y(.33)) > 10, (width, height)
    gallery_page.emulate_media(reduced_motion='reduce')
    expect(gallery_page.locator('.motion-toggle')).to_be_disabled()
    expect(first_card.locator('img')).to_have_css('transform', 'none')
    passed('scroll moves gallery images on touch screens, with a still reduced-motion layout')
    touch.close()

    phone = browser.new_context(**playwright.devices['iPhone 13'])
    mobile_page = phone.new_page()
    mobile_page.goto(BASE, wait_until='load')
    hero = mobile_page.locator('.hero-visual img')
    assert hero.evaluate("(image) => new URL(image.currentSrc).pathname.endsWith('/hero-960.webp')")
    for project, cover in zip(PROJECTS, mobile_page.locator('.gallery-card img').all()):
        cover.scroll_into_view_if_needed()
        assert cover.evaluate('''async (image, name) => {
            await image.decode();
            return image.naturalWidth === 720 &&
                new URL(image.currentSrc).pathname.endsWith('/' + name + '-mobile.webp');
        }''', project)
    case_cover = mobile_page.locator('#panel-myco .product-cover')
    case_cover.scroll_into_view_if_needed()
    assert case_cover.evaluate('(image) => image.currentSrc') == mobile_page.locator('.gallery-card img').first.evaluate('(image) => image.currentSrc')
    passed('high-density phones load smaller WebP images for the hero, gallery, and case studies')
    phone.close()

    static = browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
    page = static.new_page()
    page.goto(f'{BASE}/#apps')
    heading = page.locator('#apps-heading')
    expect(heading).to_be_in_viewport()
    assert heading.bounding_box()['y'] >= 0
    assert page.locator('.header').evaluate("(header) => getComputedStyle(header).position") == 'static'
    expect(page.locator('.nav-links a[href="#apps"]')).to_be_visible()
    expect(page.locator('.gallery-card')).to_have_count(len(PROJECTS))
    expect(page.locator('.repo-card')).to_have_count(6)
    page.locator('.gallery-card[href="#panel-lens"]').click()
    expect(page).to_have_url(f'{BASE}/#panel-lens')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    passed('navigation, gallery links, and repositories work without JavaScript')
    browser.close()

suffix = '' if ENGINE == 'chromium' else f'-{ENGINE}'
Path(f'/tmp/portfolio-browser-results{suffix}.json').write_text(json.dumps(REPORT, indent=2))
print(f"Completed {len(REPORT['passed'])} check groups.")
