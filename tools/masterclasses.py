#!/usr/bin/env python3
"""FINrecht.nl – Masterclasses-pagina.

Bouwt masterclasses.html uit masterclasses/data.json (gevuld door
`node tools/masterclasses_ophalen.js`). Header/footer komen uit disclaimer.html.

Docentfoto: zet een foto als assets/img/trainers/<voornaam-achternaam>.jpg
(kleine letters, spaties -> streepjes). Zonder foto verschijnt een initialen-avatar.
"""
import datetime as dt
import html
import json
import os
import re
import urllib.parse

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']
DAGEN = ['maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag', 'zondag']
esc = lambda s: html.escape(s or '', quote=True)


def slug(s):
    s = s.lower()
    for a, b in (('é', 'e'), ('ë', 'e'), ('ï', 'i'), ('ö', 'o'), ('ü', 'u')):
        s = s.replace(a, b)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def docentnaam(c):
    if c.get('rijen'):
        n = c['rijen'][0]['docent']
    else:
        n = (c.get('docent') or '').split('\n')[0]
        n = re.split(r',| is | Professional| werkzaam| heeft ', n)[0]
    n = re.sub(r'\s+(Trainer en Opleider|MFP|RES)\b.*$', '', n).strip()
    n = re.sub(r'^drs\.\s*[A-Z.]+\s*\((\w+)\)\s*', r'\1 ', n)
    return n.strip(' .')


def avatar(naam):
    """Zoekt een foto in assets/img/trainers/ op volledige naam of achternaam (bestandsnaam vrij)."""
    map_ = 'assets/img/trainers'
    fotos = []
    if os.path.isdir(map_):
        fotos = [f for f in sorted(os.listdir(map_)) if f.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'webp')]
    delen = [slug(w) for w in naam.split() if len(w) > 2]
    kandidaten = [slug(naam)] + ([delen[-1]] if delen else [])
    for k in kandidaten:
        for f in fotos:
            if k and k in slug(f.rsplit('.', 1)[0]):
                src = urllib.parse.quote(f'{map_}/{f}')
                return f'<img class="mc-foto" src="{src}" alt="Foto {esc(naam)}" width="56" height="56" loading="lazy">'
    ini = ''.join(w[0] for w in naam.split() if w[:1].isupper())[:2] or '?'
    return f'<span class="mc-foto mc-ini" aria-hidden="true">{esc(ini)}</span>'


def kort(c):
    t = (c.get('oms') or '').strip()
    regels = [r.strip() for r in t.split('\n') if r.strip()]
    if regels and regels[0].lower() == c['titel'].lower():
        regels = regels[1:]
    tekst = ''
    for r in regels:
        if r.startswith('·') or r.lower().startswith('wil je voor de masterclass'):
            continue
        tekst = (tekst + ' ' + r).strip()
        if len(tekst) > 260:
            break
    if len(tekst) > 420:
        zin = re.match(r'(.{180,420}?[.!?])\s', tekst + ' ')
        tekst = zin.group(1) if zin else tekst[:400].rsplit(' ', 1)[0] + '…'
    tekst = re.sub(r'^Doel\s*:\s*', '', tekst)
    tekst = re.sub(r'^Masterclass:\s*"[^"]*"\s*', '', tekst)
    return tekst or 'Omschrijving op aanvraag.'


def prijs(p):
    p = (p or '').replace('€', '').strip()
    if not p:
        return 'op aanvraag'
    p = re.sub(r'^(\d+)\.(\d{2})$', r'\1,\2', p)
    if ',' not in p:
        p += ',00'
    return '€ ' + p


def datum(d):
    x = dt.datetime.strptime(d, '%d-%m-%Y').date()
    return x, f'{DAGEN[x.weekday()]} {x.day} {MAANDEN[x.month - 1]} {x.year}'


data = json.load(open('masterclasses/data.json', encoding='utf-8'))
vandaag = dt.date.today()
cur = [c for c in data['cursussen'] if c.get('titel')]

