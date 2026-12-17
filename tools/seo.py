#!/usr/bin/env python3
"""FINrecht.nl – SEO/GEO-nabewerking (idempotent).

Per pagina:
  - unieke <title> en meta description (waar nodig)
  - canonical, robots, Open Graph, Twitter Card
  - JSON-LD: WebSite + Organization, BreadcrumbList, NewsArticle (nieuws),
    Course/CourseInstance + Person (masterclasses), CollectionPage (overzichten)
Sitebreed:
  - sitemap.xml, robots.txt, llms.txt (samenvatting voor AI-zoekmachines)

Alles staat tussen <!--seo--> en <!--/seo--> en wordt bij elke run vervangen.
Gebruik:  python3 tools/seo.py   (na nieuws.py en masterclasses.py)
"""
import datetime as dt
import glob
import html
import json
import os
import re
import subprocess
from zoneinfo import ZoneInfo

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
SITE = 'https://finrecht.nl/'
NAAM = 'FINrecht.nl'
TZ = ZoneInfo('Europe/Amsterdam')
VANDAAG = dt.date.today()
OG_IMG = SITE + 'assets/img/og-finrecht.png' if os.path.exists('assets/img/og-finrecht.png') else SITE + 'assets/img/nvhp-logo-wit.png'

# Vaste pagina's: (titel, omschrijving, kruimelpad-label, prioriteit)
PAGINAS = {
    'index.html': ('FINrecht.nl – Wetten en regelgeving voor de financiële dienstverlening',
                   'Overzicht van wetten en regelgeving voor de financiële dienstverlening en de Hypothecair Planner: Wft, BGfo, Wwft, belastingen, pensioen, toeslagen en sociale zekerheid, met directe links naar wetten.overheid.nl.',
                   None, '1.0'),
    'alfabet.html': ('Wetten A–Z voor de financiële dienstverlening | FINrecht.nl',
                     'Alle wetten en regelingen voor financieel advies alfabetisch op een rij, met directe links naar de actuele tekst op wetten.overheid.nl.',
                     'Alfabet', '0.8'),
    'afkortingen.html': ('Afkortingen van wetten en regelgeving (Wft, BGfo, Wwft) | FINrecht.nl',
                         'Wat betekent Wft, BGfo, Wwft, AOW of Awir? Alle afkortingen van wetten en regelgeving voor de financiële dienstverlening van A tot Z, met links naar de wettekst.',
                         'Afkortingen', '0.8'),
    'belastingplan-2027.html': ('Belastingplan 2027: wijzigingen voor hypotheek- en financieel advies | FINrecht.nl',
                                'Wijzigingen uit het Belastingplan 2027 voor hypotheek- en financieel advies: eigen woning, box 1, box 2, box 3 en schenken, met status per maatregel en links naar belastingdienst.nl.',
                                'Belastingplan 2027', '0.9'),
    'belastingplan-2026.html': ('Belastingplan 2026: alle wijzigingen en parameters | FINrecht.nl',
                                'Alle belangrijke belastingwijzigingen per 2026 op één pagina: box 1, Wet Hillen, box 3, arbeidskorting, schenk- en erfbelasting, overdrachtsbelasting en alle fiscale parameters 2025-2026.',
                                'Belastingplan 2026', '0.8'),
    'normen-2027.html': ('Normen 2027: leennormen, NHG, box 3, schenken | FINrecht.nl',
                         'Normen en bedragen 2026 en 2027 voor de hypothecair planner: leennormen, NHG-kostengrens, eigen woning, box 1, box 3, schenk- en erfbelasting, AOW en pensioen. Met status en bron per regel.',
                         'Normen 2027', '0.9'),
    'kifid-uitspraken.html': ('Kifid-uitspraken hypotheekadvies, met duiding | FINrecht.nl',
                              'Kifid-uitspraken over hypotheekadvies met duiding: zorgplicht, aflossingsvrij, renteaanpassing, oversluiten, ORV, scheiding en kosten. Wat kan de Hypothecair Planner ervan leren?',
                              'Kifid-uitspraken', '0.9'),
    'opleiding-hypothecair-planner.html': ('Opleiding hypotheekadviseur: word Erkend Hypothecair Planner | FINrecht.nl',
                                           'Opleiding hypotheekadviseur op hbo-niveau: van Wft Hypothecair Krediet naar Erkend Hypothecair Planner. Leergang (10 lesdagen), examen, kosten, startdata en de drie opleidingsinstituten op een rij.',
                                           'Opleiding Hypothecair Planner', '0.9'),
    'marketing-materialen.html': ('Marketingmaterialen voor de Hypothecair Planner | FINrecht.nl',
                                  'Kant-en-klare berichten en afbeeldingen bij de NVHP-brochures en -thema\'s. Vul je eigen gegevens in en deel via e-mail, WhatsApp, LinkedIn, Facebook of Instagram.',
                                  'Marketingmaterialen', '0.7'),
    'wettenbundel.html': ('NVHP Wettenbundel 2027 – Wetgeving Financiële Dienstverlening | FINrecht.nl',
                          'NVHP Wettenbundel 2027: Wetgeving Financiële Dienstverlening, compleet naslagwerk per 1 januari 2027 voor de financieel adviseur en Hypothecair Planner.',
                          'Wettenbundel', '0.6'),
    'syllabus.html': ('Syllabus Leergang Hypothecaire Planning (NVHP) | FINrecht.nl',
                      'De vier NVHP-leerboeken van de Leergang Hypothecaire Planning (editie 2025) voor de opleiding tot Erkend Hypothecair Planner: recht en fiscaliteit, planning, financieren en de klant in beeld.',
                      'Syllabus', '0.7'),
    'nvhp-nieuws.html': ('NVHP Nieuws – actueel voor de Hypothecair Planner | FINrecht.nl',
                         None, 'NVHP Nieuws', '0.9'),
    'masterclasses.html': ('NVHP Masterclasses – data, locaties en docenten | FINrecht.nl',
                           None, 'Masterclasses', '0.9'),
    'disclaimer.html': ('Disclaimer | FINrecht.nl',
                        'Disclaimer van FINrecht.nl: de informatie is met zorg samengesteld maar is geen advies; raadpleeg altijd de actuele wet- en regelgeving.',
                        'Disclaimer', '0.2'),
}
UITSLUITEN = {'zoeken-in-alle-wetten.html'}  # doorverwijzing, noindex


