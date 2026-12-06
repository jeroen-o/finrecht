#!/usr/bin/env python3
"""FINrecht.nl – NVHP Nieuws generator.

Redactienorm: per week (publicatiedatum) minimaal 4 en maximaal 10 berichten;
het script meldt afwijkingen.

Bouwt uit nieuws/artikelen.json:
  - nvhp-nieuws.html            (overzicht, per week gegroepeerd, nieuwste eerst)
  - nieuws-<slug>.html           (één pagina per artikel)
  - nieuws-items in assets/zoekindex.js (zoekbalk)

Header (met zoekbalk), menu en footer worden overgenomen uit disclaimer.html,
zodat alle pagina's dezelfde opmaak houden. Geen build-stap of externe diensten.

Gebruik:  python3 tools/nieuws.py
"""
import datetime as dt
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)

MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']
SITE = 'https://finrecht.nl/'


def datum_nl(d):
    d = dt.date.fromisoformat(d)
    return f'{d.day} {MAANDEN[d.month - 1]} {d.year}'


def esc(s):
    return html.escape(s, quote=True)


def kaal(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


# ---- sjabloon uit bestaande pagina ----
T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)  # SEO-blok wordt per pagina door tools/seo.py gezet
FOOT = rest[rest.index('\n<section class="band">'):]


def zet_head(titel, omschrijving, canonical):
    h = re.sub(r'<title>.*?</title>', f'<title>{esc(titel)}</title>', HEAD, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">',
               f'<meta name="description" content="{esc(omschrijving)}">', h)
    h = re.sub(r'\s*<link rel="canonical"[^>]*>', '', h)
    h = h.replace('</head>', f'<link rel="canonical" href="{SITE}{canonical}">\n</head>', 1)
    # menu: NVHP Nieuws actief
    h = h.replace(' class="active" aria-current="page"', '')
    h = h.replace('<a href="nvhp-nieuws.html">', '<a href="nvhp-nieuws.html" class="active" aria-current="page">')
    return h


def pagina(titel, omschrijving, fn, body):
    p = zet_head(titel, omschrijving, fn) + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + \
        body + '\n</div></section>' + FOOT
    p = re.sub(r'(<span class="ico"[^>]*>(?:(?!</span>).)*</span>)\s*(<h2 class="card-t">.*?</h2>)', r'<div class="card-kop">\1\2</div>', p, flags=re.S)
    open(fn, 'w', encoding='utf-8').write(p)


ICO_NIEUWS = '<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5h13v14H6a2 2 0 01-2-2z"/><path d="M17 8h3v9a2 2 0 01-2 2"/><path d="M7 9h7M7 12h7M7 15h4"/></svg></span>'
ICO_CHECK = '<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6L9 17l-5-5"/></svg></span>'
ICO_LINK = '<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a5 5 0 007 0l3-3a5 5 0 00-7-7l-1 1"/><path d="M14 10a5 5 0 00-7 0l-3 3a5 5 0 007 7l1-1"/></svg></span>'

import urllib.parse

IC_LI = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M4.98 3.5a2.5 2.5 0 11-.01 5 2.5 2.5 0 01.01-5zM3 9h4v12H3zM9 9h3.8v1.7h.05c.53-1 1.84-2.05 3.78-2.05 4.04 0 4.79 2.66 4.79 6.12V21h-4v-5.5c0-1.31-.02-3-1.83-3-1.83 0-2.11 1.43-2.11 2.9V21H9z"/></svg>'
IC_FB = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M14 8.5V6.8c0-.8.2-1.3 1.4-1.3H17V2.2C16.7 2.1 15.7 2 14.6 2 12.2 2 10.6 3.4 10.6 6.1v2.4H8v3.6h2.6V22H14v-9.9h2.7l.4-3.6z"/></svg>'
IC_WA = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.4.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1 2.7c.1.2 1.8 2.8 4.4 3.9 1.6.7 2.3.8 3.1.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>'
IC_LINK = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 14a5 5 0 007 0l3-3a5 5 0 00-7-7l-1 1"/><path d="M14 10a5 5 0 00-7 0l-3 3a5 5 0 007 7l1-1"/></svg>'
IC_DEEL = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 13.5l6.8 4M15.4 6.5l-6.8 4"/></svg>'


