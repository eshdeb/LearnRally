from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
site=root/'site' if (root/'site/index.html').exists() else root
def html_fixture():
 s=(site/'index.html').read_text()
 return re.sub(r'<script src="([^"/]+\.js)"></script>',lambda m:'<script>'+ (site/m[1]).read_text()+'</script>',s)