def esc(s):
    return html.escape(s, quote=True)


def kaal(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()


def kort(s, n=300):
    s = kaal(s)
    return s if len(s) <= n else s[:n].rsplit(' ', 1)[0] + '…'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'


def gitdatum(fn):
    try:
        if subprocess.run(['git', 'diff', '--quiet', 'HEAD', '--', fn]).returncode:
            return VANDAAG.isoformat()  # gewijzigd t.o.v. laatste commit
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', fn], capture_output=True, text=True).stdout.strip()
        return d or VANDAAG.isoformat()
    except Exception:
        return VANDAAG.isoformat()


ORG = {'@type': 'Organization', '@id': SITE + '#org', 'name': NAAM, 'url': SITE,
       'logo': SITE + 'assets/img/finrecht-icoon.svg'}
WEBSITE = {'@type': 'WebSite', '@id': SITE + '#website', 'name': NAAM, 'url': SITE, 'inLanguage': 'nl-NL',
           'description': PAGINAS['index.html'][1], 'publisher': {'@id': SITE + '#org'}}


def kruimel(*items):
    lijst = [('Home', SITE)] + list(items)
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(lijst)]}


# ---- gegevens ----
ARTS = {}
if os.path.exists('nieuws/artikelen.json'):
    for a in json.load(open('nieuws/artikelen.json', encoding='utf-8'))['artikelen']:
        ARTS[f"nieuws-{a['slug']}.html"] = a
MC = json.load(open('masterclasses/data.json', encoding='utf-8')) if os.path.exists('masterclasses/data.json') else {'cursussen': []}
DOC = json.load(open('masterclasses/docenten.json', encoding='utf-8')) if os.path.exists('masterclasses/docenten.json') else {}


