from pathlib import Path
from datetime import date
from urllib.parse import urlparse, urljoin
import json, shutil, re, unicodedata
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
OWNER='Stefano Cacciatore'
def author_key(name):
    # Same person listed twice with different hyphens or accents counts once.
    plain=unicodedata.normalize('NFKD',name); plain=''.join(c for c in plain if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+',' ',re.sub(r"['\u2019]",'',plain.lower())).strip() or name
def all_authors(names):
    unique={}
    for n in names or []:
        if n: unique.setdefault(author_key(n),n.replace('\u2010','-'))
    return Markup(', ').join(Markup('<strong>{}</strong>').format(n) if author_key(n)==author_key(OWNER) else n for n in unique.values())
def doi_key(v):
    v=str(v or '').strip().lower()
    return re.sub(r'^(https?://(dx\.)?doi\.org/|doi:\s*)','',v)
# Roles set in the CMS (e.g. shared first authorship) override the author order.
role_overrides={doi_key(a.get('doi')):str(a.get('role') or '').strip() for a in featured.get('author_roles') or [] if a.get('doi')}
def author_role(p):
    k=doi_key(p.get('doi') or p.get('url'))
    if k in role_overrides: return '' if role_overrides[k].lower()=='none' else role_overrides[k]
    names=list(dict.fromkeys(author_key(n) for n in p.get('authors') or [] if n)); me=author_key(OWNER)
    if me not in names: return ''
    if len(names)==1: return 'Sole author'
    return 'First author' if names[0]==me else 'Last author' if names[-1]==me else ''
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
# One gallery entry per photo. An engagement without its own photo joins the entry of the same event, or gets a plain one.
engagements=[]
for a in events:
    if a.get('photo'): engagements.append(dict(a,roles=[a['role']] if a.get('role') else []))
for a in events:
    if a.get('photo'): continue
    same=next((e for e in engagements if e.get('photo') and e['event']==a['event'] and str(e['date'])[:7]==str(a['date'])[:7]),None)
    if same:
        if a.get('role'): same['roles'].append(a['role'])
    else: engagements.append(dict(a,roles=[a['role']] if a.get('role') else []))
engagements.sort(key=lambda a:a['date'],reverse=True)
profiles=[a['url'] for a in featured['profiles'] if safe_url(a['url'])!='#']+[v for v in [hero.get('institutional_url'),D['collaborate'].get('linkedin'),D['collaborate'].get('github')] if v and safe_url(v)!='#']
structured={'@context':'https://schema.org','@type':'ProfilePage','url':settings['site_url'],'mainEntity':{'@type':'Person','@id':settings['site_url']+'#person','name':settings['brand'],'url':settings['site_url'],'image':absolute(hero['portrait']),'jobTitle':settings['job_title'],'worksFor':{'@type':'Organization','name':settings['institution']},'knowsAbout':settings['keywords'],'sameAs':list(dict.fromkeys(profiles))}}
if OUT.exists():shutil.rmtree(OUT)
OUT.mkdir();shutil.copytree(SRC/'assets',OUT/'assets')
# Published copies never carry camera metadata (GPS included), whatever is uploaded in the CMS.
for f in (OUT/'assets').rglob('*'):
    if f.suffix.lower() not in ('.jpg','.jpeg'): continue
    im=Image.open(f)
    if not im.getexif() and max(im.size)<=2400: continue
    icc=im.info.get('icc_profile'); im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((2400,2400)); im.info.clear()
    im.save(f,'JPEG',quality=90,optimize=True,**({'icc_profile':icc} if icc else {}))
# Derive the display portrait from whichever image the CMS selects. Download remains unmodified.
im=ImageOps.exif_transpose(Image.open(SRC/asset(hero['portrait']))).convert('RGB');im.thumbnail((1200,1800));im.save(OUT/'assets/portrait.webp','WEBP',quality=88)
# Resize gallery/news copies for the site, keeping originals in CMS.
def thumbnail(p,size=1400,quality=83):
    path=asset(p); f=SRC/path; out='assets/optimized/'+Path(path).stem+'-'+__import__('hashlib').sha256(path.encode()).hexdigest()[:10]+('' if size==1400 else f'-{size}')+'.webp'; dest=OUT/out;dest.parent.mkdir(exist_ok=True);im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');im.thumbnail((size,size));im.save(dest,'WEBP',quality=quality);return out
for a in engagements:
    if a.get('photo'):a['photo_display']=thumbnail(a['photo']);a['photo_small']=thumbnail(a['photo'],320,78)
band=None
if D['about'].get('photo'):band={'large':thumbnail(D['about']['photo'],2400,80),'small':thumbnail(D['about']['photo'])}
for a in ordered_news:
    if a.get('thumbnail'):a['thumbnail_display']=thumbnail(a['thumbnail'])
