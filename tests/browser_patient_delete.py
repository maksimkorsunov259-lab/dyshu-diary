import os
from playwright.sync_api import sync_playwright, expect
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);c=b.new_context(viewport={'width':320,'height':780});t=c.new_page();dialogs=[];accept=[False]
 t.on('dialog',lambda d:(dialogs.append(d.message),d.accept() if accept[0] else d.dismiss()))
 t.goto(os.environ.get('APP_URL','http://127.0.0.1:8055/dyshu-diary/'));expect(t.locator('#pf-add')).to_be_enabled()
 def ready():t.wait_for_function('async()=>await DyshuUpdate.prepare()')
 ready()
 def add(who,vals):
  t.locator('#pf-profile').select_option(who);ready();t.locator('#pf-add').click()
  for i,v in enumerate(vals,1):t.locator('#pf-a'+str(i)).fill(str(v))
  t.locator('#pf-save').click();expect(t.locator('#pf-graph-panel')).to_be_visible();ready()
 add('adult',[300,310,320]);add('child',[200,210,220]);t.locator('#pf-profile').select_option('adult');ready()
 t.locator('#pf-patients').click();ready();expect(t.locator('dialog.family-patients-dialog')).to_be_visible()
 assert t.evaluate('document.documentElement.scrollWidth <= innerWidth')
 dlg=t.locator('dialog.family-patients-dialog')
 assert 'Мой дневник' not in t.locator('#pf-profile').inner_text()
 assert 'Дневник ребёнка' not in t.locator('#pf-profile').inner_text()
 dlg.get_by_role('button',name='Добавить пациента').click()
 dlg.locator('input[name=name]').fill('Вымышленный пациент')
 birth=t.evaluate("()=>String(new Date().getFullYear()-10)+'-01-01'")
 dlg.locator('input[name=dob]').fill(birth)
 dlg.get_by_role('button',name='Создать профиль').click()
 expect(t.locator('#pf-profile')).to_contain_text('Вымышленный пациент, 1 января '+birth[:4]+' г.')
 assert '·' not in t.locator('#pf-profile').inner_text()
 expect(t.locator('#pf-profile option[value=adult]')).to_have_text('Профиль 1 (имя не указано)')
 expect(t.locator('#pf-profile')).to_have_value('adult')
 expect(dlg).to_be_visible()
 new_row=dlg.locator('article').filter(has=t.get_by_role('heading',name='Вымышленный пациент'))
 expect(new_row).to_contain_text('Дата рождения: 1 января '+birth[:4]+' г.')
 accept[0]=True;new_row.get_by_role('button',name='Удалить профиль').click();expect(new_row).to_have_count(0)
 accept[0]=False

 t.locator('[data-patient-delete=child]').click();assert 'Профиль 2' in dialogs[-1];expect(t.locator('[data-patient-delete=child]')).to_have_count(1);expect(t.locator('#pf-profile')).to_have_value('adult')
 accept[0]=True;t.locator('[data-patient-delete=child]').click();expect(t.locator('.family-patients-status')).to_have_text('Профиль удалён.');expect(t.locator('dialog.family-patients-dialog')).to_be_visible();expect(t.locator('[data-patient-delete=child]')).to_have_count(0);expect(t.locator('#pf-profile')).to_have_value('adult')
 t.reload();ready();expect(t.locator('#pf-today')).to_contain_text('320');t.locator('#pf-patients').click();ready();expect(t.locator('[data-patient-delete=child]')).to_have_count(0)
 t.locator('[data-patient-delete=adult]').click();expect(t.locator('.family-patients-status')).to_have_text('Профиль удалён.');expect(t.locator('.family-patients-list')).to_contain_text('Новый пациент');expect(t.locator('.family-patients-list')).to_contain_text('Измерений: 0; событий: 0')
 b.close()
print('PASS Дышу: named cancellation, isolation, active/last fallback, persistence, 320px')