def prijs_num(p):
    m = re.search(r'([\d.]+),(\d{2})', p or '')
    return f"{m.group(1).replace('.', '')}.{m.group(2)}" if m else None


def persoon(naam):
    for k, d in DOC.items():
        if not isinstance(d, dict):
            continue
        if d.get('naam', '').lower() == (naam or '').lower():
            p = {'@type': 'Person', 'name': d['naam']}
            if d.get('rol'):
                p['jobTitle'] = d['rol']
            same = [u for _, u in d.get('links', []) if u.startswith('http')]
            if same:
                p['sameAs'] = same
            return p
    return {'@type': 'Person', 'name': naam} if naam else None


def mc_ld():
    cursussen = []
    for c in MC.get('cursussen', []):
        inst = []
        for r in c.get('rijen', []):
            try:
                d = dt.datetime.strptime(r['datum'], '%d-%m-%Y').date()
            except Exception:
                continue
            if d < VANDAAG:
                continue

            def ts(t):
                h, m = (t or '00:00').split(':')
                return dt.datetime(d.year, d.month, d.day, int(h), int(m), tzinfo=TZ).isoformat()
            ci = {'@type': 'CourseInstance', 'courseMode': 'onsite', 'startDate': ts(r.get('begin')),
                  'endDate': ts(r.get('eind')), 'inLanguage': 'nl',
                  'location': {'@type': 'Place', 'name': r.get('locatie') or 'Nederland',
                               'address': {'@type': 'PostalAddress', 'addressLocality': r.get('locatie') or '', 'addressCountry': 'NL'}}}
            p = persoon(r.get('docent'))
            if p:
                ci['instructor'] = p
            pn = prijs_num(r.get('prijs') or c.get('prijs'))
            if pn:
                ci['offers'] = {'@type': 'Offer', 'price': pn, 'priceCurrency': 'EUR', 'url': c['url'],
                                'availability': 'https://schema.org/' + ('SoldOut' if r.get('plaatsen') == 0 else 'InStock')}
            inst.append(ci)
        if not inst:
            continue
        oms = kort(re.sub(r'^\s*' + re.escape(c['titel']) + r'\s*', '', c.get('oms') or ''), 500) or c['titel']
        cursussen.append({'@type': 'Course', 'name': c['titel'], 'description': oms, 'url': c['url'], 'inLanguage': 'nl',
                          'provider': {'@type': 'Organization', 'name': 'NVHP – Nederlandse Vereniging van Hypothecair Planners',
                                       'url': 'https://www.hypothecairplanner.nl/'},
                          'hasCourseInstance': inst})
    return cursussen