# ---- geplande data ----
sessies = []
for c in cur:
    for r in c.get('rijen', []):
        d, lbl = datum(r['datum'])
        if d >= vandaag:
            sessies.append((d, r['begin'], lbl, c, r))
sessies.sort(key=lambda x: (x[0], x[1], x[3]['titel']))

per_maand = {}
for s in sessies:
    per_maand.setdefault((s[0].year, s[0].month), []).append(s)

rows = []
for (j, m), lijst in per_maand.items():
    items = ''
    for d, _, lbl, c, r in lijst:
        naam = docentnaam(c) if not r.get('docent') else re.sub(r'\s+Trainer en Opleider$', '', r['docent'])
        vol = r['plaatsen'] <= 0
        plek = '<span class="mc-tag vol">Vol</span>' if vol else (
            f'<span class="mc-tag bijna">Nog {r["plaatsen"]} {"plek" if r["plaatsen"] == 1 else "plekken"}</span>' if r['plaatsen'] <= 3
            else f'<span class="mc-tag ok">{r["plaatsen"]} plekken</span>')
        status = 'vol' if vol else ('bijna' if r['plaatsen'] <= 3 else 'vrij')
        items += f'''<li class="mc-sessie{' is-vol' if vol else ''}" data-datum="{d.isoformat()}" data-loc="{esc(r['locatie'])}" data-docent="{esc(naam)}" data-status="{status}" data-begin="{r['begin']}" data-eind="{r['eind']}">
  <div class="mc-dag"><span class="d">{d.day}</span><span class="m">{MAANDEN[d.month - 1][:3]}</span></div>
  <div class="mc-info"><a class="mc-t" href="#{slug(c['titel'])}">{esc(c['titel'])}</a>
    <p class="mc-meta">{lbl} · {r['begin']}–{r['eind']} · {esc(r['locatie'])} · {esc(naam)}</p></div>
  <div class="mc-r">{plek}<span class="mc-prijs">{prijs(r.get('prijs'))}</span>
    <a class="mc-btn" href="{esc(c['url'])}" target="_blank" rel="noopener">{'Bekijk' if vol else 'Inschrijven'}</a></div>
</li>'''
    rows.append(f'<h3 class="mc-maand">{MAANDEN[m - 1].capitalize()} {j}</h3><ul class="mc-lijst">{items}</ul>')
def opties(waarden, alle, lbl=lambda x: x):
    return f'<option value="">{alle}</option>' + ''.join(f'<option value="{esc(v)}">{esc(lbl(v))}</option>' for v in waarden)
def dlabel(iso):
    x = dt.date.fromisoformat(iso)
    return f'{DAGEN[x.weekday()][:2]} {x.day} {MAANDEN[x.month - 1][:3]} {x.year}'
