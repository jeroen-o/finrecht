#!/usr/bin/env python3
"""FINrecht.nl – Belastingplan 2026: belangrijkste wijzigingen belastingen 2026.

Volledige inhoud van de publicatie 'Belangrijkste wijzigingen belastingen 2026' van het
Ministerie van Financiën (16 december 2025, versie 1.1) als webpagina, in plaats van een
verwijzing naar de PDF. De inhoud staat in belastingplan2026/inhoud.html (omgezet met
tools/bp2026_omzetten.py en daarna gecontroleerd).

Bouwt belastingplan-2026.html en zet per paragraaf een item in assets/zoekindex.js.
Gebruik:  python3 tools/belastingplan2026.py
"""
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
FN = 'belastingplan-2026.html'
BRON_PDF = 'https://open.overheid.nl/documenten/c3d48c04-1009-4ffe-a54b-cebf13427ab5/file'
TITEL = 'Belastingplan 2026: belangrijkste wijzigingen'
OMS = ('Alle belangrijke belastingwijzigingen per 2026 op één pagina: box 1, Wet Hillen, box 3, arbeidskorting, '
       'schenk- en erfbelasting, overdrachtsbelasting en alle fiscale parameters 2025-2026.')


def esc(s):
    return html.escape(str(s), quote=True)


def kaal(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)
FOOT = rest[rest.index('\n<section class="band">'):]

inhoud = open('belastingplan2026/inhoud.html', encoding='utf-8').read()
inhoud = re.sub(r'<div class="bp26-tab-wrap" role="region" aria-label="(Tabel|Figuur) (\d+)', lambda m: f'<div class="bp26-tab-wrap" id="{m.group(1).lower()}-{m.group(2)}" role="region" aria-label="{m.group(1)} {m.group(2)}', inhoud)

# inhoudsopgave (hoofdstukken + paragrafen)
toc, open_h2 = [], False
for tag, id_, t in re.findall(r'<(h[23]) id="([^"]+)">(.*?)</h[23]>', inhoud):
    if tag == 'h2':
        if open_h2:
            toc.append('</ul></li>')
        toc.append(f'<li><a href="#{id_}">{t}</a><ul>')
        open_h2 = True
    else:
        toc.append(f'<li><a href="#{id_}">{t}</a></li>')
if open_h2:
    toc.append('</ul></li>')
TOC = '<nav class="bp26-toc" aria-labelledby="bp26-toc-t"><h2 id="bp26-toc-t" class="bp26-toc-t">Inhoud</h2><ol>' + ''.join(toc) + '</ol></nav>'
TOC = TOC.replace('<ul></ul>', '')

INLEIDING = '''<section class="bp26-inl" aria-labelledby="inleiding"><h2 id="inleiding">Inleiding</h2>
<p>Op 16 december 2025 heeft de Eerste Kamer ingestemd met de wetsvoorstellen in het pakket Belastingplan 2026. De wet treedt pas in werking als de Koning deze heeft goedgekeurd en de wet ook is gepubliceerd. Vooruitlopend op de goedkeuring door de Koning en publicatie in het Staatsblad, geeft het ministerie van Financiën in dit bericht een overzicht van de belangrijkste wijzigingen in de belastingen per 2026. Dit overzicht omvat ook veranderingen per 2026 uit eerder gepubliceerde wetten.</p>
<h3 id="inflatiecorrectie">Inflatiecorrectie</h3>
<p>Jaarlijks worden veel bedragen in belastingwetten bijgesteld met een inflatiecorrectie. Voor 2026 bedraagt deze inflatiecorrectie 2,9%, wat inhoudt dat een aantal relevante bedragen met 2,9% worden verhoogd. Wijzigingen die enkel veroorzaakt zijn door inflatiecorrectie worden alleen weergegeven in de bijlage Fiscale parameters.</p>
<h3 id="caribisch-nederland">Caribisch Nederland</h3>
<p>Sinds 10 oktober 2010 zijn Bonaire, Sint Eustatius en Saba (Caribisch Nederland) openbare lichamen van Nederland. Per 1 januari 2011 kent Caribisch Nederland een nieuw fiscaal stelsel. De Belastingdienst is in Caribisch Nederland verantwoordelijk voor de heffing en inning van inkomstenbelasting, loonheffingen, opbrengstbelasting, algemene bestedingsbelasting, vastgoedbelasting, overdrachtsbelasting, kansspelbelasting en accijnzen. De openbare lichamen heffen daarnaast afzonderlijk een aantal lokale belastingen die per eiland kunnen verschillen.</p>
<p>Wijzigingen in belastingen op Caribisch Nederland per 2026 zijn niet meegenomen in deze publicatie. Meer informatie over de voorwaarden en uitvoering van belastingregels in Caribisch Nederland vindt u op <a href="https://www.belastingdienst-cn.nl" target="_blank" rel="noopener">www.belastingdienst-cn.nl</a>.</p>
<h3 id="aanvullende-informatie">Aanvullende informatie</h3>
<p>Dit document geeft een overzicht van de belangrijkste wijzigingen in de belastingen. Aan dit document kunnen geen rechten worden ontleend. Meer informatie over de voorwaarden en uitvoering van belastingregels vindt u op <a href="https://www.belastingdienst.nl" target="_blank" rel="noopener">www.belastingdienst.nl</a>. Meer informatie over de achtergrond van de belastingwijzigingen vindt u op <a href="https://www.rijksoverheid.nl/belastingplan" target="_blank" rel="noopener">www.rijksoverheid.nl/belastingplan</a>.</p>
<p>De tool op <a href="https://www.wijzeringeldzaken.nl/wbdvm" target="_blank" rel="noopener">www.wijzeringeldzaken.nl/wbdvm</a> geeft burgers een overzicht van belangrijke veranderingen per 2026 op basis van de persoonlijke situatie.</p>
</section>'''

