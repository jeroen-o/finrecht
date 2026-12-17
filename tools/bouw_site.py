"""FINrecht.nl – volledige herbouw van de site.

Bouwt alle vaste pagina's (home, alfabet, afkortingen, Belastingplan 2027, wettenbundel, syllabus,
disclaimer) opnieuw uit tools/bouw/ en draait daarna alle generatoren: nieuws, masterclasses, normen,
kifid, belastingplan 2026, opleiding, marketing en seo. Brontekst Belastingplan 2027: tools/bouw/bp2027.html.
Gebruik:  python3 tools/bouw_site.py   (CSS-cachebuster: CSSV hieronder ophogen na CSS-wijzigingen)
"""
import re, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import os as _os
BOUW = _os.path.dirname(_os.path.abspath(__file__)) + '/bouw/'
_os.chdir(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
ORIG = BOUW + 'orig/'
os.chdir(R)
CSSV = '20261217mn'

PAGES = [('index.html', 'Home'), ('alfabet.html', 'Alfabet'), ('afkortingen.html', 'Afkortingen'),
         ('belastingplan-2027.html', 'Belastingplan 2027'), ('wettenbundel.html', 'Wettenbundel'), ('syllabus.html', 'Syllabus'), ('disclaimer.html', 'Disclaimer')]
NAV = None
NAVLBL = {'zoeken-in-alle-wetten.html': 'Zoeken', 'belastingplan-2027.html': 'Belastingplan 2027'}
EXT = []
LID = 'https://www.hypothecairplanner.nl/adviseur/lidmaatschap/lid-worden'
MAIL = 'mailto:info@hypothecairplanner.nl'

HOUSES = '<svg class="houses" width="230" height="122" viewBox="0 0 120 64" aria-hidden="true"><path d="M0 64V22L18 4l18 18v42zM40 64V30l14-14 14 14v34zM72 64V38l10-10 10 10v26z"/></svg>'
CHEV = '<svg class="chev" width="8" height="14" viewBox="0 0 8 14" aria-hidden="true"><path d="M1 1l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>'
SEARCH = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M10 3a7 7 0 015.6 11.2l5.1 5.1-1.4 1.4-5.1-5.1A7 7 0 1110 3zm0 2a5 5 0 100 10 5 5 0 000-10z"/></svg>'

# Lijn-iconen (16px, stroke)
def ico(paths):
    return f'<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg></span>'
I = {
 'scale':  ico('<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 6a3 3 0 006 0zM19 7l-3 6a3 3 0 006 0z"/>'),
 'flag':   ico('<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>'),
 'book':   ico('<path d="M4 4h6a3 3 0 013 3v13a2 2 0 00-2-2H4zM20 4h-6a3 3 0 00-3 3"/><path d="M20 4v14h-7"/>'),
 'euro':   ico('<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5a4 4 0 100 7M7.5 11h6M7.5 13.5h6"/>'),
 'clock':  ico('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
 'perc':   ico('<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>'),
 'shield': ico('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'),
 'globe':  ico('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>'),
 'info':   ico('<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>'),
 'abc':    ico('<path d="M4 18l4-12 4 12M5.5 14h5M15 6v12h3a3 3 0 000-6h-3M15 12h2.5a3 3 0 000-6H15"/>'),
 'list':   ico('<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>'),
 'search': ico('<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>'),
}
CATS = {  # bron-kop -> (titel, ondertitel, icoon)
 'FINANCIËLE WETGEVING - WFT - WWFT - BGFO - TRHK - WCL - NHG - Kifid - AFM': ('Financiële wetgeving', 'Wft · Wwft · BGfo · TRHK · WCL · NHG · Kifid · AFM', 'scale'),
 'GRONDWET': ('Grondwet', '', 'flag'),
 'BURGERLIJK WETBOEK EN OVERIGE WETTEN': ('Burgerlijk Wetboek en overige wetten', '', 'book'),
 'BELASTINGWET': ('Belastingwet', '', 'euro'),
 'PENSIOENWET': ('Pensioenwet', '', 'clock'),
 'TOESLAGEN': ('Toeslagen', '', 'perc'),
 'SOCIALE ZEKERHEID': ('Sociale zekerheid', '', 'shield'),
 'BUITENLAND': ('Buitenland', '', 'globe'),
 'Overige info': ('Overige info en hulpmiddelen', '', 'info'),
 'Afkortingen wet- en regelgeving': ('Afkortingen wet- en regelgeving', '', 'list'),
}

def btn(href, text, ext=False):          # navy knop met pijl (inhoud)
    a = ' target="_blank" rel="noopener"' if ext else ''
    return f'<a class="btn-n" href="{href}"{a}>{text} <span aria-hidden="true">&rarr;</span></a>'

def btn_mint(href, text, ext=False):     # mint knop met chevron (header)
    a = ' target="_blank" rel="noopener"' if ext else ''
    return f'<a class="btn" href="{href}"{a}>{text}{CHEV}</a>'

NAV = [(u, t) for u, t in PAGES if u not in ('disclaimer.html', 'wettenbundel.html', 'syllabus.html')]

def header(cur):
    items = ''.join(f'<li><a href="{u}"{" class=\"active\" aria-current=\"page\"" if u == cur else ""}>{t}</a></li>' for u, t in [(u, NAVLBL.get(u, t)) for u, t in NAV])
    items += ''.join(f'<li><a href="{u}" target="_blank" rel="noopener">{t}</a></li>' for t, u in EXT)
    items += f'<li><a href="belastingplan-2026.html"{" class=\"active\" aria-current=\"page\"" if cur == "belastingplan-2026.html" else ""}>Belastingplan 2026</a></li>'
    items += f'<li><a href="normen-2027.html"{" class=\"active\" aria-current=\"page\"" if cur == "normen-2027.html" else ""}>Normen 2027</a></li>'
    items += f'<li><a href="kifid-uitspraken.html"{" class=\"active\" aria-current=\"page\"" if cur == "kifid-uitspraken.html" else ""}>Kifid</a></li>'
    items += f'<li><a href="nvhp-nieuws.html"{" class=\"active\" aria-current=\"page\"" if cur == "nvhp-nieuws.html" else ""}>NVHP Nieuws</a></li>'
    items += f'<li><a href="wettenbundel.html"{" class=\"active\" aria-current=\"page\"" if cur == "wettenbundel.html" else ""}>Wettenbundel</a></li>'
    items += f'<li><a href="opleiding-hypothecair-planner.html"{" class=\"active\" aria-current=\"page\"" if cur == "opleiding-hypothecair-planner.html" else ""}>Opleiding</a></li>'
    items += f'<li><a href="syllabus.html"{" class=\"active\" aria-current=\"page\"" if cur == "syllabus.html" else ""}>Syllabus</a></li>'
    items += f'<li><a href="masterclasses.html"{" class=\"active\" aria-current=\"page\"" if cur == "masterclasses.html" else ""}>Masterclasses</a></li>'
    items += f'<li><a href="marketing-materialen.html"{" class=\"active\" aria-current=\"page\"" if cur == "marketing-materialen.html" else ""}>Marketing</a></li>'
    return f'''<header class="site-head">
  <div class="head-in">
    <a class="logo fr-logo" href="index.html" aria-label="FINrecht.nl – home"><img src="assets/img/finrecht-icoon.svg" alt="" width="52" height="52"><span class="fr-txt"><span class="fr-word">FIN<span>recht</span><em>.nl</em></span><span class="fr-tag">Wetten voor de financiële dienstverlening</span></span></a>
    <input type="checkbox" id="navtoggle" class="navtoggle" aria-label="Menu openen">
    <label for="navtoggle" class="burger" aria-hidden="true"><span></span><span></span><span></span></label>
    <div class="head-r">
      <div class="head-top">
        {btn_mint(LID, 'Lid worden NVHP', True)}
      </div>
      <nav class="mainnav" aria-label="Hoofdmenu"><ul>{items}</ul></nav>
    </div>
  </div>
  <div class="zoekbalk">
    <div class="wrap">
      <form class="search" id="zoeker" role="search" autocomplete="off" onsubmit="return false">
        {SEARCH}
        <input type="search" id="zoeker-q" role="combobox" placeholder="Zoek in wetten, afkortingen, nieuws, masterclasses en de syllabus…" aria-label="Zoek in wetten, afkortingen, nieuws, masterclasses en de NVHP-syllabus" aria-autocomplete="list" aria-controls="zoeker-res" aria-expanded="false">
        <div class="zoeker-res" id="zoeker-res" role="listbox" hidden></div>
      </form>
    </div>
  </div>
</header>'''

def crumbs(title):
    return ''
    if title == 'Home':
        return '<div class="crumbs"><div class="wrap"><a href="https://www.hypothecairplanner.nl/adviseur" target="_blank" rel="noopener">NVHP Adviseur</a><span class="sep">/</span><span>FINrecht.nl</span></div></div>'
    return f'<div class="crumbs"><div class="wrap"><a href="index.html">FINrecht.nl</a><span class="sep">/</span><span>{title}</span></div></div>'

def intro(kicker, text):
    return f'<div class="intro-box"><p class="kicker">{kicker}</p>{text}</div>'

def card(inner, cls=''):
    return f'<div class="card{(" " + cls) if cls else ""}">{inner}</div>'

def card_head(icon, title, sub=''):
    s = f'<p class="card-sub">{sub}</p>' if sub else ''
    return f'{I[icon]}<h2 class="card-t">{title}</h2>{s}'

import unicodedata
def wet_cards(inner):
    inner = re.sub(r'<p><strong>([A-ZËÏ ]{4,})</strong></p>', r'<h3>\1</h3>', inner)
    inner = re.sub(r'<h3>\s*(?:<br>\s*)*', '<h3>', inner)
    out = []
    for p in re.split(r'(?=<h3>)', inner):
        p = p.strip()
        if not p: continue
        m = re.match(r'<h3>(.*?)</h3>(.*)', p, re.S)
        key = m.group(1).strip()
        t, sub, icon = CATS.get(key, (key, '', 'book'))
        out.append((unicodedata.normalize('NFD', t.lower()).encode('ascii', 'ignore').decode(), card(card_head(icon, t, sub) + m.group(2), 'wet')))
    out.sort(key=lambda x: x[0])
    return '<div class="wet-grid">' + '\n'.join(c for _, c in out) + '</div>'

def footer(src):
    cover = re.search(r'<div class="cover">(<img[^>]+>)</div>', src).group(1).replace('alt=""', 'alt="Omslag Wetgeving Financiële Dienstverlening 2026"')
    bt = re.search(r'<div class="cover">.*?</div><div>(.*?)<p class="c"><a[^>]*href="([^"]+)"', src, re.S)
    body, order = bt.group(1), bt.group(2)
    body = body.replace('<p><strong>Essentieel naslagwerk voor de financiële sector</strong></p>', '')
    body = body.replace('Wetgeving Financiële Dienstverlening 2026', 'Wetgeving Financiële Dienstverlening 2027').replace('per 1 januari 2026', 'per 1 januari 2027').replace('stand van zaken op 1 januari 2026', 'stand van zaken op 1 januari 2027')
    cover = cover.replace('img-4a7797b2.jpg', 'wettenbundel-2027.jpg').replace('Dienstverlening 2026', 'Dienstverlening 2027')
    korting = re.search(r'<div class="wrap korting"><h2>.*?</h2>(.*?)</div></section>', src, re.S).group(1).replace('</a>met', '</a> met')
    plan = re.search(r'<h3>Klaar voor de volgende stap\? Zo word je lid!</h3>(<p>.*?</p>)<h4>Volg de opleiding</h4>(<p>.*?</p>)', src, re.S)
    opl = re.findall(r'<a target="_blank" rel="noopener" href="([^"]+)"><strong>(.*?) – Bekijk de leergang</strong></a>', src)
    oplc = ''.join(f'<div class="opl"><h3>{n}</h3><p>Leergang Hypothecair Planner</p>{btn(u, "Bekijk de leergang", True)}</div>' for u, n in opl)
    global BUNDLE
    BUNDLE = f'''    <div class="card bundle">
      <div class="cover">{cover}</div>
      <div>
        <p class="kicker k-grey">Naslagwerk</p>
        <h2 class="card-h">NVHP – Wettenbundel 2027</h2>
        <p class="lead">Essentieel naslagwerk voor de financiële sector</p>
        {body}
        <p>{btn(order, 'Wettenbundel bestellen', True)}</p>
      </div>
    </div>
    <div class="card gold">
      <p class="kicker k-grey">Voorinschrijving</p>
      <h2 class="card-h">€ 35,- extra korting</h2>
      {korting}
    </div>'''
    return f'''<section class="band">
  <div class="wrap">
{{TEASER}}    <div class="card">
      <p class="kicker k-grey">Meedoen</p>
      <h2 class="card-h">Word ook Hypothecair Planner!</h2>
      <h3 class="mini">Klaar voor de volgende stap? Zo word je lid!</h3>
      {plan.group(1)}
      <h3 class="mini">Volg de opleiding</h3>
      {plan.group(2)}
      <div class="opl-grid">{oplc}</div>
      <p><a href="opleiding-hypothecair-planner.html">Alles over de opleiding tot Hypothecair Planner: stappen, kosten, examen en veelgestelde vragen</a></p>
      <p>{btn(LID, 'Lid worden van de NVHP', True)}</p>
    </div>
    <div class="card">
      <p class="kicker k-grey">Marketing</p>
      <h2 class="card-h">Deel de NVHP-brochures met je klanten</h2>
      <p>Kant-en-klare berichten en afbeeldingen bij de NVHP-brochures en -thema's, met je eigen contactgegevens. Deel ze per e-mail, WhatsApp, LinkedIn, Facebook of Instagram.</p>
      <p><a href="marketing-materialen.html">Naar de marketingmaterialen</a></p>
    </div>
    <p class="note">Mist u een wet of heeft u een aanvulling die andere adviseurs kunnen gebruiken? Laat het weten via <a href="{MAIL}">info@hypothecairplanner.nl</a>.</p>
    <div class="slogan"><p class="slogan-t">Voor een hypotheek die <span class="nw">kl<span class="hart" aria-hidden="true">&#9829;</span><span class="sr">o</span>pt</span></p><p class="slogan-s">Nederlandse Vereniging van Hypothecair Planners</p></div>
  </div>
</section>
</main>
<footer class="site-foot">
  <div class="wrap">
    <a href="https://www.hypothecairplanner.nl" target="_blank" rel="noopener" class="foot-logo-a"><img class="foot-logo" src="assets/img/nvhp-logo-wit.png" alt="NVHP – Nederlandse Vereniging van Hypothecair Planners" width="300" height="189"></a>
    <div class="foot-in">
      <div>
        <p class="foot-h">Nederlandse Vereniging van Hypothecair Planners</p>
        <p>Met een Hypothecair Planner wordt uw hypotheek een financieel plan met een persoonlijk karakter. Voor een hypotheek die kl<span class="hart" aria-hidden="true">&#9829;</span><span class="sr">o</span>pt!</p>
      </div>
      <div class="foot-r">
        <p class="foot-h">Meer weten over de NVHP of andere vragen?</p>
        <p><a href="{MAIL}">info@hypothecairplanner.nl</a><br>De Wel 14-16,<br>3871 MV Hoevelaken<br><a href="tel:+31332542012">033 – 2542012</a></p>
      </div>
    </div>
  </div>
  <div class="wrap"><p class="foot-disc"><strong>Disclaimer</strong> – De informatie op FINrecht.nl is uitsluitend bedoeld voor algemene informatieve doeleinden en vormt geen financieel, juridisch of fiscaal advies. Hoewel wij streven naar actuele en juiste informatie, kunnen hieraan geen rechten worden ontleend. <a href="disclaimer.html">Lees de volledige disclaimer</a>.</p></div>
  <div class="foot-wave" aria-hidden="true">
    <svg width="1400" height="170" viewBox="0 0 1400 170" preserveAspectRatio="none"><path d="M0 170V120C200 30 480 20 760 170Z" fill="#6dad97"/><path d="M500 170C760 90 1100 70 1400 95V170Z" fill="#4b7289"/></svg>
    {HOUSES}
  </div>
  <p class="copy">© 2026 FINrecht.nl – een initiatief van de NVHP</p>
</footer>'''

TEASER_HTML = '''    <div class="card wb-teaser"><img src="assets/img/wettenbundel-2027.jpg" alt="" width="70" height="98"><div><p class="kicker k-grey">Naslagwerk</p><h2 class="card-h">NVHP – Wettenbundel 2027</h2><p>Alle wet- en regelgeving voor de financiële dienstverlening per 1 januari 2027, met € 35,- extra korting bij voorinschrijving.</p></div><p class="wb-btn">''' + btn('wettenbundel.html', 'Bekijk de wettenbundel') + '''</p></div>
'''
_src = open(ORIG + 'index.html').read()
FOOT_WB = footer(_src).replace('{TEASER}', '')
FOOT = FOOT_WB

INTRO = {
 'index.html': ('FINrecht.nl', '<p>Alle relevante wet- en regelgeving voor de financiële dienstverlening op een rij: Wft, BGfo, TRHK, Wwft, NHG, Kifid en de fiscale wetgeving, met directe links naar de wetteksten.</p><p class="meta">Laatste update: 22 februari 2026</p>'),
 'afkortingen.html': ('Afkortingen', '<p>Veelgebruikte afkortingen uit de wet- en regelgeving, elk met een directe link naar de wettekst op wetten.overheid.nl.</p>'),
 'zoeken-in-alle-wetten.html': ('Zoeken', '<p>Vul je zoekopdracht in onderstaande balk in en krijg je antwoord uit het wetboek.</p>'),
 'disclaimer.html': ('Disclaimer', '<p>De voorwaarden voor het gebruik van de informatie op FINrecht.nl.</p>'),
}
TITLES = {'index.html': 'Wetten voor de financiële dienstverlening', 'alfabet.html': 'Alfabet', 'afkortingen.html': 'Afkortingen',
          'zoeken-in-alle-wetten.html': 'Zoeken in alle wetten', 'disclaimer.html': 'Disclaimer',
          'belastingplan-2027.html': 'Wijzigingen belastingplan 2027', 'wettenbundel.html': 'NVHP – Wettenbundel 2027', 'syllabus.html': 'Syllabus Leergang Hypothecaire Planning'}

import unicodedata
def az_blok(html_in):
    lis = re.findall(r'<li>(.*?)</li>', html_in, re.S)
    def sortkey(li):
        t = re.sub(r'<[^>]+>', '', li).strip().lower()
        return unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode()
    lis = sorted(set(lis), key=sortkey)
    groups = {}
    for li in lis:
        L = (sortkey(li)[:1] or '#').upper()
        if not L.isalpha(): L = '#'
        groups.setdefault(L, []).append(li)
    nav = '<nav class="az" aria-label="Spring naar letter">' + ''.join(
        (f'<a href="#letter-{c.lower()}">{c}</a>' if c in groups else f'<span>{c}</span>') for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ') + '</nav>'
    blok = ''.join(f'<div class="az-groep" id="letter-{L.lower()}"><h3 class="az-l">{L}</h3><ul>' + ''.join(f'<li>{li}</li>' for li in groups[L]) + '</ul></div>' for L in sorted(groups))
    return nav + f'<div class="az-lijst">{blok}</div>'

for fn, title in PAGES:
    if fn == 'wettenbundel.html':
        s = open(ORIG + 'index.html').read().replace('<title>FINrecht.nl - Wetten voor de financiële dienstverlening</title>', '<title>FINrecht.nl - NVHP Wettenbundel 2027</title>')
        s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="NVHP – Wettenbundel 2027: Wetgeving Financiële Dienstverlening 2027, compleet naslagwerk per 1 januari 2027. Bestel met € 35,- extra korting.">', s)
    elif fn == 'syllabus.html':
        s = open(ORIG + 'index.html').read().replace('<title>FINrecht.nl - Wetten voor de financiële dienstverlening</title>', '<title>FINrecht.nl - Syllabus Leergang Hypothecaire Planning</title>')
    elif fn == 'belastingplan-2027.html':
        s = open(ORIG + 'index.html').read().replace('<title>FINrecht.nl - Wetten voor de financiële dienstverlening</title>', '<title>FINrecht.nl - Wijzigingen belastingplan 2027</title>')
        s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Wijzigingen uit het Belastingplan 2027 voor hypotheek- en financieel advies: eigen woning, box 1, box 2, box 3 en schenken, met status per maatregel.">', s)
    else:
        s = open(ORIG + fn).read()
    main = re.search(r'<main>(.*?)</main>', s, re.S).group(1)
    secs = re.findall(r'<section class="band"><div class="wrap">(.*?)</div></section>', main, re.S)
    body = [f'<h1>{TITLES[fn]}</h1>']
    if fn == 'index.html':
        body.append(intro(*INTRO[fn]))
        body.append(wet_cards(secs[1]))
        body.append(f'<p class="note">Mis je zaken of zijn er wensen om zaken toe te voegen? Stuur een mail naar <a href="{MAIL}">info@hypothecairplanner.nl</a>. Dank je wel voor je bijdrage.</p>')
    elif fn == 'wettenbundel.html':
        body.append(intro('Wettenbundel', '<p>Het complete naslagwerk met de Nederlandse wet- en regelgeving voor de financiële dienstverlening, samengesteld voor de praktijk van de adviseur.</p>'))
        body.append(BUNDLE)
    elif fn == 'syllabus.html':
        body.append(open(BOUW + 'syllabus_body.html').read())
    elif fn == 'belastingplan-2027.html':
        body.append(open(BOUW + 'bp2027.html').read())
    elif fn == 'zoeken-in-alle-wetten.html':
        body.append(intro(*INTRO[fn]))
        body.append(card(card_head('list', 'Resultaten uit alle links op FINrecht.nl') + '<p class="card-sub" id="zoek-status">Typ bovenaan in het zoekveld om alle wetten, afkortingen en links te doorzoeken.</p><ol class="zoek-lijst" id="zoek-lijst"></ol>', 'wet'))
        body.append(card(card_head('search', 'Zoeken in de wetteksten (Google)') + '<p class="card-sub">Doorzoekt de volledige tekst van wetten.overheid.nl.</p>' + secs[1], 'search-card'))
    elif fn == 'alfabet.html':
        content = secs[1].strip()
        m = re.match(r'(<p>.*?</p>)(.*)', content, re.S)
        body.append(intro('Alfabet', m.group(1)))
        body.append(card(card_head('abc', 'Trefwoorden van A tot Z') + az_blok(m.group(2)), 'wet'))
    elif fn == 'afkortingen.html':
        body.append(intro(*INTRO[fn]))
        content = re.sub(r'^\s*<br>\s*', '', secs[1].strip()).replace('<h3>Afkortingen wet- en regelgeving </h3>', '')
        body.append(card(card_head('list', 'Afkortingen wet- en regelgeving') + az_blok(content), 'wet wide'))
    else:
        body.append(intro(*INTRO[fn]))
        content = re.sub(r'^\s*<br>\s*', '', secs[1].strip())
        content = re.sub(r'<h3>(.*?)</h3>', r'<h2 class="card-h">\1</h2>', content)
        body.append(card(content, 'prose'))
    main_html = '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(body) + '\n</div></section>\n'
    head = re.search(r'(<!DOCTYPE html>.*?)<body>', s, re.S).group(1)
    head = re.sub(r'<link href="https://fonts.googleapis.com/css2[^>]+>', '<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@500;700&family=Ruda:wght@400;500;700&display=swap" rel="stylesheet">', head)
    head = re.sub(r'assets/style\.css[^"]*"', f'assets/style.css?v={CSSV}"', head)
    page = head + '<body>\n<a class="skip" href="#inhoud">Naar inhoud</a>\n' + header(fn) + '\n' + crumbs(title) + '\n' + main_html + (FOOT_WB if fn == 'wettenbundel.html' else FOOT) + f'\n<script src="assets/zoekindex.js?v={CSSV}"></script>\n<script src="assets/zoeker.js?v={CSSV}"></script>\n<script src="assets/mc-banner-data.js?v={CSSV}"></script>\n<script src="assets/mc-banner.js?v={CSSV}"></script>\n</body>\n</html>\n'
    page = re.sub(r'(<span class="ico"[^>]*>(?:(?!</span>).)*</span>)\s*(<h2 class="card-t">.*?</h2>)', r'<div class="card-kop">\1\2</div>', page, flags=re.S)
    page = page.replace('class="gcse-search"', 'class="gcse-searchresults-only" data-queryParameterName="q"')
    page = re.sub(r'https://www\.google\.com/search\?q=(https?://[^"&]+)', lambda m: __import__('urllib.parse').parse.unquote(m.group(1)), page)
    # wetlinks altijd naar de geldende versie (geen vastgezette versiedatum)
    page = re.sub(r'(https?://wetten\.overheid\.nl/BWBR\d+)/\d{4}-\d\d-\d\d(?:/\d+)?/?', r'\1/', page)
    open(fn, 'w').write(page)
    print(fn, len(page))

# ---- zoekindex van alle links ----
import json, html as H
idx, seen = [], set()
def txt(x): return H.unescape(re.sub(r'<[^>]+>', '', x)).replace('\xa0',' ').strip()
for fn, title in PAGES:
    pg = open(fn).read()
    mainpart = pg.split('<main', 1)[1].split('</main>', 1)[0]
    for c in mainpart.split('<div class="card wet')[1:]:
        c = re.split(r'<div class="card(?:"| (?!wet))|<div class="card wet', c)[0]
        cat = txt(re.search(r'<h2 class="card-t">(.*?)</h2>', c).group(1)) if '<h2 class="card-t">' in c else title
        for li in re.findall(r'<li>(.*?)</li>', c, re.S):
            links = re.findall(r'href="([^"]+)"[^>]*>(.*?)</a>', li)
            if not links: continue
            label = re.sub(r'\s+', ' ', txt(li.split('<a', 1)[0]))
            label = re.sub(r'\s*[-–:&]\s*$', '', label).strip() or txt(links[0][1])
            full = re.sub(r'\s+', ' ', txt(li))
            for href, lt in links:
                key = (label.lower(), href)
                if key in seen: continue
                seen.add(key)
                idx.append({'t': label, 'd': full, 'u': href, 'c': cat, 'p': fn})
for r in idx:
    if 'nvhp-syllabus.nl' in r['u']:
        r['t'] = ('Syllabus ' + r['c'].split(' –')[0] + ': ' + r['t']) if r['c'].startswith('Boek') else 'Syllabus: ' + r['t']
        r['d'] = r['d'] + ' – NVHP-syllabus Leergang Hypothecaire Planning'
open('assets/zoekindex.js','w').write('window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',',':')) + ';\n')
print('index', len(idx))

import subprocess; subprocess.run(['python3','tools/nieuws.py'], check=True); subprocess.run(['python3','tools/masterclasses.py'], check=True); subprocess.run(['python3','tools/normen.py'], check=True); subprocess.run(['python3','tools/kifid.py'], check=True); subprocess.run(['python3','tools/belastingplan2026.py'], check=True); subprocess.run(['python3','tools/opleiding.py'], check=True); subprocess.run(['python3','tools/marketing.py'], check=True)
subprocess.run(['python3','tools/seo.py'], check=True)
