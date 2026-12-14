"""Check the 14-day reference review with synthetic entries and Chromium."""
import os
from datetime import datetime
from playwright.sync_api import expect, sync_playwright

URL = os.getenv('APP_URL', 'http://127.0.0.1:8055/dyshu-diary/')
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv('CHROMIUM_PATH', '/usr/bin/chromium'), args=['--no-sandbox'])
    context = browser.new_context(timezone_id='UTC', viewport={'width': 320, 'height': 780})
    page = context.new_page()
    errors, dialogs = [], []
    page.set_default_timeout(6000)
    allow = False
    page.on('pageerror', lambda error: errors.append(str(error)))

    def dialog(d):
        dialogs.append(d.message)
        d.accept() if allow else d.dismiss()

    page.on('dialog', dialog)

    def date(day):
        page.clock.set_fixed_time(datetime(2026, 12, day, 10))

    def ready():
        expect(page.locator('#pf-loading')).to_be_hidden()
        page.wait_for_function('async () => await DyshuUpdate.prepare()')

    def setting(value, start):
        page.locator('.pf-tabs [data-screen=settings]').click()
        page.locator('#pf-patient-name').fill('Вымышленный пациент')
        page.locator('#pf-age').fill('35')
        page.locator('#pf-sex').select_option('male')
        page.locator('#pf-height').fill('175')
        page.locator('#pf-target').fill(str(value))
        page.locator('#pf-effective').fill(start)
        page.locator('#pf-settings-save').click()
        expect(page.locator('#pf-graph-panel')).to_be_visible()
        ready()

    def entry(day, pef, slot='am'):
        page.locator('#pf-add').click()
        page.locator('#pf-date').fill(f'2026-12-{day:02d}')
        page.locator('#pf-slot').select_option(slot)
        page.locator('#pf-context').select_option('before')
        for i, v in enumerate([pef - 20, pef - 10, pef], 1):
            page.locator(f'#pf-a{i}').fill(str(v))
        page.locator('#pf-save').click()
        expect(page.locator('#pf-graph-panel')).to_be_visible()
        ready()

    def bands(chart, day):
        return page.locator(f'#pf-{chart} [data-date="2026-12-{day:02d}"][data-band="yellow"]').get_attribute('data-boundary')

    date(14)
    page.goto(URL)
    ready()
    expect(page.locator('#pf-reference-review')).to_be_hidden()
    summary = page.locator('#pf-reference-summary')
    expect(summary).to_contain_text('Должная ПСВ не рассчитана')
    expect(summary).to_contain_text('Целевая ПСВ, одобренная врачом: не задана')
    setting(400, '2026-12-01')
    entry(1, 380)
    entry(14, 450)
    expect(page.locator('#pf-reference-review')).to_be_hidden()  # 13 elapsed days
    assert bands('chart', 14) == '320'

    date(15)
    page.reload()
    ready()
    prompt = page.locator('#pf-reference-review')
    button = page.locator('#pf-reference-accept')
    expect(prompt).to_contain_text('максимум 450 л/мин выше цели 400 л/мин')
    assert page.locator('#pf-reference-summary > p').all_inner_texts()[:3] == [
        'Должная ПСВ: 563 л/мин (табличное значение)',
        'Лучшая ПСВ в дневнике: 450 л/мин',
        'Целевая ПСВ, одобренная врачом: 400 л/мин',
    ]
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert bands('chart', 15) == '320'
    button.click()  # cancellation leaves chart and target unchanged
    assert 'целевая ПСВ составит 450 л/мин вместо 400' in dialogs[-1]
    assert bands('chart', 15) == '320'
    expect(button).to_be_visible()

    page.locator('#pf-profile').select_option('child')
    setting(450, '2026-12-01')
    entry(1, 440)
    entry(14, 450)  # equal must not trigger a review
    page.locator("#pf-range-end").fill("2026-12-15")
    expect(prompt).to_be_hidden()
    assert bands('chart', 15) == '360'
    setting(460, '2026-12-01')  # lower maximum must not trigger a review
    expect(prompt).to_be_hidden()
    page.locator('#pf-profile').select_option('adult')
    expect(button).to_be_visible()
    entry(15, 390)   # preserve already recorded readings from the confirmation day
    allow = True
    button.click()
    expect(prompt).to_contain_text('Следующий ориентир врача: 450 л/мин')
    expect(button).to_be_hidden()
    assert bands('chart', 14) == bands('chart', 15) == '320'

    page.reload()  # pending change must survive reload even before its effective date
    ready()
    expect(prompt).to_contain_text('Следующий ориентир врача: 450 л/мин')
    assert bands('chart', 15) == '320'
    date(16)
    page.reload()
    ready()
    expect(page.locator('#pf-reference-summary')).to_contain_text('врачом: 450 л/мин')
    expect(prompt).to_be_hidden()
    assert bands('chart', 14) == bands('chart', 15) == '320'
    assert bands('chart', 16) == '360'
    page.locator('.pf-tabs [data-screen=report]').click()
    assert bands('report-chart', 15) == '320'
    assert bands('report-chart', 16) == '360'
    expect(page.locator('#pf-report-reference')).to_contain_text('Должная ПСВ: 563 л/мин')
    expect(page.locator('#pf-report-reference')).to_contain_text('Лучшая ПСВ в дневнике: 450 л/мин')
    expect(page.locator('#pf-report-reference')).to_contain_text('Целевая ПСВ, одобренная врачом: 450 л/мин')
    expect(page.locator('#pf-report-reference')).to_contain_text('Основа зон на конец периода: 450 л/мин')
    page.locator('#pf-profile').select_option('child')
    expect(page.locator('#pf-personal')).to_have_text('100% от целевой ПСВ, одобренной врачом: 460 л/мин')
    entry(14, 490, 'pm')
    page.locator('#pf-range-end').fill('2026-12-16')
    expect(prompt).to_contain_text('максимум 490 л/мин выше цели 460 л/мин')
    button.click()  # no measurement today: apply today
    expect(page.locator('#pf-reference-summary')).to_contain_text('врачом: 490 л/мин')
    assert bands('chart', 15) == '368'
    assert bands('chart', 16) == '392'
    for width in (390, 1440):
        page.set_viewport_size({'width': width, 'height': 900})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert not errors, errors
    browser.close()
print('PASS: exact 14-day threshold; higher/equal/lower; cancellation; two separate profiles; history, reload and report')