def deelknoppen(pad, titel, oms, compact=False):
    """Deelknoppen zonder externe scripts of tracking: gewone links naar de deel-URL's.
    Plaatje en omschrijving komen uit de Open Graph-tags van de pagina (tools/seo.py)."""
    url = SITE + pad
    q = urllib.parse.quote
    wa = q(f'{titel}\n\n{oms}\n\n{url}')
    knoppen = [
        ('li', f'https://www.linkedin.com/sharing/share-offsite/?url={q(url, safe="")}', IC_LI, 'LinkedIn'),
        ('fb', f'https://www.facebook.com/sharer/sharer.php?u={q(url, safe="")}', IC_FB, 'Facebook'),
        ('wa', f'https://wa.me/?text={wa}', IC_WA, 'WhatsApp'),
    ]
    tt = esc(titel)
    links = ''.join(f'<a class="deel-{k}" href="{esc(h)}" target="_blank" rel="noopener" aria-label="Deel “{tt}” op {n}">{i}<span>{n}</span></a>' for k, h, i, n in knoppen)
    extra = (f'<button type="button" class="deel-kopie" data-url="{esc(url)}" aria-label="Kopieer link naar “{tt}”">{IC_LINK}<span>Kopieer link</span></button>'
             f'<button type="button" class="deel-native" hidden data-url="{esc(url)}" data-titel="{tt}" data-tekst="{esc(oms)}" aria-label="Deel “{tt}” via je telefoon">{IC_DEEL}<span>Delen…</span></button>')
    kop = '' if compact else '<span class="deel-l">Deel dit bericht:</span>'
    return f'<div class="deel{" deel-c" if compact else ""}" role="group" aria-label="Delen">{kop}{links}{extra}</div>'


DEEL_JS = '''<script>
(function(){
document.querySelectorAll('.deel-native').forEach(function(b){ if(navigator.share){b.hidden=false;
 b.addEventListener('click',function(){navigator.share({title:b.dataset.titel,text:b.dataset.tekst,url:b.dataset.url}).catch(function(){});});}});
document.querySelectorAll('.deel-kopie').forEach(function(b){b.addEventListener('click',function(){
 var u=b.dataset.url,s=b.querySelector('span'),o=s.textContent;
 var klaar=function(){s.textContent='Link gekopieerd';setTimeout(function(){s.textContent=o},2000)};
 if(navigator.clipboard){navigator.clipboard.writeText(u).then(klaar,function(){prompt('Kopieer de link:',u)})}else{prompt('Kopieer de link:',u)}});});
})();
</script>'''


VERANTWOORDING = ('<p class="nw-verantw">Dit bericht is een redactionele samenvatting, samengesteld met behulp van AI op basis van de '
                  'genoemde openbare bronnen. Het is geen advies. Controleer altijd de oorspronkelijke bron en de actuele wet- en regelgeving. '
                  'Zie ook de <a href="disclaimer.html">disclaimer</a>.</p>')

data = json.load(open('nieuws/artikelen.json', encoding='utf-8'))
arts = sorted(data['artikelen'], key=lambda a: (a['datum'], a.get('volgorde', 0)), reverse=True)

