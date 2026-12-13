from playwright.sync_api import sync_playwright
import os
BASE=os.getenv('LR_TEST_URL','http://127.0.0.1:8765/LearnRally/')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE,wait_until='load');
    if page.locator('#lrProfileSkip').count():page.locator('#lrProfileSkip').tap()
    page.wait_for_selector('#lrAcademy');print('homepage OK')
    page.evaluate("data.sound=false;data.music=false;save()")
    page.locator('#lrAcademy').tap();page.locator('[data-lesson=bonds]').last.tap();page.locator('#lrGuided').tap()
    page.locator('#lrInput').fill('0');page.locator('#lrSubmit').tap();page.locator('#lrNext').tap();page.locator('#lrDone').tap();page.locator('#lrInd').tap()
    for i in range(5):
        text=page.locator('.lr15 h2').inner_text();import re
        n,total=map(int,re.findall(r'\d+',text));page.locator('#lrInput').fill(str(total-n) if i else '0');page.locator('#lrSubmit').tap();page.locator('#lrNext').tap()
    assert page.evaluate("lr15State('bonds').n")==5
    assert page.evaluate("lr15State('bonds').c")==4
    assert page.evaluate("Object.values(lr15Data().revision).some(x=>x.id==='bonds')")
    print('lesson, guided separation, independent results and revision OK')
    page.locator('#lrDone').tap();page.locator('#lrBooks').tap();page.locator('[data-book="0"]').tap()
    for i in range(3):page.locator('#lrPageNext').tap()
    page.locator('[data-lr-choice]').first.tap();page.locator('#lrNext').tap();page.locator('[data-lr-choice]').first.tap();page.locator('#lrNext').tap();page.locator('#lrDone').tap()
    print('interactive book OK')
    page.evaluate('parent()');page.locator('#lrInsights').tap();assert 'Number bonds' in page.locator('#app').inner_text();page.select_option('#lrSkill','bonds');print('Insights OK')
    page.evaluate('parent()');page.locator('#lrSchool').tap();page.locator('#lrAssign').tap();assert page.locator('[data-assigned]').count()==1;print('local assignment OK')
    page.evaluate('goHome()');page.locator('#gpLaunch').tap();page.locator('#gpStart').tap();page.locator('[data-target]').first.tap();assert page.evaluate("lr15Data().events.some(e=>e.mode==='race')");print('Grand Prix evidence OK')
    page.evaluate('goHome()');page.locator('#wpOpen').tap();assert 'weekly learning plan' in page.locator('#app').inner_text();print('weekly planner OK')
    page.evaluate('ntsHub()');page.select_option('#bankCount','100');page.locator('#bankStart').tap();assert page.evaluate('ntsState.qs.length')==100;print('100 question practice OK')
    page.evaluate('goHome()');page.wait_for_function('navigator.serviceWorker.controller !== null',timeout=20000);print('service worker controlled')
    page.reload(wait_until='load');assert page.evaluate("lr15State('bonds').c")==4;print('reload preserves new data')
    ctx.set_offline(True);page.reload(wait_until='load');page.locator('#lrAcademy').tap();assert page.locator('#lrBooks').count()==1;print('offline reload and academy OK');ctx.set_offline(False)
    page.evaluate('goHome()')
    for width in (320,390,768,1024):
        page.set_viewport_size({'width':width,'height':900});page.evaluate('goHome()');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'overflow home {width}'
        page.evaluate('lr15Menu()');assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),f'overflow academy {width}'
    print('responsive widths OK')
    assert not errors,errors
    browser.close();print('PASS: smoke suite')
