from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
import json,os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 fixture=html_fixture();store={}
 def load(store):
  page.set_content(fixture.replace('<head>','<head><script>const testStore='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>',1))
  page.wait_for_function('typeof lr4Version!=="undefined"');page.evaluate('data.sound=false;data.music=false;data.welcomeSeen=true;save();goHome()')
 load(store);page.evaluate('lr15Menu()');page.locator('#lr4MathLab').tap()
 for model in ['ten','line','base','array','fraction']:
  page.select_option('#lr4Model',model); assert page.locator('#lr4Visual svg').count()==1;assert page.locator('#lr4Explain').inner_text()
 page.select_option('#lr4Model','ten');page.locator('#lr4A').fill('7');assert page.locator('#lr4Explain').inner_text()=='7 + 3 = 10'
 page.locator('#lr4MathBack').tap();page.locator('#lr4Writing').tap();page.select_option('#lr4Letter','Z');assert page.locator('#lr4Ghost').inner_text()=='Z';page.locator('#lr4NewPrompt').tap();assert 'rainy' in page.locator('#lr4Prompt').inner_text();page.locator('#lr4Clear').tap()
 print('PASS five visual maths models, number bond control, letter model and writing prompt (DOM simulation)')
 page.evaluate('lr15Diagnostic()');page.locator('[data-lr4-diag=bonds]').tap();page.locator('#lr4Skip').tap();page.locator('#lr4Answer').fill('0');page.locator('#lr4Submit').tap();page.locator('#lr4Pause').tap();assert page.evaluate('data.lr4Diagnostic.index')==2;assert page.evaluate('lr15Events().length')==1
 store=page.evaluate('testStore');page.close();page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);page.on('pageerror',lambda e:errors.append(str(e)));load(store);page.evaluate('lr15Diagnostic()');page.locator('#lr4Resume').tap();assert '3/5' in page.locator('#app').inner_text();assert page.evaluate('lr15Events().length')==1
 print('PASS diagnostic skip, pause, resume from substitute storage, no duplicate answered evidence')
 page.evaluate('''window.q4={prompt:'A saved question',answer:'4',kind:'number'};lr15Data().revision[lr4RevisionKey('bonds',q4)]={id:'bonds',q:q4,step:0,due:new Date(Date.now()-864e5).toISOString()};wpRecord().days[0]={tasks:[{id:'arithmetic',skill:'bonds',label:'Bonds',minutes:5}],completed:{}};wpStart(0,0)''');assert 'A saved question' in page.locator('#app').inner_text();page.locator('#lrInput').fill('4');page.locator('#lrSubmit').tap();page.locator('#lrNext').tap();page.locator('#lrDone').tap();assert page.evaluate('lr15Data().revision[lr4RevisionKey("bonds",q4)].step')==1;assert page.evaluate('wpRecord().days[0].completed[0].correct')==1
 print('PASS weekly planner uses actual overdue question and records retention')
 page.evaluate('parent()');page.locator('#lr4Contrast').check();page.select_option('#lr4Size','1.3');assert page.evaluate('document.documentElement.classList.contains("lr4-contrast")');assert page.evaluate('data.lr4Size')==1.3
 page.evaluate('wpAdult()');page.select_option('[data-wp-min="0"]','40');page.locator('#wpSave').tap();assert page.evaluate('wpSettings().minutes[0]')==40
 for w in [320,390,768,1024]:
  page.set_viewport_size({'width':w,'height':900});page.evaluate('lr4MathLab()');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');page.evaluate('lr4Writing()');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 print('PASS comfort settings, 40-minute plan and maths/writing responsive widths');assert not errors,errors;b.close()