HYP = '''<div class="card bp26-hyp"><h2 class="card-t" id="voor-de-adviseur">Snel naar wat de hypotheekadviseur raakt</h2><ul>
<li><a href="#par-1-2-1">Tarieven box 1 en maximaal aftrektarief hypotheekrente (37,56%)</a></li>
<li><a href="#par-1-2-4">Wet Hillen: aftrek geen of geringe eigenwoningschuld naar 71,87%</a></li>
<li><a href="#par-1-3">Box 3: leegwaarderatio bij verhuur aan gelieerde partij</a></li>
<li><a href="#par-4">Schenk- en erfbelasting</a> en <a href="#par-5-3">overdrachtsbelasting woning als belegging</a></li>
<li>Bijlage: <a href="#bijlage-1">fiscale parameters</a>, waaronder wonen (tabel 14), box 3 (tabel 11), schenk- en erfbelasting (tabel 25) en lijfrente (tabel 38)</li>
</ul><p class="card-sub">Zie ook het <a href="belastingplan-2027.html">Belastingplan 2027</a> en het <a href="normen-2027.html">normen-overzicht 2027</a>.</p></div>'''

b = [f'<h1>{TITEL}</h1>',
     '<div class="intro-box"><p class="kicker">Belastingplan 2026</p>'
     '<p>De volledige inhoud van de publicatie <em>Belangrijkste wijzigingen belastingen 2026</em> van het Ministerie van Financiën, '
     'met alle hoofdstukken en de fiscale parameters 2025-2026, doorzoekbaar en per paragraaf te openen.</p>'
     '<p class="meta">Bron: Ministerie van Financiën, 16 december 2025, versie 1.1</p></div>',
     '<div class="status-bar" role="note"><p><strong>Let op:</strong> dit is de stand van 16 december 2025. Aan dit overzicht kunnen '
     'geen rechten worden ontleend; voor de voorwaarden en uitvoering geldt de informatie van de Belastingdienst. Wijzigingen per 2027 '
     'staan op de pagina <a href="belastingplan-2027.html">Belastingplan 2027</a>.</p></div>',
     HYP, TOC,
     '<article class="card prose bp26">' + INLEIDING + inhoud +
     '<p class="bp26-colofon">Deze brochure is een uitgave van het Ministerie van Financiën, Postbus 20201, 2500 EE Den Haag, december 2025. '
     f'Overgenomen van <a href="https://www.rijksoverheid.nl/belastingplan" target="_blank" rel="noopener">rijksoverheid.nl/belastingplan</a>.</p></article>']

h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITEL)} | FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(OMS)}">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace(f'<a href="{FN}">', f'<a href="{FN}" class="active" aria-current="page">')
p = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(b) + '\n</div></section>' + FOOT
open(FN, 'w', encoding='utf-8').write(p)

# zoekindex: één item per paragraaf, met de tekst van die paragraaf als zoektekst
zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if r.get('p') != 'bp2026']
idx.append({'t': 'Belastingplan 2026: belangrijkste wijzigingen', 'd': OMS, 'u': FN, 'c': 'Belastingplan 2026', 'p': 'bp2026'})
delen = re.split(r'(<h[234] id="[^"]+">.*?</h[234]>)', inhoud)
for i in range(1, len(delen), 2):
    m = re.match(r'<h[234] id="([^"]+)">(.*?)</h[234]>', delen[i])
    tekst = kaal(delen[i + 1] if i + 1 < len(delen) else '')
    idx.append({'t': 'Belastingplan 2026 – ' + html.unescape(m.group(2)), 'd': tekst[:400], 'u': f'{FN}#{m.group(1)}',
                'c': 'Belastingplan 2026', 'p': 'bp2026'})
for tid, cap, wrap in re.findall(r'id="((?:tabel|figuur)-\d+)".*?<caption>(.*?)</caption>(.*?)</table>', inhoud, re.S):
    idx.append({'t': 'Belastingplan 2026 – ' + html.unescape(cap), 'd': kaal(wrap)[:400], 'u': f'{FN}#{tid}',
                'c': 'Belastingplan 2026 › tabellen', 'p': 'bp2026'})
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'belastingplan 2026: {inhoud.count("<table")} tabellen, {len(re.findall(r"<h[234] ", inhoud))} koppen')
