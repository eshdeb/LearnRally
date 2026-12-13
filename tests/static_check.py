from pathlib import Path
import json,re,struct,subprocess
root=Path(__file__).resolve().parents[1];site=root/'site' if (root/'site/index.html').exists() else root
m=json.loads((site/'manifest.json').read_text());assert m['start_url']==m['scope']=='./';assert m['display']=='standalone'
for icon in m['icons']:
 raw=(site/icon['src']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n';assert tuple(map(int,icon['sizes'].split('x')))==struct.unpack('>II',raw[16:24])
s=(site/'index.html').read_text();files=re.findall(r'<script src="([^"/]+\.js)"></script>',s);assert files==['voice-clips.js','app.js','reading-library.js','upgrade.js','pilot.js','final-pilot.js','boot.js'];assert 'href="manifest.json"' in s
for f in ['index.html','manifest.json','icon-192.png','icon-512.png','sw.js','privacy.html','about.html','accessibility.html','.nojekyll']+files:assert (site/f).is_file(),f
for f in files+['sw.js']:subprocess.run(['node','--check',str(site/f)],check=True)
alltext='\n'.join((site/f).read_text() for f in files+['index.html','privacy.html','about.html','accessibility.html','sw.js']);assert 'ks1-learning-rally-v3' in alltext and "register('./sw.js')" in alltext
assert 'Nathan Debele' not in alltext and 'sk-proj-' not in alltext
sw=(site/'sw.js').read_text();assert all("'./"+f+"'" in sw for f in files+['index.html','manifest.json','icon-192.png','icon-512.png','privacy.html','about.html','accessibility.html'])
print('PASS syntax, relative script paths, manifest, icons, precache inventory, legacy key and basic sensitive-string scan')
