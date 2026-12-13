from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
from inline_fixture import html_fixture
html=html_fixture()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    page=ctx.new_page(); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    # A deterministic in-memory Storage substitute for DOM tests only, not a persistence claim.
    setup='''<script>let testStore={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>testStore[k]||null,setItem:(k,v)=>testStore[k]=v,removeItem:k=>delete testStore[k]}});window.testSpoken=[];Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:'en-GB',localService:true,voiceURI:'uk-test',name:'Test voice'}],cancel(){},resume(){},addEventListener(){},speak(u){testSpoken.push(u.text)}}});window.SpeechSynthesisUtterance=function(t){this.text=t};</script>'''
    def load(initial=None):
        script=setup if initial is None else setup.replace('let testStore={};','let testStore='+json.dumps({'ks1-learning-rally-v3':json.dumps(initial)})+';')
        page.set_content(html.replace('<head>','<head>'+script,1),wait_until='load')
    load();page.wait_for_selector('#lrName',timeout=10000)
    for w in [320,390,768,1024]:
        page.set_viewport_size({'width':w,'height':900});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),w
    page.locator('#lrName').fill('Alex');page.select_option('#lrAge','6');page.select_option('#lrYear','2');page.locator('#lrProfileForm button[type=submit]').tap()
    assert page.evaluate('data.nickname')=='Alex' and page.evaluate('data.learnerAge')=='6' and page.evaluate('wpSettings().year')==2
    assert 'Hello, Alex!' in page.evaluate('testSpoken.at(-1)')
    assert 'Alex' in page.locator('.rally-hero h1').inner_text()
    page.evaluate("say('Brilliant! You are amazing!')");assert 'Alex' in page.evaluate('testSpoken.at(-1)')
    page.evaluate("data.praiseVoice=false;testSpoken=[];say('Good try! Have another go.')");assert page.evaluate('testSpoken.length')==0
    page.evaluate("say('What is two plus three?',true)");assert page.evaluate('testSpoken.at(-1)')=='What is two plus three?'
    page.evaluate('data.stars=42;save()');page.locator('#lrProfileOpen').tap();page.locator('#lrName').fill('Jamie');page.locator('#lrProfileForm button[type=submit]').tap();assert page.evaluate('data.stars')==42
    assert page.evaluate("JSON.parse(localStorage.getItem(key)).nickname")=='Jamie'
    page.evaluate('parent()');page.select_option('#lrPraiseToggle','true');page.select_option('#lrCelebrationStyle','original');assert page.evaluate('data.celebrationStyle')=='original'
    page.evaluate("goHome();gpStart(1,'reading')");assert page.locator('[data-target]').count()>0
    assert not errors,errors
    print('PASS: onboarding, responsive layout, local data writes, edit preserves stars, speech text, mute, settings, reading race (DOM/stub tests)')
    browser.close()