_rs = [(s[0], s[3], s[4]) for s in sessies]
_doc = lambda c, r: re.sub(r'\s+Trainer en Opleider$', '', r['docent']) if r.get('docent') else docentnaam(c)
FILTER = f'''<form class="mc-filter" id="mc-filter" onsubmit="return false" aria-label="Masterclasses filteren">
  <label><span>Datum</span><select data-f="datum">{opties(sorted({d.isoformat() for d, c, r in _rs}), 'Alle data', dlabel)}</select></label>
  <label><span>Locatie</span><select data-f="loc">{opties(sorted({r['locatie'] for d, c, r in _rs}, key=str.lower), 'Alle locaties')}</select></label>
  <label><span>Docent</span><select data-f="docent">{opties(sorted({_doc(c, r) for d, c, r in _rs}, key=str.lower), 'Alle docenten')}</select></label>
  <label><span>Beschikbaarheid</span><select data-f="status"><option value="">Alles</option><option value="beschikbaar">Nog plek</option><option value="vrij">Ruim plek (4+)</option><option value="bijna">Bijna vol (1–3)</option><option value="vol">Vol</option></select></label>
  <label><span>Begintijd</span><select data-f="begin">{opties(sorted({r['begin'] for d, c, r in _rs}), 'Alle tijden')}</select></label>
  <label><span>Eindtijd</span><select data-f="eind">{opties(sorted({r['eind'] for d, c, r in _rs}), 'Alle tijden')}</select></label>
  <div class="mc-f-acties"><span class="mc-f-tel" id="mc-f-tel" aria-live="polite"></span><button type="reset" class="mc-f-reset">Wis filters</button></div>
</form>
<p class="mc-f-leeg" id="mc-f-leeg" hidden>Geen masterclasses gevonden met deze selectie.</p>'''
FILTER_JS = '''<script>
(function(){var f=document.getElementById('mc-filter');if(!f)return;var sel=f.querySelectorAll('select'),rij=document.querySelectorAll('.mc-sessie'),
tel=document.getElementById('mc-f-tel'),leeg=document.getElementById('mc-f-leeg');
function pas(){var w={};sel.forEach(function(s){w[s.getAttribute('data-f')]=s.value});var n=0;
rij.forEach(function(r){var ok=true;for(var k in w){if(!w[k])continue;var v=r.getAttribute('data-'+k);
if(k==='status'&&w[k]==='beschikbaar'){if(v==='vol')ok=false}else if(v!==w[k])ok=false}r.hidden=!ok;if(ok)n++});
document.querySelectorAll('.mc-lijst').forEach(function(u){var z=!!u.querySelector('.mc-sessie:not([hidden])');u.hidden=!z;var h=u.previousElementSibling;if(h&&h.classList.contains('mc-maand'))h.hidden=!z});
tel.textContent=n+' van '+rij.length+' masterclasses';leeg.hidden=n>0}
sel.forEach(function(s){s.addEventListener('change',pas)});f.addEventListener('reset',function(){setTimeout(pas,0)});
var q=new URLSearchParams(location.search);sel.forEach(function(s){var v=q.get(s.getAttribute('data-f'));if(v)s.value=v});pas();})();
</script>'''
planning = ''.join(rows) if rows else '<p>Er zijn op dit moment geen geplande data bekend. Kijk op het <a href="https://mc.hypothecairplanner.nl/" target="_blank" rel="noopener">opleidingsportaal</a>.</p>'

def dkey(naam):
    w = [slug(x) for x in naam.split() if len(x) > 2]
    return w[-1] if w else slug(naam)

DOC = {k: v for k, v in json.load(open('masterclasses/docenten.json', encoding='utf-8')).items() if isinstance(v, dict)}
LI_ICO = '<svg width="14" height="14" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M4.98 3.5a2.5 2.5 0 11-.02 5 2.5 2.5 0 01.02-5zM3 9h4v12H3zM9 9h3.8v1.7h.05c.53-1 1.83-2.05 3.77-2.05 4.03 0 4.78 2.65 4.78 6.1V21h-4v-5.5c0-1.3-.02-3-1.83-3-1.83 0-2.1 1.43-2.1 2.9V21H9z"/></svg>'
def linkedin(naam):
    url = next((u for t, u in DOC.get(dkey(naam), {}).get('links', []) if 'linkedin.com' in u), '')
    return f' · <a class="mc-li" href="{esc(url)}" target="_blank" rel="noopener" aria-label="LinkedIn van {esc(naam)}">{LI_ICO}LinkedIn</a>' if url else ''