# ---- artikelpagina's ----
for a in arts:
    fn = f"nieuws-{a['slug']}.html"
    bronnen = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(l)}</a></li>' for l, u in a['bronnen'])
    advies = ''.join(f'<li>{x}</li>' for x in a.get('adviseur', []))
    comp = f'<div class="status-bar" role="note"><p><strong>Compliance:</strong> {a["compliance"]}</p></div>' if a.get('compliance') else ''
    gerel = [b for b in arts if b is not a and b['categorie'] == a['categorie']][:3] or \
            [b for b in arts if b is not a][:3]
    gerel_html = ''.join(f'<li><a href="nieuws-{b["slug"]}.html">{esc(b["titel"])}</a></li>' for b in gerel)
    body = f'''<p class="nw-terug"><a href="nvhp-nieuws.html">&larr; Alle NVHP Nieuws</a></p>
<h1>{esc(a['titel'])}</h1>
<div class="intro-box"><p class="kicker">{esc(a['categorie'])}</p><p>{a['lead']}</p><p class="meta">{datum_nl(a['datum'])} · Bron: {esc(a['bronnaam'])}</p></div>
{deelknoppen(fn, a['titel'], kaal(a['lead']))}
{comp}
<div class="card prose nw-body">{ICO_NIEUWS}{''.join(f'<p>{p}</p>' if not p.startswith('<') else re.sub(r'<(/?)h3>', r'<\1h2 class="nw-sub">', p) for p in a['tekst'])}</div>
{f'<div class="card nw-adv">{ICO_CHECK}<h2 class="card-t">Wat betekent dit voor de adviseur?</h2><ul>{advies}</ul></div>' if advies else ''}
<div class="card">{ICO_LINK}<h2 class="card-t">Bronnen</h2><ul class="bron-lijst">{bronnen}</ul>{VERANTWOORDING}</div>
<div class="card"><h2 class="card-t">Meer NVHP Nieuws</h2><ul class="bron-lijst">{gerel_html}</ul></div>
{DEEL_JS}'''
    pagina(f"{a['titel']} - NVHP Nieuws - FINrecht.nl", kaal(a['lead'])[:300], fn, body)

# ---- overzicht: per week (op publicatiedatum), nieuwste week eerst ----
def weekbereik(j, w):
    ma = dt.date.fromisocalendar(j, w, 1)
    zo = ma + dt.timedelta(days=6)
    if ma.month == zo.month:
        return f'{ma.day}–{zo.day} {MAANDEN[zo.month - 1]} {zo.year}'
    return f'{ma.day} {MAANDEN[ma.month - 1]} – {zo.day} {MAANDEN[zo.month - 1]} {zo.year}'


weken = {}
for a in arts:
    j, w, _ = dt.date.fromisoformat(a['datum']).isocalendar()
    weken.setdefault((j, w), []).append(a)
blokken, weeknav = [], []
for (j, w), lijst in sorted(weken.items(), reverse=True):
    lijst.sort(key=lambda a: (a['datum'], a.get('volgorde', 0)), reverse=True)
    wid = f'week-{j}-{w:02d}'
    items = ''.join(f'''<article class="nw-item">
  <p class="nw-cat"><span>{esc(a['categorie'])}</span> · {datum_nl(a['datum'])}</p>
  <h3><a href="nieuws-{a['slug']}.html">{esc(a['titel'])}</a></h3>
  <p>{a['lead']}</p>
  <p class="nw-bron">Bron: {esc(a['bronnaam'])}</p>
  {deelknoppen('nieuws-' + a['slug'] + '.html', a['titel'], kaal(a['lead']), compact=True)}
</article>''' for a in lijst)
    n = len(lijst)
    blokken.append(f'<section class="nw-week" id="{wid}" aria-labelledby="{wid}-t"><h2 class="sec-title" id="{wid}-t">Week {w} <span class="nw-wk-dat">{weekbereik(j, w)} · {n} {"bericht" if n == 1 else "berichten"}</span></h2><div class="nw-grid">{items}</div></section>')
    weeknav.append(f'<a href="#{wid}">Week {w}<span> ({n})</span></a>')
# ---- norm: 4 t/m 8 berichten per week (lopende week alleen max. 8) ----
MIN_WEEK, MAX_WEEK = 4, 10
huidige = dt.date.today().isocalendar()[:2]
if weken:
    eerste = dt.date.fromisocalendar(*min(weken), 1)
    d0 = eerste
    while d0 <= dt.date.today():
        k = tuple(d0.isocalendar()[:2])
        if k not in weken and k != tuple(huidige):
            print(f'LET OP: week {k[1]}-{k[0]} heeft 0 berichten (norm {MIN_WEEK}–{MAX_WEEK})')
        d0 += dt.timedelta(days=7)
