from playwright.sync_api import sync_playwright
from inline_fixture import html_fixture
import os,re,json
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);page=b.new_page();page.set_content(html_fixture());page.wait_for_function('typeof lr4Version!=="undefined"');
 banks=page.evaluate('''()=>{let out=[];for(let y of [1,2])for(let t of [0,1,2])for(let s of Object.keys(ntsSubjects)){let qs=selectNts({year:y,term:t,subject:s,mode:'practice',count:100});out.push({y,t,s,qs:qs.map(q=>({...q,key:questionKey(q),selfCorrect:ntsCorrect(q,q.answer),correctOptions:q.options?.filter(o=>ntsCorrect(q,o))}))})}return out}''')
 report=[];arith=0;issues=[]
 for bank in banks:
  qs=bank['qs'];keys={q['key'] for q in qs};report.append({'year':bank['y'],'term':bank['t'],'subject':bank['s'],'sampled':len(qs),'distinct':len(keys)})
  if len(qs)!=100 or len(keys)!=100:issues.append(('size',report[-1]))
  for q in qs:
   if not q.get('prompt') or not str(q.get('answer','')) or not q['selfCorrect'] or ('options' in q and len(q.get('correctOptions') or [])!=1):issues.append(('structure',bank['s'],q['prompt'],q.get('options'),q['answer']))
   if bank['s']=='arithmetic' and re.fullmatch(r'[\d □+−×÷=]+',q.get('visual','')) and q['visual'].count('□')==1:
    expr=q['visual'].replace('□',q['answer']).replace('−','-').replace('×','*').replace('÷','/');left,right=expr.split('=');assert eval(left)==eval(right),q;arith+=1
 assert page.evaluate('ntsCorrect({prompt:"Choose the capital letter.",answer:"H",options:["H","h","n"]},"h")') is False
 print(f'Checked {len(banks)} banks, {sum(r["sampled"] for r in report)} sampled items, {arith} arithmetic equations; capital-letter marking test passed.')
 print('Issues:',json.dumps(issues,ensure_ascii=False)[:4000]);Path(__file__).resolve().parents[1].joinpath('docs').mkdir(exist_ok=True);Path(__file__).resolve().parents[1].joinpath('docs/BANK_SAMPLE.json').write_text(json.dumps(report,indent=2));assert not issues,issues[:5];b.close()