# ---- per pagina ----
def laad(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


KIFID = laad('kifid/uitspraken.json')
OPLEIDING = laad('opleiding/ld.json')
if KIFID:
    KIFID['uitspraken'].sort(key=lambda u: u['datum'], reverse=True)
NORMEN = laad('normen/data.json')


def kifid_id(u):
    return ('cvb-' if u['instantie'].startswith('Commissie van Beroep') else 'gc-') + re.sub(r'[^a-z0-9]+', '-', u['nummer'].lower()).strip('-')


def verwerk(fn):
    s = open(fn, encoding='utf-8').read()
    s = re.sub(r'\n?<!--seo-->.*?<!--/seo-->', '', s, flags=re.S)
    s = re.sub(r'\s*<link rel="canonical"[^>]*>', '', s)
    url = SITE if fn == 'index.html' else SITE + fn
    ogf = 'assets/img/og/' + fn.replace('.html', '.png')
    og_img = SITE + ogf if os.path.exists(ogf) else OG_IMG

    titel = kaal(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)">', s)
    oms = html.unescape(m.group(1)) if m else ''
    graph = [ORG, WEBSITE]
    ogtype = 'website'
    extra_meta = ''

    if fn in PAGINAS:
        t, o, label, _ = PAGINAS[fn]
        titel = t or titel
        if fn == 'masterclasses.html':
            n = sum(1 for c in mc_ld() for _ in c['hasCourseInstance'])
            o = f'Overzicht van {n} aankomende NVHP-masterclasses voor de Hypothecair Planner: data, locaties, begin- en eindtijden, beschikbaarheid, PE-punten en docenten.' if n else oms
        if fn == 'nvhp-nieuws.html' and ARTS:
            ed = max(a['editie'] for a in ARTS.values())
            o = f'Wekelijks actueel nieuws voor de Hypothecair Planner (editie {ed}): NVHP-standpunten, branchenieuws, Kennisgroepen Belastingdienst en praktijktips.'
        oms = o or oms
        page = {'@type': 'CollectionPage' if fn in ('alfabet.html', 'afkortingen.html', 'nvhp-nieuws.html', 'masterclasses.html', 'kifid-uitspraken.html') else 'WebPage',
                '@id': url + '#pagina', 'url': url, 'name': titel, 'description': oms, 'inLanguage': 'nl-NL',
                'isPartOf': {'@id': SITE + '#website'}, 'dateModified': gitdatum(fn)}
        graph.append(page)
        if label:
            graph.append(kruimel((label, url)))
        if fn == 'nvhp-nieuws.html':
            arts = sorted(ARTS.items(), key=lambda kv: (kv[1]['editie'], kv[1].get('volgorde', 0)), reverse=True)
            page['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'url': SITE + f, 'name': a['titel']} for i, (f, a) in enumerate(arts)]}
        if fn == 'masterclasses.html':
            graph.extend(mc_ld())
        if fn == 'kifid-uitspraken.html' and KIFID:
            page['dateModified'] = KIFID['peildatum']
            page['about'] = ['Kifid', 'hypotheekadvies', 'zorgplicht', 'klachtenbehandeling financiële dienstverlening']
            page['mainEntity'] = {'@type': 'ItemList', 'numberOfItems': len(KIFID['uitspraken']), 'itemListElement': [
                {'@type': 'ListItem', 'position': i + 1, 'url': url + '#' + kifid_id(u),
                 'name': f"Kifid {u['nummer']}: {u['titel']}",
                 'description': kort(' '.join(u.get('lessen', [])), 300)} for i, u in enumerate(KIFID['uitspraken'])]}
        if fn == 'opleiding-hypothecair-planner.html' and OPLEIDING:
            page['dateModified'] = OPLEIDING['peildatum']
            page['about'] = ['opleiding hypotheekadviseur', 'Erkend Hypothecair Planner', 'Leergang Hypothecair Planner', 'Wft Hypothecair Krediet']
            page['audience'] = {'@type': 'Audience', 'audienceType': 'hypotheekadviseurs en financieel adviseurs'}
            page['isBasedOn'] = OPLEIDING['bronnen']
            graph.extend(OPLEIDING['graph'])
        if fn == 'normen-2027.html' and NORMEN:
            page['dateModified'] = NORMEN['peildatum']
            bronnen = sorted({b[1] for g in NORMEN['groepen'] for r in g['rijen'] for b in r.get('bronnen', [])})
            graph.append({'@type': 'Dataset', '@id': url + '#dataset', 'name': 'Normen en bedragen 2026 en 2027 voor hypotheek- en financieel advies',
                          'description': oms, 'url': url, 'inLanguage': 'nl-NL', 'temporalCoverage': '2026/2027',
                          'spatialCoverage': 'Nederland', 'dateModified': NORMEN['peildatum'],
                          'creator': {'@id': SITE + '#org'}, 'publisher': {'@id': SITE + '#org'},
                          'isAccessibleForFree': True, 'isBasedOn': bronnen,
                          'variableMeasured': [r['norm'] for g in NORMEN['groepen'] for r in g['rijen']]})
    elif fn in ARTS:
        a = ARTS[fn]
        ogtype = 'article'
        titel = f"{a['titel']} | FINrecht.nl"
        oms = kort(a['lead'], 300)
        graph.append({'@type': 'NewsArticle', '@id': url + '#artikel', 'mainEntityOfPage': url, 'url': url,
                      'headline': a['titel'][:110], 'description': oms, 'inLanguage': 'nl-NL',
                      'datePublished': a['editie'], 'dateModified': a['editie'], 'articleSection': a['categorie'],
                      'image': [og_img], 'author': {'@id': SITE + '#org'}, 'publisher': {'@id': SITE + '#org'},
                      'isBasedOn': [u for _, u in a.get('bronnen', [])],
                      'about': a['categorie'],
                      'abstract': kaal(a['lead'])})
        graph.append(kruimel(('NVHP Nieuws', SITE + 'nvhp-nieuws.html'), (a['titel'], url)))
        extra_meta = (f'<meta property="article:published_time" content="{a["editie"]}">\n'
                      f'<meta property="article:section" content="{esc(a["categorie"])}">\n')
    else:
        return None

    s = re.sub(r'<title>.*?</title>', f'<title>{esc(titel)}</title>', s, count=1, flags=re.S)
    if m:
        s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(oms)}">', s, count=1)
    else:
        s = s.replace('</title>', f'</title>\n<meta name="description" content="{esc(oms)}">', 1)

    blok = ('<!--seo-->\n'
            f'<link rel="canonical" href="{url}">\n'
            '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">\n'
            '<meta name="theme-color" content="#234765">\n'
            f'<meta property="og:type" content="{ogtype}">\n'
            f'<meta property="og:site_name" content="{NAAM}">\n'
            '<meta property="og:locale" content="nl_NL">\n'
            f'<meta property="og:title" content="{esc(titel)}">\n'
            f'<meta property="og:description" content="{esc(oms)}">\n'
            f'<meta property="og:url" content="{url}">\n'
            f'<meta property="og:image" content="{og_img}">\n'
            '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
            f'<meta property="og:image:alt" content="{NAAM} – Wetten voor de financiële dienstverlening">\n'
            + extra_meta +
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{esc(titel)}">\n'
            f'<meta name="twitter:description" content="{esc(oms)}">\n'
            f'<meta name="twitter:image" content="{og_img}">\n'
            '<link rel="sitemap" type="application/xml" href="/sitemap.xml">\n'
            + ld({'@context': 'https://schema.org', '@graph': graph}) +
            '\n<!--/seo-->')
    s = s.replace('</head>', blok + '\n</head>', 1)
    open(fn, 'w', encoding='utf-8').write(s)
    return url, titel, oms


resultaten = {}
for fn in sorted(glob.glob('*.html')):
    if fn in UITSLUITEN:
        continue
    r = verwerk(fn)
    if r:
        resultaten[fn] = r

# ---- sitemap.xml ----
regels = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for fn, (url, _, _) in resultaten.items():
    prio = PAGINAS[fn][3] if fn in PAGINAS else '0.7'
    freq = 'weekly' if fn in ('nvhp-nieuws.html', 'masterclasses.html', 'index.html') else 'monthly'
    lm = ARTS[fn]['editie'] if fn in ARTS else gitdatum(fn)
    regels.append(f'  <url><loc>{url}</loc><lastmod>{lm}</lastmod><changefreq>{freq}</changefreq><priority>{prio}</priority></url>')
for fn in sorted(os.listdir('deel')) if os.path.isdir('deel') else []:
    if fn.endswith('.html'):
        regels.append(f'  <url><loc>{SITE}deel/{fn}</loc><lastmod>{gitdatum("deel/" + fn)}</lastmod><changefreq>monthly</changefreq><priority>0.5</priority></url>')
regels.append('</urlset>')
open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(regels) + '\n')