# ---- alle masterclasses ----
kaarten = []
for c in sorted(cur, key=lambda c: c['titel'].lower()):
    naam = docentnaam(c)
    eerst = sorted(((datum(r['datum'])[0], r) for r in c.get('rijen', []) if datum(r['datum'])[0] >= vandaag), key=lambda x: x[0])
    vlg = f'Eerstvolgende: {eerst[0][0].day} {MAANDEN[eerst[0][0].month - 1]} – {esc(eerst[0][1]["locatie"])}' if eerst else 'Nog geen nieuwe data gepland'
    kaarten.append(f'''<article class="card mc-kaart" id="{slug(c['titel'])}">
  <h3 class="mc-kt">{esc(c['titel'])}</h3>
  <p class="mc-punten"><span>{esc(c.get('pe') or '1')} PE-punt NVHP</span><span>SEH {esc(c.get('seh') or 'op aanvraag')}</span><span>{prijs(c.get('prijs'))}</span></p>
  <p class="mc-oms">{esc(kort(c))}</p>
  <div class="mc-docent">{avatar(naam) if naam else ''}<div><p class="mc-dn">{f'<a href="#docent-{dkey(naam)}">{esc(naam)}</a>' if naam else 'Docent op aanvraag'}</p><p class="mc-dl">Docent{linkedin(naam) if naam else ""}</p></div></div>
  <p class="mc-vlg">{vlg}</p>
  <p class="mc-act"><a class="btn" href="{esc(c['url'])}" target="_blank" rel="noopener">Meer informatie en inschrijven &rarr;</a></p>
</article>''')

# ---- onze docenten ----
groep = {}
for c in cur:
    n = docentnaam(c)
    if not n:
        continue
    g = groep.setdefault(dkey(n), {'namen': [], 'cursussen': [], 'tekst': ''})
    g['namen'].append(n)
    g['cursussen'].append(c)
    if not g['tekst']:
        g['tekst'] = re.split(r'\n\s*\n|\d PE[ -]punt|\d NVHP punt', (c.get('docent') or '').strip())[0].strip()
dkaarten = []
# docenten uit docenten.json die (nu) alleen een opleiding geven, ook tonen
for k, v in DOC.items():
    if k not in groep and (v.get('opleidingen') or v.get('toon')):
        groep[k] = {'namen': [v.get('naam', k)], 'cursussen': [], 'tekst': ''}
for k, g in sorted(groep.items(), key=lambda kv: (DOC.get(kv[0], {}).get('naam') or kv[1]['namen'][0]).split()[-1].lower()):
    info = DOC.get(k, {})
    naam = info.get('naam') or min(g['namen'], key=len)
    bio = info.get('bio') or g['tekst'] or 'Informatie op aanvraag.'
    blok = ''
    if g['cursussen']:
        mcs = ''.join(f'<li><a href="#{slug(c["titel"])}">{esc(c["titel"])}</a></li>' for c in sorted(g['cursussen'], key=lambda c: c['titel'].lower()))
        blok += f'<p class="mc-dk-sub">Masterclasses ({len(g["cursussen"])})</p><ul class="mc-dk-lijst">{mcs}</ul>'
    if info.get('opleidingen'):
        ops = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a></li>' if u else f'<li>{esc(t)}</li>' for t, u in info['opleidingen'])
        blok += f'<p class="mc-dk-sub">Opleiding</p><ul class="mc-dk-lijst">{ops}</ul>'
    if info.get('links'):
        lk = ' · '.join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>' for t, u in info['links'])
        blok += f'<p class="mc-dk-links">{lk}</p>'
    eerst = sorted(s for s in sessies if dkey(docentnaam(s[3])) == k)
    if eerst:
        filt = f'masterclasses.html?docent={urllib.parse.quote(eerst[0][4]["docent"].replace(" Trainer en Opleider", ""))}#mc-filter'
        vlg = f'Eerstvolgende masterclass: {eerst[0][0].day} {MAANDEN[eerst[0][0].month - 1]} – {esc(eerst[0][4]["locatie"])} · <a href="{filt}">Bekijk data</a>'
    elif g['cursussen']:
        vlg = 'Nog geen nieuwe masterclassdata gepland'
    else:
        vlg = 'Geeft op dit moment geen masterclass'
    dkaarten.append(f'''<article class="card mc-dk" id="docent-{k}">
  <div class="mc-dk-kop">{avatar(naam).replace('width="56" height="56"', 'width="84" height="84"')}<div><h3>{esc(naam)}</h3><p class="mc-dk-rol">{esc(info.get('rol', 'Docent'))}</p></div></div>
  <p class="mc-dk-bio">{esc(bio)}</p>
  {blok}
  <p class="mc-vlg">{vlg}</p>
</article>''')
DOCENTEN = f'''<h2 class="sec-title mc-alle" id="docenten">Onze docenten</h2>
<p class="mc-dk-intro">De masterclasses en de opleiding tot Hypothecair Planner worden gegeven door ervaren praktijkspecialisten, geselecteerd door de NVHP.</p>
<div class="mc-grid mc-dk-grid">{''.join(dkaarten)}</div>'''

