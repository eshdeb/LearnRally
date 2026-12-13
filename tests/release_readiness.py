"""Regression tests for acceptance corrections. DOM/substitute storage, not real persistence."""
import os,json
from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html_fixture().replace('<head>','<head><script>const testStore={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>',1))
 page.evaluate('data.welcomeSeen=true;data.sound=false;data.music=false;save();goHome()')
 page.evaluate('''for(let i=0;i<270;i++){let a={prompt:'Number '+i,answer:String(i),kind:'number'};lr15Add('bonds',1,1,'independent',false,a)}''')
 assert page.evaluate('Object.keys(lr15Data().revision).length')<=250
 assert page.evaluate('Object.entries(lr15Data().revision).every(([k,v])=>lrReleaseValidRevision(v,k))')
 assert page.evaluate('!!lr3Validate(JSON.parse(JSON.stringify(data)))')
 assert page.evaluate('''(()=>{let d=JSON.parse(JSON.stringify(data)),k=Object.keys(d.masteryPilot.revision)[0];d.masteryPilot.revision[k].due='not a date';try{lr3Validate(d);return false}catch{return true}})()''')
 assert page.evaluate('''(()=>{let d=JSON.parse(JSON.stringify(data)),k=Object.keys(d.masteryPilot.revision)[0];d.masteryPilot.revision[k].q.options=["wrong","other"];try{lr3Validate(d);return false}catch{return true}})()''')
 # Directly use the backup UI to verify rejected imports do not modify the saved record.
 raw=page.evaluate('testStore[key]');d=json.loads(raw);k=next(iter(d['masteryPilot']['revision']));d['masteryPilot']['revision'][k]['step']=99
 page.evaluate('lr15Backup()');page.locator('#lrRestore').set_input_files({'name':'invalid.json','mimeType':'application/json','buffer':json.dumps({'format':'learnrally-backup-v1','data':d}).encode()});page.get_by_text('Could not restore: Invalid KS1 revision record').wait_for();assert page.evaluate('testStore[key]')==raw
 assert not errors,errors;print('PASS KS1 retention queue cap, malformed dates/options/steps rejected, failed restore leaves previous record untouched (substitute storage).');b.close()
