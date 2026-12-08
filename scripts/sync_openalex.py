"""Refresh public bibliography; retain existing cache on incomplete or failed requests."""
import os, json, time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[1]; CACHE=ROOT/'site-src/publications-cache.json'
key=os.environ.get('OPENALEX_API_KEY',''); author='A5012032529'
if not key:raise SystemExit('OPENALEX_API_KEY is not configured; existing bibliography retained.')
params={'filter':f'authorships.author.id:{author}','sort':'publication_date:desc','per_page':200,'cursor':'*','select':'id,doi,display_name,publication_year,publication_date,type,primary_location,authorships,is_retracted'}
records=[];visited=set()
while params['cursor']:
    if params['cursor'] in visited:raise RuntimeError('OpenAlex returned a repeated cursor')
    visited.add(params['cursor']); req=Request('https://api.openalex.org/works?'+urlencode(params),headers={'Authorization':'Bearer '+key,'User-Agent':'stefanocacciatore.org bibliography'})
    for attempt in range(3):
        try:
            with urlopen(req,timeout=45) as r:data=json.load(r)
            break
        except Exception as e:
            if attempt==2:raise RuntimeError(f'OpenAlex request failed: {type(e).__name__}') from None
            time.sleep(2**attempt)
    for p in data['results']:
        if p.get('is_retracted'):continue
        loc=p.get('primary_location') or {};src=loc.get('source') or {}
        if p.get('type') not in ('article','review','editorial','letter','preprint','book-chapter','book','other'):continue
        records.append({'id':p['id'],'doi':p.get('doi') or '', 'title':p.get('display_name') or '', 'journal':src.get('display_name') or 'Publication','date':p.get('publication_date') or '', 'year':p.get('publication_year') or '', 'url':p.get('doi') or loc.get('landing_page_url') or p['id'], 'type':p.get('type'),'authors':[(a.get('author') or {}).get('display_name','') for a in p.get('authorships',[])]})
    params['cursor']=data['meta'].get('next_cursor') if data['results'] else None
if not records:raise RuntimeError('OpenAlex returned no eligible works; existing cache retained')
old=json.loads(CACHE.read_text()) if CACHE.exists() else {}
if old.get('source')=='OpenAlex' and len(records)<0.7*len(old.get('works',[])):raise RuntimeError('Large unexpected drop in publications; existing cache retained')
from datetime import datetime,timezone
out={'source':'OpenAlex','retrieved_at':datetime.now(timezone.utc).isoformat(),'works':records}
tmp=CACHE.with_suffix('.tmp');tmp.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');tmp.replace(CACHE);print(f'Synced {len(records)} OpenAlex records')
