"""Run from repository root on the dedicated branch after copying site-src/archive."""
from pathlib import Path
import json
build=Path('scripts/build.py')
media=Path('site-src/content/media.json')
archive=Path('site-src/archive/aragona-2023/index.html')
if not all(x.is_file() for x in (build,media,archive)):
    raise SystemExit('Run from the repository root after copying the archive folder.')
code=build.read_text(encoding='utf-8')
marker='# Aragona editorial archive'
addition="\n# Aragona editorial archive\nshutil.copytree(SRC/'archive'/'aragona-2023', OUT/'media'/'aragona-2023', dirs_exist_ok=True)\n"
data=json.loads(media.read_text(encoding='utf-8'))
entries=[a for a in data['items'] if a.get('publication')=='La Nuova Voce di Aragona']
if len(entries)!=1: raise SystemExit('Expected exactly one Aragona media entry.')
entry=entries[0]
entry['url']='https://stefanocacciatore.org/media/aragona-2023/'
entry['link_label']='Read article'
entry.pop('pdf',None)
entry.pop('pdf_label',None)
if marker not in code: build.write_text(code+addition,encoding='utf-8')
media.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Archive wired into the build and media coverage. Review git diff and run python scripts/build.py.')
