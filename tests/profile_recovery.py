"""Corrupted inactive profile regression; real DOM, substitute storage only."""
import os,json
from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html_fixture().replace('<head>','<head><script>const testStore={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>',1))
 page.evaluate('data.welcomeSeen=true;data.sound=false;data.music=false;data.stars=17;save();window.badId="p-111";window.goodId="p-222";lr3StoreRegistry({ids:["original",badId,goodId],active:"original"});testStore[lr3ProfileKey(goodId)]=JSON.stringify(blank());testStore[lr3ProfileKey(badId)]="{unreadable";lr3Profiles()')
 assert page.get_by_text('Unreadable record — export privately before recovery').count()==1
 card=page.locator('#lr3ProfileList > div').nth(1);assert card.locator('[data-switch]').is_disabled();assert not card.locator('[data-export]').is_disabled()
 page.evaluate('window.capture=null;lr15Download=(name,text,type)=>window.capture={name,text,type}')
 card.locator('[data-export]').click();assert page.evaluate('capture.text')=='{unreadable';assert page.evaluate('capture.name')=='learnrally-private-unreadable.txt'
 assert page.evaluate('testStore[lr3ProfileKey(badId)]')=='{unreadable';assert page.evaluate('data.stars')==17;assert page.evaluate('lr3ReadProfile(goodId).stars')==0
 assert page.evaluate('(()=>{try{lr3Activate(badId);return false}catch{return true}})()');assert page.evaluate('lr3Registry().active')=='original';assert not errors,errors
 print('PASS corrupt inactive profile does not block management, cannot activate, raw export preserved; valid learner remains available (substitute storage).');b.close()