# Validate actual stored URLs, then generate server-readable HTML and JSON-LD.
env=Environment(loader=FileSystemLoader(SRC),autoescape=select_autoescape(['html']))
env.globals.update(asset=asset,absolute=absolute,safe_url=safe_url,month=month,scroll_buttons=scroll_buttons,all_authors=all_authors,author_role=author_role)
html=env.get_template('template.html').render(**D,structured=structured,feed=feed,works=works,latest=works[:5],ordered_news=ordered_news,engagements=engagements,band=band,portrait_url='assets/portrait.webp')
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
    "news/welcome-to-institute-on-aging": "#updates",
    "news/ioa-gsa-travel-awards-2026": "#updates",
    "news/bmc-geriatrics-impact-factor-2026": "#updates",
    "news/editorial-contribution-award-2026": "#updates",
    "news/measuring-intrinsic-capacity-primary-care": "#updates",
    "news/nutrients-best-paper-award": "#updates",
    "news/frailty-syndrome-book": "#updates",
    "longevity-brief": "#updates",
    "longevity-brief/from-biological-aging-to-everyday-independence": "#updates",
    "longevity-brief/how-should-we-measure-aging": "#updates",
    "longevity-brief/the-long-game-of-prevention": "#updates",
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

# Any other missing address: old news and Longevity Brief links open the news section, the rest the home page.
home = settings["site_url"]
(OUT / "404.html").write_text(
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
    '<title>Page moved</title><script>location.replace('
    + json.dumps(home)
    + '+(/^\\/(news|longevity-brief)(\\/|$)/.test(location.pathname)?"#updates":""))</script></head>'
    f'<body><p>This page has moved. <a href="{escape(home, quote=True)}">Continue to the website</a>.</p></body></html>',
    encoding="utf-8"
)

print(f"Generated {len(redirects)} legacy redirects")

# Media coverage and recorded lectures (independent of the core template).
from urllib.parse import parse_qs

def optional_asset(value):
    if not value:
        return ''
    try:
        return asset(value)
    except ValueError as exc:
        print(f'Optional media skipped: {exc}')
        return ''

def external_url(value):
    value = safe_url(value)
    return value if value.startswith(('https://','http://')) else ''

def youtube_id_and_start(value, override):
    parsed = urlparse(value)
    if parsed.scheme not in ('http','https'):
        return None
    q = parse_qs(parsed.query)
    if parsed.hostname == 'youtu.be':
        vid = parsed.path.strip('/')
    elif parsed.hostname in ('youtube.com','www.youtube.com','m.youtube.com','www.youtube-nocookie.com'):
        if parsed.path == '/watch':
            vid = q.get('v',[''])[0]
        elif parsed.path.startswith(('/embed/','/shorts/','/live/')):
            vid = parsed.path.rstrip('/').rsplit('/',1)[-1]
        else:
            return None
    else:
        return None
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',vid):
        return None
    raw = str(override if override not in (None,'') else q.get('t',q.get('start',['0']))[0])
    if raw.isdigit():
        start = int(raw)
    else:
        m = re.fullmatch(r'(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?',raw)
        start = sum(int(v or 0)*f for v,f in zip(m.groups(),(3600,60,1))) if m else 0
    return vid, max(0,start)

media_data=D.get('media',{})
lecture_data=D.get('lectures',{})
media_items=[]
for a in sorted(media_data.get('items',[]),key=lambda a:not a.get('featured')):
    pdf=optional_asset(a.get('pdf'))
    url=external_url(a.get('url'))
    if a.get('publication') and a.get('title') and (url or pdf):
        media_items.append(dict(a,url=url,pdf=pdf,logo=optional_asset(a.get('logo')),logo_url=external_url(a.get('logo_url'))))
lecture_items=[]
for a in sorted(lecture_data.get('items',[]),key=lambda a:not a.get('featured')):
    parsed=youtube_id_and_start(str(a.get('youtube_url') or ''),a.get('start_time'))
    if not parsed or not a.get('title'):
        continue
    vid,start=parsed
    lecture_items.append(dict(a,video_id=vid,start=start,thumbnail=optional_asset(a.get('thumbnail')),watch_url=f'https://www.youtube.com/watch?v={vid}'+(f'&t={start}s' if start else '')))

if media_items or lecture_items:
    fragments=env.get_template('media-sections.html')
    html=page.read_text(encoding='utf-8')
    if lecture_items:
        anchor='<div class="resources">'
        if html.count(anchor)!=1:
            raise ValueError('Expected one speaker resources anchor in the core template')
        html=html.replace(anchor,fragments.render(section='lectures',heading=lecture_data.get('heading','Recorded lectures'),items=lecture_items)+anchor,1)
    if media_items:
        anchor='<section class="section updates"'
        if html.count(anchor)!=1:
            raise ValueError('Expected one recent updates anchor in the core template')
        html=html.replace(anchor,fragments.render(section='media',heading=media_data.get('heading','Media coverage'),items=media_items)+anchor,1)
    html=html.replace('</head>','<link rel="stylesheet" href="assets/media.css"></head>',1)
    html=html.replace('</body>','<script src="assets/media.js" defer></script></body>',1)
    page.write_text(html,encoding='utf-8')
    print(f'Added {len(media_items)} media entries and {len(lecture_items)} recorded lectures')

# Aragona editorial archive
shutil.copytree(
    SRC / 'archive' / 'aragona-2023',
    OUT / 'media' / 'aragona-2023',
    dirs_exist_ok=True
)

# News page: 2027 Life Travel Award
shutil.copytree(
    SRC / 'archive' / 'life-travel-award-2027',
    OUT / 'news' / 'life-travel-award-2027',
    dirs_exist_ok=True
)
