"""Render the store pages from public environment values."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from html import escape as esc
from pathlib import Path
from urllib.parse import quote, urlsplit

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--base', default='')
mode = parser.add_mutually_exclusive_group()
mode.add_argument('--release', action='store_true')
mode.add_argument('--guide', action='store_true', help='Publish a photo guide with the confirmed town and a Maps search')
mode.add_argument('--sample', action='store_true')
args = parser.parse_args()
if args.guide:
    args.release = True
base = args.base.rstrip('/')
if args.release and (not base.startswith('https://') or not urlsplit(base).hostname):
    sys.exit('A release requires an HTTPS --base URL')
out = root if args.sample else root / ('_site' if args.release else '_preview')
env = {}
if not args.release and not args.sample and (root/'.env').exists():
    for line in (root/'.env').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('SM_') and '=' in line:
            key, value = line.split('=',1)
            env[key.strip()] = value.strip().strip('"')
if not args.sample and not args.guide:
    env.update(os.environ)


def get(key, default='', required=False):
    value = env.get('SM_'+key,'').strip()
    if required and args.release and not args.guide and not value:
        sys.exit('Set SM_'+key+' before publishing')
    return value or default


def bi(en, ml):
    return f'<span lang="en">{esc(en)}</span><span lang="ml">{esc(ml)}</span>'


def number(raw):
    digits = re.sub(r'[ ()+-]', '',raw)
    if not re.fullmatch(r'(?:91)?[1-9][0-9]{9}', digits) or digits.endswith('9876543210'):
        sys.exit('Check SM_PHONE or SM_WHATSAPP including area code')
    return '91'+digits[-10:]


name = get('NAME','Mancherikalam Supermarket')
mlname = get('NAME_ML','മാഞ്ചേരിക്കളം സൂപ്പർമാർക്കറ്റ്')
town = get('TOWN','Karukachal')
district = get('DISTRICT','Kottayam')
state = get('STATE','Kerala')
locality = town+', '+district
location = bi(locality,get('LOCALITY_ML','കറുകച്ചാൽ, കോട്ടയം'))
street = get('STREET_ADDRESS',required=True)
postal = get('PINCODE',required=True)
phone = get('PHONE',required=True)
maps = get('MAPS_LINK',required=True)
chat = get('WHATSAPP')
if postal and not re.fullmatch('[1-9][0-9]{5}',postal):
    sys.exit('Invalid SM_PINCODE')
if maps and (not maps.startswith('https://') or urlsplit(maps).hostname not in ('maps.app.goo.gl','maps.google.com','goo.gl','www.google.com','google.com','maps.google.co.in','www.google.co.in') or 'example' in maps or not urlsplit(maps).path.strip('/')):
    sys.exit('Use a Google Maps HTTPS link for SM_MAPS_LINK')
tel = 'tel:+'+number(phone) if phone else ''
directions = maps or 'https://www.google.com/maps/search/?api=1&query='+quote(name+', '+locality)
pin = '<svg width="20" height="20" aria-hidden="true" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.8"><path d="M20 10q0 5-8 12Q4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0a3 3 0 1 1 6 0"/></svg>'
direction = f'<a class="btn primary" href="{esc(directions)}">{pin}{bi("Get directions" if maps else "Search Maps","വഴി കാണിക്കുക" if maps else "മാപ്പിൽ തിരയുക")}</a>'
call = f'<a class="btn" href="{tel}">{bi("Call store","വിളിക്കുക")}</a>' if tel else ''
contact = f'<a class="btn" href="{tel}">{esc(phone)}</a>' if tel else ''
if chat:
    wa = 'https://wa.me/'+number(chat)
    contact += f' <a id="chat" class="btn" data-url="{wa}" href="{wa}">{bi("Ask on WhatsApp","വാട്ട്‌സ്ആപ്പിൽ ചോദിക്കുക")}</a>'

defaults = '🍅|Fruit & vegetables|പഴങ്ങളും പച്ചക്കറികളും;🌾|Rice & grains|അരിയും ധാന്യങ്ങളും;🌶️|Spices|മസാലകൾ;🫒|Cooking oils|പാചക എണ്ണകൾ;🍪|Snacks|പലഹാരങ്ങൾ;🧃|Beverages|പാനീയങ്ങൾ;🧺|Household|വീട്ടുസാധനങ്ങൾ;🧼|Personal care|വ്യക്തിഗത പരിചരണം'
cards = []
if args.guide:
    defaults = '🍪|Biscuits & snacks|ബിസ്കറ്റും പലഹാരങ്ങളും;🥜|Nuts & dried fruit|പരിപ്പുകളും ഉണക്കപ്പഴങ്ങളും;🌶️|Spices|മസാലകൾ;🧃|Chilled drinks|ശീതളപാനീയങ്ങൾ;🧺|Household|വീട്ടുസാധനങ്ങൾ;🧼|Personal care|വ്യക്തിഗത പരിചരണം'
for item in get('DEPARTMENTS',defaults,True).split(';'):
    fields = [part.strip() for part in item.split('|')]
    if len(fields)!=3 or not all(fields):
        sys.exit('SM_DEPARTMENTS needs icon|English|Malayalam entries separated by semicolons')
    icon,en,ml = fields
    cards.append(f'<li><span class="icon" aria-hidden="true">{esc(icon)}</span>{bi(en,ml)}</li>')

week = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
days_ml = 'തിങ്കൾ ചൊവ്വ ബുധൻ വ്യാഴം വെള്ളി ശനി ഞായർ'.split()
hours = []
rows = []


def clock(t):
    h = int(t[:2])
    return str(h%12 or 12)+t[2:]+(' am' if h<12 else ' pm')


def label(days, start, end):
    return days[start] if start==end else days[start]+' – '+days[end]


schedule = get('HOURS',required=True)
if schedule:
    values = [v.strip().lower() for v in schedule.split(',')]
    if len(values)!=7:
        sys.exit('SM_HOURS needs seven comma-separated days starting Monday')
    start = 0
    for end,value in enumerate(values):
        if end<6 and values[end+1]==value:
            continue
        if value=='closed':
            display = bi('Closed','അവധി')
        else:
            if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d-(?:[01]\d|2[0-3]):[0-5]\d',value):
                sys.exit('Invalid SM_HOURS time range')
            a,b = value.split('-')
            if a>=b:
                sys.exit('Use same-day opening hours in SM_HOURS')
            hours.append({'@type':'OpeningHoursSpecification','dayOfWeek':week[start:end+1],'opens':a,'closes':b})
            display = clock(a)+' – '+clock(b)
        day = bi(label(week,start,end),label(days_ml,start,end))
        rows.append(f'<div class="row">{day}<strong>{display}</strong></div>')
        start = end+1
    if not hours:
        sys.exit('Check SM_HOURS, all days are closed')
summary = ''.join(rows) or bi('Opening hours to be confirmed','പ്രവർത്തന സമയം പിന്നീട് അറിയിക്കും')
full = (esc(street)+', ' if street else '')+location+' · '+esc(state)+' '+esc(postal)
photos = [
    ('006.webp',1360,1018,'The supermarket seen from the road','റോഡിൽ നിന്നുള്ള കടയുടെ കാഴ്ച'),
    ('002.webp',1360,765,'Groceries and fresh produce','പലവ്യഞ്ജനങ്ങളും പച്ചക്കറികളും'),
    ('008.webp',574,1020,'Nuts and dried fruit','പരിപ്പുകളും ഉണക്കപ്പഴങ്ങളും'),
    ('005.webp',574,1020,'Biscuits and snacks','ബിസ്കറ്റും പലഹാരങ്ങളും'),
    ('009.webp',574,1020,'Spices and seasonings','മസാലകളും സുഗന്ധവ്യഞ്ജനങ്ങളും'),
    ('004.webp',764,1020,'Bath soaps','കുളിസോപ്പുകൾ'),
    ('007.webp',574,1020,'Household supplies','വീട്ടുസാധനങ്ങൾ'),
    ('003.webp',574,1020,'Personal care aisle','വ്യക്തിഗത പരിചരണ ഉൽപ്പന്നങ്ങൾ'),
    ('010.jpg',141,176,'Chilled drinks','ശീതളപാനീയങ്ങൾ'),
    ('012.jpg',141,176,'Packaged groceries','പാക്കറ്റ് സാധനങ്ങൾ'),
    ('011.webp',574,1020,'Store entrance','കടയുടെ പ്രവേശന കവാടം'),
    ('001.jpg',289,312,'Street view','വഴിയോര കാഴ്ച'),
]
gallery = []
for filename,width,height,en,ml in photos:
    src = 'assets/img/store/'+filename
    gallery.append(f'<a href="{src}"><img src="{src}" width="{width}" height="{height}" '
                   f'loading="lazy" alt="">{bi(en,ml)}</a>')

schema = {'@context':'https://schema.org','@type':'GroceryStore','name':name,'url':base+'/',
          'image':base+'/assets/img/store/006.webp','logo':base+'/assets/img/store/logo.jpg',
          'address':{'@type':'PostalAddress','streetAddress':street,'addressLocality':town,
                     'addressRegion':state,'postalCode':postal,'addressCountry':'IN'},
          'telephone':tel[4:],'hasMap':maps,'openingHoursSpecification':hours}
if args.guide:
    for key in ('telephone','hasMap','openingHoursSpecification'):
        del schema[key]
    for key in ('postalCode','streetAddress'):
        del schema['address'][key]
data = json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
seo = f'<script type="application/ld+json">{data}</script>' if args.release else ''

if out!=root:
    out.mkdir(exist_ok=True)
    files = ['assets/css/styles.css','assets/js/main.js','assets/img/store/logo.jpg','.nojekyll']
    files.extend('assets/img/store/'+photo[0] for photo in photos)
    allowed = files+['index.html','privacy.html','404.html','sitemap.xml','robots.txt']
    for path in out.rglob('*') if args.release else []:
        if path.is_symlink() or (path.is_file() and path.relative_to(out).as_posix() not in allowed):
            sys.exit('Unexpected output file '+str(path))
    for file in files:
        (out/file).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/file,out/file)


def save(file, text):
    (out/file).write_text(text.strip()+'\n', encoding='utf8', newline='\n')


def wordmark(value, tag):
    first, _, last = value.rpartition(' ')
    return esc(first)+' '+f'<{tag}>{esc(last)}</{tag}>' if first else esc(value)


def brand(tag):
    return f'<span lang="en">{wordmark(name,tag)}</span><span lang="ml">{wordmark(mlname,tag)}</span>'


def page(path, title, content):
    url = esc(base+'/'+path)
    meta = f'<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">' if args.release else '<meta name="robots" content="noindex">'
    extra = '' if path else seo
    save(path or 'index.html',f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="theme-color" content="#03114e">
<meta property="og:image" content="{esc(base+'/' if base else '')}assets/img/store/logo.jpg">
<meta property="og:image:alt" content="{esc(name)}">
<meta property="og:title" content="{esc(title)}">
<meta name="description" content="{esc(name)} in {esc(locality)}. Explore our departments, photos and location.">
{meta}
{extra}
<link rel="icon" href="assets/img/store/logo.jpg" type="image/jpeg">
<link rel="stylesheet" href="assets/css/styles.css">
<script defer src="assets/js/main.js"></script>
</head>
<body>
<a href="#main" class="skip">{bi('Skip to content','ഉള്ളടക്കത്തിലേക്ക്')}</a>
<header><div class="wrap">
<a class="brand" href="./"><img src="assets/img/store/logo.jpg" alt="{esc(name)}" width="1080" height="559"></a>
<nav><a href="./#departments">{bi('Departments','വിഭാഗങ്ങൾ')}</a>
<a href="./#photos">{bi('Store photos','ചിത്രങ്ങൾ')}</a>
<a href="./#visit">{bi('Visit us','സന്ദർശിക്കുക')}</a>
<button type="button" id="language" hidden>മലയാളം</button></nav>
</div></header>
<main id="main">{content}</main>
<footer><div class="wrap">{bi(name,mlname)}<a href="privacy.html">{bi('Privacy','സ്വകാര്യത')}</a></div></footer>
</body></html>""")


