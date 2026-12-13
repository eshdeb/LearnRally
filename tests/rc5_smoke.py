from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
from pathlib import Path
import os,json,re,hashlib
root=Path(__file__).resolve().parents[1];site=root/'site' if (root/'site/index.html').exists() else root
index=json.loads((site/'audio-index.json').read_text());mapping=json.loads((site/'voice-clips.js').read_text().split('Object.freeze(',1)[1].rsplit(');',1)[0]);assert len(mapping)==len(index)==947;assert set(mapping.values())==set(index);assert all((site/f).stat().st_size>0 for f in index);assert (site/'voice-clips.js').stat().st_size<50000
print('PASS 947 local audio paths and index integrity; playback not tested')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_content(html_fixture().replace('<head>','<head><script>const testStore={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>',1));pg.evaluate('data.welcomeSeen=true;data.sound=false;data.music=false;save();goHome()')
 assert pg.evaluate('lr3Distinct("recognition",5).every(x=>x.a.recognitionVersion===1&&!x.a.audio&&x.a.options.includes(x.a.answer))')
 pg.evaluate('lr4DiagnosticStart("recognition")');assert pg.locator('#lr4Dictate').count()==0
 for i in range(5):pg.locator('#lr4Skip').tap()
 assert 'Insufficient evidence' in pg.locator('#app').inner_text();assert pg.evaluate('lr15Events().length')==0;pg.locator('#lr4Finish').tap()
 print('PASS written recognition, all-skipped diagnostic no marks')
 pg.evaluate('lr4MathLab()')
 for model in ['clock','coins','ruler','scale','shape','chart']:
  pg.select_option('#lr4Model',model);assert pg.locator('#lr4Visual svg').count()==1;assert pg.locator('#lr4Explain').inner_text();assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 pg.select_option('#lr4Model','clock');pg.locator('#lr4A').fill('11');pg.locator('#lr4B').fill('4');assert '11:45' in pg.locator('#lr4Explain').inner_text()
 pg.select_option('#lr4Model','coins');pg.locator('#lr4A').fill('3');pg.locator('#lr4B').fill('2');assert '13p' in pg.locator('#lr4Explain').inner_text()
 print('PASS six additional maths models; checked clock and coin calculations')
 pg.evaluate('''window.q5={prompt:'Check 1 + 2',answer:'3',kind:'number'};lr15Add('bonds',1,1,'independent',false,q5)''')
 for step,day in enumerate([1,3,7,14,30]):
  item=pg.evaluate('lr15Data().revision[lr4RevisionKey("bonds",q5)]');assert item['step']==step,item
  assert pg.evaluate('(day)=>Math.abs(Date.parse(lr15Data().revision[lr4RevisionKey("bonds",q5)].due)-Date.now()-day*864e5)<10000',day)
  pg.evaluate('lr15Data().revision[lr4RevisionKey("bonds",q5)].due=new Date(Date.now()-1000).toISOString();lr15Add("bonds",1,1,"retention",false,q5)')
 pg.evaluate('lr15Add("bonds",0,1,"retention",false,q5)');assert pg.evaluate('lr15Data().revision[lr4RevisionKey("bonds",q5)].step')==0
 print('PASS simulated 1/3/7/14/30-day intervals and wrong-answer reset')
 pg.evaluate('lr5Phonics()');pg.locator('[data-lr5-sound]').first.check();assert pg.evaluate('data.lr5SoundPractice.s===true');assert 'not play verified pure phonemes' in pg.locator('#app').inner_text()
 assert not errors,errors;print('PASS parent-supported phonics practice record, no automated mastery claim');b.close()
