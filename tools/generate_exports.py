"""Regenerate the sharing PNG and downloadable tagged PDF from their HTML sources.
Start the local server and install Playwright first. Set PORTFOLIO_CHROMIUM_EXECUTABLE
to use a system Chromium instead of Playwright's managed browser.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    options = {}
    if executable := os.environ.get('PORTFOLIO_CHROMIUM_EXECUTABLE'):
        options['executable_path'] = executable
    browser = p.chromium.launch(**options)
    page = browser.new_page(viewport={'width':1200,'height':630},device_scale_factor=1)
    page.goto('http://127.0.0.1:8000/assets/social-card.html',wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    page.locator('.share-image img').evaluate('(image) => image.decode()')
    page.screenshot(path=str(ROOT/'assets/social-card.png'))
    page.goto('http://127.0.0.1:8000/resume.html',wait_until='networkidle')
    page.evaluate('document.fonts.ready')
    page.pdf(path=str(ROOT/'assets/ajit-kumar-maurya-profile.pdf'),format='A4',print_background=True,tagged=True,outline=True)
    browser.close()
print('Generated social-card.png and tagged professional profile PDF.')