WAAROM = """<section class="mc-waarom" aria-labelledby="mc-waarom-t">
<h2 class="sec-title" id="mc-waarom-t">Waarom deelnemen aan een masterclass?</h2>
<div class="mc-grid mc-w-grid">
<div class="card mc-w"><h3 class="mc-w-t">Ook voor professionals die (nog) geen Hypothecair Planner zijn</h3>
<p>De masterclasses staan open voor iedere hypotheek- en financieel professional, ook als je geen Erkend Hypothecair Planner of NVHP-lid bent. Je schrijft je in via het <a href="https://mc.hypothecairplanner.nl/" target="_blank" rel="noopener">NVHP-opleidingsportaal</a> door je gegevens in te vullen. NVHP-leden loggen in en schrijven zich direct in.</p>
<p>Een masterclass is ook een goede kennismaking met hypothecaire planning en met de opleiding tot Erkend Hypothecair Planner. Zie ook de <a href="syllabus.html">syllabus van de leergang</a>.</p>
<p><a class="btn-n" href="https://mc.hypothecairplanner.nl/" target="_blank" rel="noopener">Naar het opleidingsportaal</a></p></div>
<div class="card mc-w"><h3 class="mc-w-t">Wat levert het je op?</h3><ul class="mc-w-l">
<li><strong>Actuele kennis.</strong> Wet- en regelgeving rond wonen en vermogen verandert elk jaar: het <a href="belastingplan-2027.html">Belastingplan 2027</a>, de nieuwe leennormen en NHG-normen (zie het <a href="normen-2027.html">normen-overzicht</a>), de pensioentransitie en de regels rond schenken en erven.</li>
<li><strong>Sterker in je zorgplicht.</strong> In <a href="kifid-uitspraken.html">Kifid-uitspraken</a> gaat het vaak mis op onderwerpen als scheiding, overbrugging, het fiscale verleden en aflossingsvrij. De masterclasses behandelen precies zulke praktijkvragen.</li>
<li><strong>Uit de praktijk, voor de praktijk.</strong> De docenten zijn ervaren specialisten; je werkt met casussen die je direct kunt toepassen in je adviesgesprekken.</li>
<li><strong>Permanente educatie.</strong> Elke masterclass levert NVHP-punten op; bij veel masterclasses staan ook SEH-punten vermeld (zie per masterclass). Voor Erkend Hypothecair Planners geldt: minimaal drie verschillende masterclasses in 2026 om de titel in 2027 te blijven voeren.</li>
<li><strong>Kwaliteit voor je klant.</strong> Klanten verwachten advies over de hele financiële situatie, niet alleen over de hypotheek. Bredere kennis maakt je advies beter onderbouwd en beter uitlegbaar.</li>
</ul></div>
</div>
</section>"""

