"""DOM + substitute storage only; not evidence of real browser persistence."""
from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
import json,os
from migration_fixtures import FIXTURES
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def open_fixture(page,store):
  setup='<script>const testStore='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>'
  page.set_content(html_fixture().replace('<head>','<head>'+setup,1))
 legacy={'stars':42,'done':3,'stats':{},'days':{},'stage':'auto','nickname':'Demo','welcomeSeen':True,'sound':False,'music':False}
 open_fixture(page,{'ks1-learning-rally-v3':json.dumps(legacy)})
 assert page.evaluate('data.stars')==42
 page.locator('#eyOpen').tap();assert page.locator('[data-ey]').count()==8
 for path in ['count','subitise','bonds','compare','double','pattern','letter','word']:
  assert page.evaluate('(id)=>Array.from({length:100},()=>lrEYQuestion(id)).every(a=>a.options.includes(a.answer)&&new Set(a.options).size===a.options.length)',path)
 page.locator('[data-ey=count]').tap();page.locator('#eyGuided').tap();page.locator('[data-ey-choice]').first.tap();page.locator('#eyNext').tap();page.locator('#eyContinue').tap()
 for i in range(4):page.locator('[data-ey-choice]').first.tap();page.locator('#eyNext').tap()
 page.locator('#eyContinue').tap();assert page.evaluate('lr15Data().events.filter(e=>e.year===0&&e.assisted).length')==1;assert page.evaluate('lr15Data().events.filter(e=>e.year===0&&!e.assisted).length')==4;assert page.evaluate('lr15Events().length')==0
 for w in [320,390,768,1024]:page.set_viewport_size({'width':w,'height':850});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
 print('PASS eight Reception activity routes, 800 generated item structures, guided/independent evidence separated from KS1, viewport checks (DOM simulation)')
 # Restore backup using actual UI and substitute storage; verify prior recovery copy.
 page.evaluate('lr15Backup()');page.on('dialog',lambda d:d.accept());new={**legacy,'stars':99}
 page.locator('#lrRestore').set_input_files({'name':'fixture.json','mimeType':'application/json','buffer':json.dumps({'format':'learnrally-backup-v1','data':new}).encode()})
 page.wait_for_function('data.stars===99');assert page.evaluate('JSON.parse(testStore[key+"-pre-restore"]).stars')==42
 page.evaluate('lr15Backup()');assert page.get_by_text('Download previous record (private recovery)').count()==1
 page.evaluate('testStore[key]=JSON.stringify({...data,stars:111});data.stars=100;save()');assert page.evaluate('saveError');assert page.evaluate('JSON.parse(testStore[key]).stars')==111;assert page.locator('#lrSaveWarning').count()==1
 print('PASS validated restore recovery snapshot and stale-write protection with substitute storage')
 page.close();page=b.new_page();open_fixture(page,{'ks1-learning-rally-v3':'{"stats":null,"stars":5}'})
 assert page.evaluate('lr3LoadBlocked && saveError');assert page.evaluate('testStore[key]')=='{"stats":null,"stars":5}'
 print('PASS malformed base record not overwritten (substitute storage)')
 for fixture in FIXTURES:
  page.close();page=b.new_page();d=fixture['record'];open_fixture(page,{'ks1-learning-rally-v3':json.dumps(d)});assert page.evaluate('!saveError');assert page.evaluate('(d)=>Object.entries(d).every(([k,v])=>JSON.stringify(data[k])===JSON.stringify(v))',d),fixture['version']
 print('PASS six synthetic historical blank-schema fixtures, representative stats and stars preserved (substitute storage)');assert not errors,errors;b.close()