# ---- robots.txt ----
open('robots.txt', 'w', encoding='utf-8').write(
    'User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: https://finrecht.nl/sitemap.xml\n')

# ---- llms.txt (GEO) ----
L = [f'# {NAAM}', '',
     '> Naslagsite met wetten en regelgeving voor de financiële dienstverlening en de Hypothecair Planner: '
     'Wft, BGfo, Wwft, belastingen (eigen woning, box 1/2/3, schenken en erven), pensioen, toeslagen en sociale zekerheid, '
     'met directe links naar de officiële tekst op wetten.overheid.nl. Daarnaast wekelijks NVHP Nieuws, het Belastingplan 2027, '
     'een normen-overzicht 2026/2027 (leennormen, NHG, eigen woning, box 1/3, schenken en erven, AOW), Kifid-uitspraken over hypotheekadvies '
     'met lessen voor de adviseur, en een actueel overzicht van NVHP-masterclasses, plus uitleg over de opleiding tot hypotheekadviseur en Erkend Hypothecair Planner '
     '(Leergang Hypothecair Planner, examen, kosten en opleidingsinstituten).', '',
     'Taal: Nederlands. De informatie is geen advies; raadpleeg altijd de actuele wettekst (zie de disclaimer).', '',
     '## Hoofdpagina\'s', '']
