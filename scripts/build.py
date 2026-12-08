from pathlib import Path
from datetime import date
from urllib.parse import urlparse, urljoin
import json, shutil, re
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup
from PIL import Image, ImageOps
ROOT=Path(__file__).resolve().parents[1]; SRC=ROOT/'site-src'; OUT=ROOT/'dist'
def load(p): return json.loads(p.read_text(encoding='utf-8'))
D={p.stem:load(p) for p in (SRC/'content').glob('*.json')}
settings=D['settings']; hero=D['hero']; featured=D['featured']
def safe_url(u):
    u=str(u or '').strip()
    if u.startswith('#') and re.fullmatch(r'#[A-Za-z0-9_-]+',u): return u
    if urlparse(u).scheme in ('http','https') and urlparse(u).netloc: return u
    return '#'
def asset(p):
    p=str(p or '').lstrip('/')
    if not p.startswith('assets/') or '..' in Path(p).parts: raise ValueError(f'Invalid media path: {p}')
    if not (SRC/p).is_file(): raise ValueError(f'Missing media file: {p}')
    return p
def absolute(p): return urljoin(settings['site_url'],asset(p))
def month(d):
    try:return date.fromisoformat(str(d)[:10]).strftime('%B %Y')
    except ValueError:return str(d)
def scroll_buttons(id,noun):
    return Markup(f'<div class="scroll-controls"><button aria-label="Previous {noun}" data-direction="-1" data-scroll-target="{id}" type="button">↑</button><button aria-label="Next {noun}" data-direction="1" data-scroll-target="{id}" type="button">↓</button></div>')
feed=load(SRC/'publications-cache.json'); excluded={str(x).lower().strip() for x in featured.get('exclude_ids',[]) if x}; works=[];seen=set()
for p in sorted(feed.get('works',[]),key=lambda x:x.get('date',''),reverse=True):
    ids={str(p.get(k,'')).lower() for k in ('id','url','doi')}; ids|={x.removeprefix('https://openalex.org/').removeprefix('https://doi.org/') for x in ids}; ids.discard('')
    key=(p.get('doi') or p.get('url') or p.get('id') or p.get('title','')).lower()
    if ids&excluded or key in seen: continue
    if not p.get('title') or not p.get('url'):continue
    seen.add(key);works.append(p)
news=sorted(D['news']['items'],key=lambda a:a['date'],reverse=True);pins=[a for a in news if a.get('featured')][:3];ordered_news=[dict(a,pinned=True) for a in pins]+[dict(a,pinned=False) for a in news if a not in pins]
events=sorted(D['speaking']['events'],key=lambda a:a['date'],reverse=True)
photos=[a for a in events if a.get('photo')]
profiles=[a['url'] for a in featured['profiles'] if safe_url(a['url'])!='#']+[v for v in [hero.get('institutional_url'),D['collaborate'].get('linkedin'),D['collaborate'].get('github')] if v and safe_url(v)!='#']
structured={'@context':'https://schema.org','@type':'ProfilePage','url':settings['site_url'],'mainEntity':{'@type':'Person','@id':settings['site_url']+'#person','name':settings['brand'],'url':settings['site_url'],'image':absolute(hero['portrait']),'jobTitle':settings['job_title'],'worksFor':{'@type':'Organization','name':settings['institution']},'knowsAbout':settings['keywords'],'sameAs':list(dict.fromkeys(profiles))}}
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir();shutil.copytree(SRC/'assets',OUT/'assets')
# Derive the display portrait from whichever image the CMS selects. Download remains unmodified.
im=ImageOps.exif_transpose(Image.open(SRC/asset(hero['portrait']))).convert('RGB');im.thumbnail((1200,1800));im.save(OUT/'assets/portrait.webp','WEBP',quality=88)
# Resize gallery/news copies for the site, keeping originals in CMS.
def thumbnail(p):
    path=asset(p); f=SRC/path; out='assets/optimized/'+Path(path).stem+'-'+__import__('hashlib').sha256(path.encode()).hexdigest()[:10]+'.webp'; dest=OUT/out;dest.parent.mkdir(exist_ok=True);im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');im.thumbnail((1400,1400));im.save(dest,'WEBP',quality=83);return out
for a in photos:a['photo_original']=a['photo'];a['photo_display']=thumbnail(a['photo'])
for a in ordered_news:
    if a.get('thumbnail'):a['thumbnail_display']=thumbnail(a['thumbnail'])
# Validate actual stored URLs, then generate server-readable HTML and JSON-LD.
env=Environment(loader=FileSystemLoader(SRC),autoescape=select_autoescape(['html']))
env.globals.update(asset=asset,absolute=absolute,safe_url=safe_url,month=month,scroll_buttons=scroll_buttons)
html=env.get_template('template.html').render(**D,structured=structured,feed=feed,works=works,latest=works[:5],ordered_news=ordered_news,events=events,photos=photos,portrait_url='assets/portrait.webp')
(OUT/'index.html').write_text(html,encoding='utf-8');(OUT/'.nojekyll').touch();(OUT/'CNAME').write_text(urlparse(settings['site_url']).hostname+'\n');(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+urljoin(settings['site_url'],'sitemap.xml')+'\n');(OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>'+settings['site_url']+'</loc></url></urlset>')
print(f'Built {OUT}: {len(works)} bibliography records, {len(news)} news, {len(events)} engagements, {len(photos)} photos')


# Legacy URL redirects
from html import escape

redirects = {
    "curriculum": "#about",
    "publications": "#publications",
    "news": "#updates",
    "news/pierugo-carbonin-award-2025": "#recognition",
    "news/zegna-founders-scholarship-2025": "#recognition",
    "news/ferrero-healthy-aging-week-2025": "#recognition",
    "news/intrinsic-capacity-frailty-editorial": "#publications",
    "news/gsa-abstract-selection-2026": "#speaking",
    "news/padua-days-2026": "#speaking",
    "news/florida-geriatrics-society-2026": "#speaking",
}

# Add an anchor to the recognition section
page = OUT / "index.html"
html = page.read_text(encoding="utf-8")
html = html.replace(
    '<section class="section recognition">',
    '<section class="section recognition" id="recognition">',
    1
)
page.write_text(html, encoding="utf-8")

# Generate redirect pages
for old_path, anchor in redirects.items():
    target = escape(urljoin(settings["site_url"], anchor), quote=True)
    folder = OUT / old_path
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(
        f'<!DOCTYPE html><html lang="en"><head>'
        f'<meta charset="utf-8">'
        f'<meta http-equiv="refresh" content="0; url={target}">'
        f'<title>Page moved</title></head>'
        f'<body><p>This page has moved. '
        f'<a href="{target}">Continue to the new website</a>.'
        f'</p></body></html>',
        encoding="utf-8"
    )

print(f"Generated {len(redirects)} legacy redirects")