short = summary if rows and len(rows)<=2 else ''
visit_extra = (f'<a href="#photos" class="storefront"><img src="assets/img/store/001.jpg" width="289" height="312" loading="lazy" alt="{esc(name)}"></a>'
               if args.guide else f'<aside><h2>{bi("Opening hours","പ്രവർത്തന സമയം")}</h2>{summary}</aside>')
page('',name+' in '+locality+(' | Photos & Location' if args.guide else ' | Hours & Directions'),f"""
<section class="hero wrap">
<div><p class="eyebrow">{pin}{location}</p>
<h1>{brand('em')}</h1>
<p class="lead">{bi('Everyday groceries and household essentials, close to home.','നിത്യോപയോഗ സാധനങ്ങളും പലവ്യഞ്ജനങ്ങളും വീടിനടുത്ത്.')}</p>
{short}
<div class="actions">{direction}{call}<a class="btn" href="#departments">{bi('Departments','വിഭാഗങ്ങൾ')} ↓</a></div>
</div>
<a class="storefront" href="#photos">
<img src="assets/img/store/006.webp" width="1360" height="1018" fetchpriority="high" alt="{esc(name)}">
<span>{bi('Store photos','ചിത്രങ്ങൾ')} ↓</span></a>
</section>
<section id="photos" class="wrap">
<div class="gallery-title"><h2>{bi('A look inside','കടയ്ക്കുള്ളിൽ')}</h2>
<div class="controls" hidden>
<button class="prev" aria-label="Previous photos / മുൻ ചിത്രങ്ങൾ">←</button>
<button class="next" aria-label="Next photos / അടുത്ത ചിത്രങ്ങൾ">→</button>
</div></div>
<div class="photos">{''.join(gallery[1:]+gallery[:1])}</div>
<dialog id="viewer" aria-label="Store photos / ചിത്രങ്ങൾ">
<button class="close" aria-label="Close / അടയ്ക്കുക" autofocus>×</button>
<img width="1360" height="1018" alt="">
<div class="gallery-title"><button class="prev" aria-label="Previous / മുൻപത്തെ">←</button>
<div class="caption" aria-live="polite"></div>
<button class="next" aria-label="Next / അടുത്തത്">→</button></div>
</dialog>
</section>
<section id="departments"><div class="wrap">
<p class="eyebrow">{bi('Departments','വിഭാഗങ്ങൾ')}</p>
<h2>{bi('On our shelves','ഞങ്ങളുടെ ഷെൽഫുകളിൽ')}</h2>
<ul class="grid">{''.join(cards)}</ul></div></section>
<section class="wrap" id="visit">
<div><p class="eyebrow">{bi('Find us','വിലാസം')}</p>
<h2>{bi('Visit the store','കട സന്ദർശിക്കുക')}</h2>
<address>{full}</address><div class="actions">{direction}{contact}</div></div>
{visit_extra}
</section>""")
page('privacy.html','Privacy | '+name,f"""
<article class="wrap"><h1>{bi('Privacy','സ്വകാര്യത')}</h1>
<p>{bi('We store your language preference in this browser. This website has no account, order form or advertising trackers.','ഭാഷയുടെ തിരഞ്ഞെടുപ്പ് ഈ ബ്രൗസറിൽ സൂക്ഷിക്കുന്നു. ഈ സൈറ്റിൽ അക്കൗണ്ടോ ഓർഡർ ഫോമോ പരസ്യ ട്രാക്കറുകളോ ഇല്ല.')}</p>
<p>{bi('GitHub Pages hosts this site and logs IP addresses for security. External links open other services with their own privacy policies.','ഈ സൈറ്റ് ഹോസ്റ്റ് ചെയ്യുന്ന GitHub Pages സുരക്ഷയ്ക്കായി ഐപി വിലാസങ്ങൾ രേഖപ്പെടുത്തുന്നു. ബാഹ്യ ലിങ്കുകൾ തുറക്കുമ്പോൾ അതത് സേവനങ്ങളുടെ സ്വകാര്യതാ നയങ്ങൾ ബാധകമാണ്.')}</p>
<a class="btn" href="./#visit">{bi('Visit the store','കട സന്ദർശിക്കുക')}</a></article>""")
save('404.html',f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>404 | {esc(name)}</title>
<style>body{{margin:12vh 8%;background:#03114e;color:white;font:20px system-ui}}a{{color:inherit}}</style></head>
<body><img src="{esc(base+'/' if base else '')}assets/img/store/logo.jpg" width="240" height="124" alt="{esc(name)}">
<h1>Page not found</h1><p lang="ml">പേജ് കണ്ടെത്താനായില്ല.</p>
<a href="{esc(urlsplit(base).path)}/">← {esc(name)} · <span lang="ml">മുഖപ്പേജ്</span></a></body></html>""")
save('robots.txt','User-agent: *\nAllow: /\nSitemap: '+base+'/sitemap.xml' if args.release else 'User-agent: *\nDisallow: /')
links = ''.join('<url><loc>'+esc(base+'/'+path)+'</loc></url>' for path in ('','privacy.html')) if args.release else ''
save('sitemap.xml','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+links+'</urlset>')
subprocess.run([sys.executable,str(root/'tools/check-site.py'),str(out)],check=True)