for fn in PAGINAS:
    if fn in resultaten:
        url, t, o = resultaten[fn]
        L.append(f'- [{t.split(" | ")[0]}]({url}): {o}')
if ARTS:
    L += ['', '## NVHP Nieuws (laatste editie)', '']
    for fn, a in sorted(ARTS.items(), key=lambda kv: (kv[1]['editie'], kv[1].get('volgorde', 0)), reverse=True)[:20]:
        L.append(f"- [{a['titel']}]({SITE}{fn}): {kort(a['lead'], 200)} ({a['editie']}, {a['categorie']})")
if NORMEN:
    L += ['', f"## Normen 2026 en 2027 (stand {NORMEN['peildatum']}; status geldt voor 2027)", '']
    for g in NORMEN['groepen']:
        for r in g['rijen']:
            L.append(f"- {r['norm']}: 2026 {r.get('w2026', '–')}; 2027 {r.get('w2027', '–')} ({r.get('status', 'onbekend')}). "
                     f"Bron: {', '.join(b[1] for b in r.get('bronnen', [])[:2])} – {SITE}normen-2027.html#{g['id']}")
if OPLEIDING:
    L += ['', f"## Opleiding hypotheekadviseur / Erkend Hypothecair Planner (stand {OPLEIDING['peildatum']})", '',
          f"Pagina: {SITE}opleiding-hypothecair-planner.html", '']
    for q in next(g for g in OPLEIDING['graph'] if g['@type'] == 'FAQPage')['mainEntity']:
        L.append(f"- {q['name']} {q['acceptedAnswer']['text']}")
if KIFID:
    L += ['', f"## Kifid-uitspraken over hypotheekadvies, met lessen voor de adviseur (stand {KIFID['peildatum']})", '']
    for u in KIFID['uitspraken']:
        L.append(f"- [Kifid {u['nummer']} ({u['datum']}, {u['instantie']}, {u['uitkomst']}): {u['titel']}]({SITE}kifid-uitspraken.html#{kifid_id(u)}): "
                 f"{kort(u['oordeel'], 220)} Les: {kort(u['lessen'][0], 200) if u.get('lessen') else ''}")
mcs = mc_ld()
if mcs:
    L += ['', '## Masterclasses (aankomend)', '',
          f'Bron en inschrijving: https://mc.hypothecairplanner.nl/ – overzicht op {SITE}masterclasses.html', '']
    for c in mcs:
        eerste = c['hasCourseInstance'][0]
        L.append(f"- {c['name']}: eerstvolgende {eerste['startDate'][:10]} in {eerste['location']['name']}"
                 f" ({len(c['hasCourseInstance'])} data)")
L += ['', '## Optioneel', '', f'- [Sitemap]({SITE}sitemap.xml)', f'- [Disclaimer]({SITE}disclaimer.html)', '']
open('llms.txt', 'w', encoding='utf-8').write('\n'.join(L))

print(f'seo: {len(resultaten)} pagina\'s, sitemap {len(resultaten)} url\'s, llms.txt {len(L)} regels')
