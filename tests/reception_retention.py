"""DOM simulation; not a real browser storage or offline test."""
from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html_fixture().replace('<head>','<head><script>const testStore={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>testStore[k]??null,setItem:(k,v)=>testStore[k]=String(v),removeItem:k=>delete testStore[k]}});</script>',1))
 page.evaluate('data.welcomeSeen=true;data.sound=false;data.music=false;save();goHome()')
 page.evaluate('''window.eyQ=lrEYQuestion('count');window.eyS=lrEYFS[0];lrEYRecord(eyS,eyQ,true,true,false)''')
 assert page.evaluate('Object.keys(lrEYQueue()).length')==0
 page.evaluate('lrEYRecord(eyS,eyQ,true,false,false)');key=page.evaluate('eyS[0]+"|"+lr3QuestionKey(eyQ)')
 for step,day in enumerate([1,3,7,14,30]):
  assert page.evaluate('(k)=>lrEYQueue()[k].step',key)==step
  assert page.evaluate('([k,d])=>Math.abs(Date.parse(lrEYQueue()[k].due)-Date.now()-d*864e5)<10000',[key,day])
  page.evaluate('(k)=>lrEYQueue()[k].due=new Date(Date.now()-1000).toISOString()',key)
  assert page.evaluate('lrEYPlan()[0].s[0]')=='count'
  page.evaluate('lrEYRecord(eyS,eyQ,true,false,true)')
 page.evaluate('lrEYRecord(eyS,eyQ,false,false,true)');assert page.evaluate('(k)=>lrEYQueue()[k].step',key)==0
 due=page.evaluate('(k)=>lrEYQueue()[k].due',key);page.evaluate('lrEYRecord(eyS,eyQ,true,false,true)');assert page.evaluate('(k)=>lrEYQueue()[k].due',key)==due
 page.evaluate('(k)=>lrEYQueue()[k].due=new Date(Date.now()-1000).toISOString()',key);page.evaluate('lrEYMenu()')
 page.locator('[data-ey-plan=count]').tap();assert page.locator('.story').inner_text()==page.evaluate('eyQ.prompt');assert 'Retention check' in page.locator('#app').inner_text()
 options=page.evaluate('eyQ.options');answer=page.evaluate('eyQ.answer');page.locator(f'[data-ey-choice="{options.index(answer)}"]').tap();page.locator('#eyNext').tap();page.locator('#eyContinue').tap();assert page.evaluate('(k)=>lrEYQueue()[k].step',key)==1
 assert page.evaluate('lr15Events().length')==0;assert page.evaluate('Object.keys(lr15Data().revision).length')==0
 assert page.evaluate('lrEYState("count").retained');assert page.evaluate('lrEYState("count").unique')==1;assert page.evaluate('lrEYState("count").label')!='Secure in recent practice'
 page.evaluate('lr15Insights()');assert page.get_by_text('Reception practice evidence').count()==1
 assert page.evaluate('(()=>{let d=JSON.parse(JSON.stringify(data));return !!lr3Validate(d)})()')
 assert page.evaluate('(()=>{let d=JSON.parse(JSON.stringify(data));Object.values(d.masteryPilot.receptionRevision)[0].step=99;try{lr3Validate(d);return false}catch{return true}})()')
 assert not errors,errors;print('PASS exact Reception revision, all five intervals, early review preservation, failure reset, independent and guided separation, personalised due priority, separate Insights, invalid backup rejection (DOM/substitute storage)');b.close()
