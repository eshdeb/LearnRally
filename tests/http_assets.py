"""Check actual HTTP resource responses under a repository subdirectory; not a browser test."""
from pathlib import Path
from tempfile import TemporaryDirectory
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread
from urllib.request import urlopen
import hashlib,shutil
root=Path(__file__).resolve().parents[1];site=root/'site' if (root/'site/index.html').exists() else root
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with TemporaryDirectory() as tmp:
 dest=Path(tmp)/'LearnRally';dest.mkdir()
 files=[p for p in site.iterdir() if p.is_file() and p.suffix in ('.js','.html','.json','.png')];files+=list((site/'audio').glob('*.mp3'))
 for p in files:
  target=dest/p.relative_to(site);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=tmp));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/LearnRally/'
 try:
  with urlopen(base,timeout=5) as r:assert r.status==200 and b'LearnRally' in r.read()
  for p in files:
   with urlopen(base+p.relative_to(site).as_posix(),timeout=5) as r:
    assert r.status==200 and hashlib.sha256(r.read()).digest()==hashlib.sha256(p.read_bytes()).digest(),p
    if p.suffix=='.mp3':assert r.headers.get_content_type()=='audio/mpeg',p
  print(f'PASS actual local HTTP GET and byte hash: {len(files)} public resources plus root URL; MP3 MIME types. Not browser/service-worker validation.')
 finally:server.shutdown()
