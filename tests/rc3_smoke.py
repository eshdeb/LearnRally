from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
import json,os
html=html_fixture()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 def load(store):
  script='<script>const testStore='+json.dumps(store)+';Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>'
  page.set_content(html.replace('<head>','<head>'+script,1));page.wait_for_function('typeof lr3Version!=="undefined"')
 legacy={'stars':42,'done':3,'stats':{},'days':{},'stage':'auto','nickname':'Test A','welcomeSeen':True}
 load({'ks1-learning-rally-v3':json.dumps(legacy)})
 assert page.evaluate('data.stars')==42 and page.evaluate('key')=='ks1-learning-rally-v3'
 assert page.evaluate('lr15Books.length')==100
 assert page.evaluate('new Set(lr15Books.map(b=>b.title)).size')==100
 assert page.evaluate('new Set(lr15Books.map(b=>b.pages.join(" "))).size')==100
 assert page.evaluate('lr15Books.every(b=>b.pages.every(Boolean)&&[b.q,b.infer].every(a=>a.length===3&&a[0]&&a[1]&&a[2].length>=2&&new Set([a[1],...a[2]]).size===a[2].length+1))')
 page.evaluate('lr15BookMenu()');assert page.locator('[data-book]').count()==100
 page.select_option('#lr3Genre','poem');assert page.locator('[data-book]').count()==15
 page.locator('[data-book]').last.tap();page.locator('#lrPageNext').tap();assert page.locator('[data-lr-choice]').count()==3
 print('PASS 100 distinct titles and texts, question structure, genre filtering, book navigation (not independent content review)')
 page.evaluate('parent()');page.locator('#lr3Profiles').tap();assert page.locator('[data-switch]').count()==1
 # create second profile in substitute storage; reload fixture with active profile key as a navigation simulation
 store=page.evaluate('testStore');store['learnrally-profile-registry-v1']=json.dumps({'ids':['original','p-1234'],'active':'p-1234'});store['learnrally-profile-v1-p-1234']=json.dumps({'stars':7,'done':0,'stats':{},'days':{},'stage':'auto','welcomeSeen':True,'nickname':'Test B'})
 # new document: avoid redeclaring global lexical bindings
 page.close();page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);page.on('pageerror',lambda e:errs.append(str(e)));load(store)
 assert page.evaluate('data.stars')==7 and page.evaluate('data.nickname')=='Test B'
 page.evaluate('data.stars=9;save()');assert page.evaluate('JSON.parse(testStore["ks1-learning-rally-v3"]).stars')==42
 assert page.evaluate('JSON.parse(testStore[key]).stars')==9
 assert page.evaluate('lr3Validate(JSON.parse(testStore[key])).stars')==9
 assert page.evaluate('(()=>{try{lr3Validate({stars:-1});return false}catch{return true}})()')
 print('PASS legacy key routing and separate profile writes in substitute storage; invalid restore rejected')
 page.evaluate('data.sound=false;data.music=false;wpSettings().englishShare=75;wpSettings().minutes[0]=20;save()')
 assert page.evaluate('wpTasks(0).length')==4
 assert page.evaluate('wpTasks(0).filter(t=>["phonics","spelling","reading","grammar"].includes(t.id)).length')==3
 page.evaluate('lr15Diagnostic()');page.locator('[data-lr4-diag=decoding]').tap();assert page.locator('#lr4Skip').count()==1
 assert 'No hints or marking until the end' in page.locator('#app').inner_text();page.locator('#lr4Skip').tap();assert page.locator('#lr4Skip').count()==1
 assert page.evaluate('lr15Events().length')==0
 # evidence from duplicates on one day cannot be secure, even after 12 correct answers
 page.evaluate('''for(let i=0;i<12;i++)lr15Add('bonds',1,1,'independent',false,{prompt:'1 + ? = 10',answer:'9'})''')
 assert page.evaluate("lr15State('bonds').unique")==1
 assert page.evaluate("lr15State('bonds').label")!='Secure in recent practice'
 page.evaluate('''lr15Data().events=[];lr15Data().revision={};for(let i=0;i<10;i++){lr15Add('bonds',1,1,'independent',false,{prompt:'Test '+i,answer:String(i)});lr15Data().events.at(-1).date=new Date(Date.now()-8*864e5).toISOString()}lr15Add('bonds',1,1,'retention',false,{prompt:'Test 0',answer:'0'});''')
 assert page.evaluate("lr15State('bonds').label")=='Secure in recent practice'
 print('PASS configured subject balance, diagnostic no immediate feedback, repeated answers not secure, delayed retention rule simulation')
 assert not errs,errs
 b.close()
