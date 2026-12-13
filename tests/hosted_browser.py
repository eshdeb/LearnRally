"""Real HTTP browser test, no DOM injection or substitute storage. Run from complete archive."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from tempfile import TemporaryDirectory
import os,shutil,sys
from playwright.sync_api import sync_playwright
from migration_fixtures import FIXTURES
import json,re
root=Path(__file__).resolve().parents[1];site=root/'site' if (root/'site/index.html').exists() else root
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with TemporaryDirectory() as tmp:
 dest=Path(tmp)/'LearnRally';dest.mkdir();
 for f in ['index.html','app.js','upgrade.js','pilot.js','final-pilot.js','voice-clips.js','reading-library.js','boot.js','sw.js','manifest.json','icon-192.png','icon-512.png','about.html','privacy.html','accessibility.html','audio-index.json','.nojekyll']: shutil.copy2(site/f,dest/f)
 shutil.copytree(site/'audio',dest/'audio')
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=tmp));Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/LearnRally/'
 try:
  with sync_playwright() as p:
   for engine in os.getenv('LR_BROWSERS','chromium').split(','):
    typ=getattr(p,engine);opts={'headless':True}
    if engine=='chromium':
     opts['args']=['--no-sandbox']
     if os.getenv('CHROMIUM'):opts['executable_path']=os.environ['CHROMIUM']
    with typ.launch(**opts) as browser:
     ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True);page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
     resp=page.goto(url,wait_until='load',timeout=30000);assert resp.status==200
     page.evaluate('''async()=>{
       const r=await navigator.serviceWorker.register('./sw.js');
       await Promise.race([
         navigator.serviceWorker.ready,
         new Promise((_,reject)=>setTimeout(()=>reject(Error('Worker activation timeout: '+(r.installing?.state||r.waiting?.state||r.active?.state||'unknown'))),120000))
       ]);
       return true;
     }''')
     if not page.evaluate('!!navigator.serviceWorker.controller'):
      page.reload(wait_until='load')
     page.wait_for_function('!!navigator.serviceWorker.controller',timeout=120000)
     for fixture in FIXTURES:
      page.evaluate('(d)=>localStorage.setItem("ks1-learning-rally-v3",JSON.stringify(d))',fixture['record']);page.reload(wait_until='load');assert page.evaluate('(d)=>!saveError&&Object.entries(d).every(([k,v])=>JSON.stringify(data[k])===JSON.stringify(v))',fixture['record']),fixture['version']
     page.evaluate('lr15Backup()');
     with page.expect_download() as dl:page.locator('#lrBackup').click()
     exported=json.loads(dl.value.path().read_text());assert exported['format']=='learnrally-backup-v1';assert exported['data']['stars']==FIXTURES[-1]['record']['stars']
     page.on('dialog',lambda d:d.accept());replacement={**FIXTURES[-1]['record'],'stars':77,'welcomeSeen':True};page.locator('#lrRestore').set_input_files({'name':'fixture.json','mimeType':'application/json','buffer':json.dumps({'format':'learnrally-backup-v1','data':replacement}).encode()});page.wait_for_function('data.stars===77');assert page.evaluate('JSON.parse(localStorage.getItem(key+"-pre-restore")).stars')==FIXTURES[-1]['record']['stars']
     page.reload(wait_until='load');assert page.evaluate('data.stars')==77
     page.wait_for_function('typeof lr4Version!=="undefined"');page.evaluate('data.welcomeSeen=true;data.sound=false;data.music=false;data.stars=23;save();goHome()');assert page.evaluate('!saveError');page.reload();assert page.evaluate('data.stars')==23
     ids=page.evaluate('Array.from({length:7},()=>lr3Create())');assert len(set(ids))==7
     for i,id in enumerate(ids):
      page.evaluate('(id)=>{lr3Activate(id)}',id);page.wait_for_function('(id)=>key===lr3ProfileKey(id)',arg=id);assert page.evaluate('data.stars')==0;page.evaluate('(n)=>{data.stars=n;save()}',i+1)
     page.evaluate('lr3Activate("original")');page.wait_for_function('key===lr3LegacyKey');assert page.evaluate('data.stars')==23
     for i,id in enumerate(ids):
      page.evaluate('(id)=>{lr3Activate(id)}',id);page.wait_for_function('(id)=>key===lr3ProfileKey(id)',arg=id);assert page.evaluate('data.stars')==i+1
     page.evaluate('lr3Activate("original")');page.wait_for_function('key===lr3LegacyKey');assert page.evaluate('data.stars')==23
     # Persist actual Reception revision evidence through a real same-origin reload.
     page.evaluate("window.rx=lrEYQuestion('count');lrEYRecord(lrEYFS[0],rx,true,false,false)")
     expected=page.evaluate('JSON.stringify(lrEYQueue())');page.reload(wait_until='load');assert page.evaluate('JSON.stringify(lrEYQueue())')==expected
     assert page.evaluate('lr15Data().events.some(e=>e.year===0&&e.receptionPath==="count"&&!e.assisted)')
     page.wait_for_function('!!navigator.serviceWorker.controller',timeout=120000)
     # After the initial precache, verify a real offline media range and reload.
     ctx.set_offline(True);assert page.evaluate('async()=>{let u=Object.values(VOICE_CLIPS)[0];let r=await fetch(u,{headers:{Range:"bytes=0-31"}});return r.status===206&&(await r.arrayBuffer()).byteLength===32}')
     # Real media element playback while offline. Muted because this is automated;
     # audibility, pronunciation and physical-device installation require human QA.
     page.evaluate('''()=>{let a=document.createElement('audio');a.id='qaOfflineAudio';a.src=Object.values(VOICE_CLIPS)[0];a.muted=true;document.body.append(a);let btn=document.createElement('button');btn.id='qaPlay';btn.textContent='Test offline audio';btn.onclick=()=>a.play().catch(e=>{a.dataset.failure=String(e)});document.body.prepend(btn)}''')
     page.locator('#qaPlay').click();page.wait_for_function('(()=>{let a=document.querySelector("#qaOfflineAudio");return a.currentTime>0||a.ended||!!a.dataset.failure})()',timeout=15000);assert page.evaluate('(()=>{let a=document.querySelector("#qaOfflineAudio");return !a.dataset.failure&&!a.error&&(a.currentTime>0||a.ended)})()')
     page.reload(wait_until='load');assert page.evaluate('data.stars')==23;page.evaluate('lr4MathLab()');page.select_option('#lr4Model','clock');assert page.locator('#lr4Explain').inner_text();ctx.set_offline(False)
     # Same-origin update: change version marker in worker only; activate and verify data survives.
     sw=dest/'sw.js';orig=sw.read_text();marker=re.search(r"const CACHE=PREFIX\+'([^']+)'",orig).group(1);sw.write_text(orig.replace(marker,marker+'-test-update',1))
     try:
      page.evaluate('async()=>{let r=await navigator.serviceWorker.getRegistration();await r.update()}')
      page.locator('#lr4UpdateApply').wait_for(state='visible',timeout=120000)
      with page.expect_navigation(wait_until='load',timeout=120000):
       page.locator('#lr4UpdateApply').click()
      assert page.evaluate('data.stars')==23
      assert page.evaluate('(m)=>caches.keys().then(k=>k.some(x=>x.endsWith("-"+m+"-test-update"))&&!k.some(x=>x.endsWith("-"+m)))',marker)
     finally:sw.write_text(orig)
     assert not errors,errors;print(f'PASS {engine}: HTTP navigation, persistent storage, isolation, backup download, offline reload/audio range and muted playback, worker update');ctx.close()
 finally:server.shutdown()
