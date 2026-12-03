"""Compare two locally served portfolio snapshots under the same cold mobile profile.

Run with BASELINE_URL CANDIDATE_URL. JSON on stdout includes all six runs.
"""
import argparse
import json
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def measure(browser, url):
    context = browser.new_context(viewport={'width': 390, 'height': 844},
                                  device_scale_factor=3, is_mobile=True, has_touch=True,
                                  color_scheme='light', reduced_motion='no-preference')
    try:
        page = context.new_page()
        cdp = context.new_cdp_session(page)
        cdp.send('Network.enable')
        cdp.send('Network.setCacheDisabled', {'cacheDisabled': True})
        cdp.send('Network.emulateNetworkConditions', {
            'offline': False, 'latency': 150, 'downloadThroughput': 200000,
            'uploadThroughput': 93800, 'connectionType': 'cellular4g',
        })
        cdp.send('Emulation.setCPUThrottlingRate', {'rate': 4})
        page.add_init_script("""window.metrics = {lcp: null, shifts: []};
            new PerformanceObserver(list => {
                for (const entry of list.getEntries()) metrics.lcp = entry.startTime;
            }).observe({type:'largest-contentful-paint', buffered:true});
            new PerformanceObserver(list => {
                for (const entry of list.getEntries()) {
                    if (!entry.hadRecentInput) metrics.shifts.push([entry.startTime, entry.value]);
                }
            }).observe({type:'layout-shift', buffered:true});""")
        page.goto(url, wait_until='networkidle')
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(1200)
        result = page.evaluate("""() => ({
            ...metrics,
            images: performance.getEntriesByType('resource')
                .filter(entry => /[.](webp|avif|png|jpg)$/i.test(new URL(entry.name).pathname))
                .map(entry => ({path: new URL(entry.name).pathname, bytes: entry.transferSize}))
        })""")
        start = previous = -5000
        score = maximum = 0
        for time, shift in result.pop('shifts'):
            if time - start >= 5000 or time - previous >= 1000:
                start, score = time, 0
            score += shift
            maximum = max(maximum, score)
            previous = time
        result['cls'] = maximum
        result['image_bytes'] = sum(entry['bytes'] for entry in result['images'])
        assert result['lcp'] is not None and result['image_bytes'] > 0
        return result
    finally:
        context.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline_url')
    parser.add_argument('candidate_url')
    args = parser.parse_args()
    for url in (args.baseline_url, args.candidate_url):
        if urlsplit(url).hostname not in ('localhost', '127.0.0.1', '::1'):
            parser.error('Use a local static server for both snapshots.')
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        runs = []
        for number in range(1, 4):
            for label, url in [('before', args.baseline_url), ('after', args.candidate_url)]:
                runs.append({'run': number, 'snapshot': label, **measure(browser, url)})
        print(json.dumps({'browser': browser.version, 'runs': runs}, indent=2))
        browser.close()