for (j, w), lijst in sorted(weken.items()):
    n = len(lijst)
    if n > MAX_WEEK or (n < MIN_WEEK and (j, w) != tuple(huidige)):
        print(f'LET OP: week {w}-{j} heeft {n} berichten (norm {MIN_WEEK}–{MAX_WEEK})')
weeknav_html = '<nav class="nw-weeknav" aria-label="Spring naar week"><span class="nw-wn-l">Weken:</span>' + ''.join(weeknav) + '</nav>'
cats = sorted({a['categorie'] for a in arts})
filt = '<div class="nw-filter" role="group" aria-label="Filter op onderwerp"><button type="button" class="on" data-cat="">Alles</button>' + \
       ''.join(f'<button type="button" data-cat="{esc(c)}">{esc(c)}</button>' for c in cats) + '</div>'
script = '''<script>
(function(){var b=document.querySelectorAll('.nw-filter button');b.forEach(function(k){k.addEventListener('click',function(){
var c=k.getAttribute('data-cat');b.forEach(function(x){x.classList.toggle('on',x===k)});
document.querySelectorAll('.nw-item').forEach(function(i){i.hidden=c&&i.querySelector('.nw-cat span').textContent!==c});
document.querySelectorAll('.nw-week').forEach(function(s){s.hidden=!s.querySelector('.nw-item:not([hidden])');
var l=document.querySelector('.nw-weeknav a[href="#'+s.id+'"]');if(l)l.hidden=s.hidden;});});});})();
</script>'''
body = f'''<h1>NVHP Nieuws</h1>
<div class="intro-box"><p class="kicker">NVHP Nieuws</p><p>Elke week de belangrijkste ontwikkelingen voor de Hypothecair Planner: standpunten en persberichten van de NVHP, nieuws uit de branche, fiscale standpunten van de Kennisgroepen van de Belastingdienst en praktijktips.</p><p class="meta">Laatste editie: {datum_nl(max(a['editie'] for a in arts))}</p></div>
{deelknoppen('nvhp-nieuws.html', 'NVHP Nieuws – actueel voor de Hypothecair Planner', 'Elke week de belangrijkste ontwikkelingen voor de Hypothecair Planner: NVHP-standpunten, branchenieuws, Kennisgroepen Belastingdienst en praktijktips.').replace('Deel dit bericht:', 'Deel NVHP Nieuws:')}
{weeknav_html}
{filt}
{''.join(blokken)}
{VERANTWOORDING}
{script}
{DEEL_JS}'''
pagina('NVHP Nieuws - FINrecht.nl',
       'Wekelijks actueel nieuws voor de Hypothecair Planner: NVHP-standpunten, branchenieuws, Kennisgroepen Belastingdienst en praktijktips.',
       'nvhp-nieuws.html', body)

# ---- zoekindex bijwerken ----
zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if not r.get('p', '').startswith('nieuws')]
idx.append({'t': 'NVHP Nieuws', 'd': 'Wekelijks nieuws voor de Hypothecair Planner', 'u': 'nvhp-nieuws.html', 'c': 'NVHP Nieuws', 'p': 'nieuws'})
for a in arts:
    idx.append({'t': a['titel'], 'd': kaal(a['lead']) + ' ' + a['categorie'], 'u': f"nieuws-{a['slug']}.html",
                'c': 'NVHP Nieuws · ' + datum_nl(a['datum']), 'p': 'nieuws'})
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')

# ---- verweesde artikelpagina's opruimen ----
geldig = {f"nieuws-{a['slug']}.html" for a in arts}
for f in os.listdir('.'):
    if f.startswith('nieuws-') and f.endswith('.html') and f not in geldig:
        os.remove(f)
print(f'{len(arts)} artikelen, {len(weken)} week/weken, zoekindex {len(idx)}')