opg = dt.datetime.fromisoformat(data['opgehaald'].replace('Z', '+00:00')).date()
body = f'''<h1>Masterclasses</h1>
<div class="intro-box"><p class="kicker">Permanente educatie</p><p>De masterclasses van de NVHP houden de kennis en vaardigheden van de Erkend Hypothecair Planner op peil. Om de titel in 2027 te mogen blijven voeren, volg je in 2026 minimaal drie verschillende masterclasses.</p><p><strong>Geen Hypothecair Planner of geen NVHP-lid? Ook dan ben je welkom:</strong> iedere hypotheek- of financieel professional kan zich inschrijven.</p><p class="meta">Bijgewerkt: {opg.day} {MAANDEN[opg.month - 1]} {opg.year} · {len(sessies)} geplande data · {len(cur)} masterclasses</p></div>
<div class="status-bar" role="note"><p><strong>Let op:</strong> beschikbaarheid en data wijzigen dagelijks. Inschrijven gaat altijd via het <a href="https://mc.hypothecairplanner.nl/" target="_blank" rel="noopener">NVHP-opleidingsportaal</a>; NVHP-leden kunnen daar inloggen; wie geen lid is, schrijft zich in door zijn of haar gegevens in te vullen.</p></div>
<div class="card"><span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18"/></svg></span><h2 class="card-t">Aankomende masterclasses</h2>
{FILTER if rows else ''}{planning}</div>
{FILTER_JS if rows else ''}
{WAAROM}
<h2 class="sec-title mc-alle">Alle masterclasses</h2>
<div class="mc-grid">{''.join(kaarten)}</div>
{DOCENTEN}'''

T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)  # SEO-blok wordt per pagina door tools/seo.py gezet
FOOT = rest[rest.index('\n<section class="band">'):]
h = re.sub(r'<title>.*?</title>', '<title>Masterclasses - FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="NVHP-masterclasses voor hypotheek- en financieel adviseurs, ook voor niet-leden: data, locaties, docenten, PE-punten en prijzen, en waarom deelnemen loont.">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace('<a href="masterclasses.html">', '<a href="masterclasses.html" class="active" aria-current="page">')
page = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + body + '\n</div></section>' + FOOT
page = re.sub(r'(<span class="ico"[^>]*>(?:(?!</span>).)*</span>)\s*(<h2 class="card-t">.*?</h2>)', r'<div class="card-kop">\1\2</div>', page, flags=re.S)
open('masterclasses.html', 'w', encoding='utf-8').write(page)

# zoekindex
zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = [r for r in json.loads(zi[zi.index('['):zi.rindex(']') + 1]) if r.get('p') != 'masterclasses']
for c in cur:
    nxt = sorted((datum(r['datum'])[0], r['locatie']) for r in c.get('rijen', []) if datum(r['datum'])[0] >= vandaag)
    meta = f"Masterclass · {docentnaam(c) or 'docent op aanvraag'}" + (f" · eerstvolgende {nxt[0][0].day} {MAANDEN[nxt[0][0].month - 1][:3]} {nxt[0][1]}" if nxt else '')
    plaatsen = ' '.join(sorted({r['locatie'] for r in c.get('rijen', [])}))
    idx.append({'t': 'Masterclass ' + c['titel'], 'd': kort(c)[:200] + ' ' + docentnaam(c) + ' ' + plaatsen + ' PE opleiding cursus training', 'u': f"masterclasses.html#{slug(c['titel'])}", 'c': meta, 'p': 'masterclasses'})
for k, g in groep.items():
    info = DOC.get(k, {})
    naam = info.get('naam') or min(g['namen'], key=len)
    idx.append({'t': 'Docent ' + naam, 'd': (info.get('bio') or g['tekst'])[:200] + ' ' + ' '.join(c['titel'] for c in g['cursussen']) + ' trainer masterclass',
                'u': f'masterclasses.html#docent-{k}', 'c': 'Docent · ' + info.get('rol', 'Masterclasses'), 'p': 'masterclasses'})
open('assets/zoekindex.js', 'w', encoding='utf-8').write('window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---- data voor roulerende banner (assets/mc-banner-data.js) ----
ban = []
for d, _, lbl, c, r in sessies:
    ban.append({'t': c['titel'], 'd': d.isoformat(), 'b': r['begin'], 'e': r['eind'], 'l': r['locatie'],
                'p': r['plaatsen'], 'u': c['url'], 'a': slug(c['titel'])})
open('assets/mc-banner-data.js', 'w', encoding='utf-8').write(
    'window.FR_MC=' + json.dumps(ban[:40], ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'masterclasses.html: {len(cur)} masterclasses, {len(sessies)} sessies')
