"""Check paired fields even when only one label wraps."""
import os
from playwright.sync_api import expect, sync_playwright

URL = os.getenv('APP_URL', 'http://127.0.0.1:8055/dyshu-diary/')
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH', '/usr/bin/chromium'), args=['--no-sandbox'])
    p = b.new_page(viewport={'width': 390, 'height': 844})
    p.on('dialog',lambda d:d.accept())
    p.goto(URL)
    p.set_default_timeout(6000)
    expect(p.locator('#pf-loading')).to_be_hidden()

    def aligned(first, second, width):
        a, b = p.evaluate('ids => ids.map(id => {const e=document.getElementById(id); return e.getClientRects().length ? e.getBoundingClientRect().toJSON():null})', [first, second])
        assert a and b, (first, second, width)
        for coordinate in ('y', 'height', 'width'):
            assert abs(a[coordinate]-b[coordinate]) <= 1, (first, second, width, coordinate, a, b)
        assert a['x'] + a['width'] <= b['x']
        assert a['height'] >= 44
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), width

    for width in (320, 375, 390, 430, 1440):
        p.set_viewport_size({'width': width, 'height': 844})
        p.locator('.pf-tabs [data-screen=report]').click()
        p.locator('#pf-control-new').click()
        expect(p.locator('#pf-control-panel')).to_be_visible()
        aligned('pf-control-date', 'pf-control-age', width)
        p.locator('#pf-control-age').fill('31')
        expect(p.locator('#pf-control-age')).to_have_value('31')
        p.locator('.pf-tabs [data-screen=settings]').click()
        aligned('pf-age', 'pf-height', width)
        aligned('pf-green', 'pf-red', width)
        p.locator('.pf-tabs [data-screen=graph]').click()
        p.locator('#pf-add').click()
        aligned('pf-date', 'pf-slot', width)
        expect(p.locator('#pf-event-time-label')).to_be_hidden()
        p.locator('.pf-tabs [data-screen=graph]').click()

    p.set_viewport_size({'width': 390, 'height': 844})
    p.locator('.pf-tabs [data-screen=report]').click()
    p.locator('#pf-control-new').click()
    p.add_style_tag(content='#pf-demo label,#pf-demo input{font-size:20px}')
    aligned('pf-control-date', 'pf-control-age', '390 with enlarged text')
    b.close()
print('PASS: paired labels and controls align at 320/375/390/430/1440 and with larger type')
