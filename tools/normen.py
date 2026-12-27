#!/usr/bin/env python3
"""FINrecht.nl – Normen-overzicht 2027.

Bouwt uit normen/data.json:
  - normen-2027.html               (normen en bedragen 2026 en 2027, per thema, met status en bron)
  - normen-items in assets/zoekindex.js (zoekbalk)

Elke waarde moet een bron hebben. Status geldt voor de 2027-waarde:
  definitief  – vastgesteld (wet, regeling of publicatie van de uitvoerder)
  voorstel    – nog niet definitief (bijv. Belastingplan 2027 vóór stemming Eerste Kamer)
  onbekend    – nog niet gepubliceerd

Header, menu en footer komen uit disclaimer.html (zelfde opmaak als de rest van de site).
Gebruik:  python3 tools/normen.py
"""
import datetime as dt
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
FN = 'normen-2027.html'
SITE = 'https://finrecht.nl/'
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']


def esc(s):
    return html.escape(str(s), quote=True)


def datum_nl(d):
    d = dt.date.fromisoformat(d)
    return f'{d.day} {MAANDEN[d.month - 1]} {d.year}'


T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)
FOOT = rest[rest.index('\n<section class="band">'):]
CRUMBS = re.search(r'<nav class="crumbs".*?</nav>', HEAD, re.S)

D = json.load(open('normen/data.json', encoding='utf-8'))
TITEL = 'Normen-overzicht 2027'
OMS = ('Normen en bedragen 2026 en 2027 voor de hypothecair planner: leennormen, NHG, eigen woning, '
       'box 1, box 3, schenken en erven, AOW en pensioen. Met status en bron per regel.')

STATUS = {'definitief': ('ok', 'Vastgesteld'), 'voorstel': ('vs', 'Voorstel'), 'onbekend': ('nb', 'Nog niet bekend')}
ICO = {
    'hypotheek': '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
    'nhg': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    'eigenwoning': '<path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/>',
    'box1': '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5a4 4 0 100 7M7.5 11h6M7.5 13.5h6"/>',
    'box3': '<path d="M3 17l6-6 4 4 8-8"/><path d="M14 7h7v7"/>',
    'schenkenerven': '<path d="M20 12v9H4v-9"/><path d="M2 7h20v5H2z"/><path d="M12 21V7"/><path d="M12 7H7.5a2.5 2.5 0 110-5C11 2 12 7 12 7zM12 7h4.5a2.5 2.5 0 100-5C13 2 12 7 12 7z"/>',
    'pensioen': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}


def ico(gid):
    return ('<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            + ICO.get(gid, ICO['box1']) + '</svg></span>')


def bronlinks(r):
    return ''.join(f'<a class="bd-link" href="{esc(u)}" target="_blank" rel="noopener">{esc(l)}</a>'
                   for l, u in r.get('bronnen', []))


peil = datum_nl(D['peildatum'])
b = []
b.append(f'<h1>{TITEL}</h1>')
b.append('<div class="intro-box"><p class="kicker">Normen 2026 en 2027</p>'
         '<p>De belangrijkste normen en bedragen voor hypotheek- en financieel advies op één pagina: leennormen, NHG, '
         'eigen woning, inkomstenbelasting, box 3, schenken en erven, AOW en pensioen. Per regel de waarde voor 2026 en 2027, '
         'de status en de bron.</p>'
         f'<p class="meta">Stand: {peil}</p></div>')
b.append('<div class="status-bar" role="note"><p><strong>Let op: geen advies en niet in alle gevallen definitief.</strong> '
         'Waarden met de status <em>Voorstel</em> volgen uit wetsvoorstellen of aangekondigde regelingen en kunnen nog wijzigen, '
         'bijvoorbeeld de forfaitaire rendementen voor banktegoeden en schulden, die pas na afloop van het jaar definitief worden. Het Belastingplan 2027 staat in het Staatsblad (Stb. 2026, 484) en de Bijstellingsregeling 2027 in de Staatscourant (Stcrt. 2026, 43889). Controleer vóór gebruik in een advies altijd '
         'de actuele bron. Bedragen gelden onder de genoemde voorwaarden; uitzonderingen staan in de bron.</p></div>')
b.append('<div class="legend"><span class="tag ok">Vastgesteld</span><span class="tag vs">Voorstel</span>'
         '<span class="tag nb">Nog niet bekend</span></div>')

# inhoudsopgave + filter + print
toc = ''.join(f'<a href="#{esc(g["id"])}">{esc(g["titel"])}</a>' for g in D['groepen'])
b.append('<div class="nm-tools"><nav class="nm-toc" aria-label="Thema\'s">' + toc + '</nav>'
         '<div class="nm-acties"><label class="sr" for="nm-filter">Filter normen</label>'
         '<input id="nm-filter" type="search" placeholder="Filter, bijv. NHG of schenk" autocomplete="off">'
         '<button type="button" class="btn-n nm-print" id="nm-print">Afdrukken / PDF</button></div></div>')

idx_items = []
for g in D['groepen']:
    rijen = []
    for r in g['rijen']:
        cls, lbl = STATUS.get(r.get('status', 'onbekend'), STATUS['onbekend'])
        noot = f'<br><span class="bp-note">{esc(r["toelichting"])}</span>' if r.get('toelichting') else ''
        sec = ' <span class="nm-sec">(secundaire bron)</span>' if r.get('secundair') else ''
        rijen.append(f'<tr><td>{esc(r["norm"])}{noot}{bronlinks(r)}{sec}</td>'
                     f'<td data-l="2026">{esc(r.get("w2026", "–"))}</td>'
                     f'<td data-l="2027">{esc(r.get("w2027", "–"))}</td>'
                     f'<td><span class="tag {cls}">{lbl}</span></td></tr>')
        idx_items.append({'t': r['norm'], 'd': f'2026: {r.get("w2026", "–")} · 2027: {r.get("w2027", "–")} ({lbl.lower()})',
                          'u': f'{FN}#{g["id"]}', 'c': f'Normen 2027 › {g["titel"]}', 'p': 'normen'})
    b.append(f'<div class="card bp nm" id="{esc(g["id"])}">{ico(g["id"])}<h2 class="card-t">{esc(g["titel"])}</h2>'
             + (f'<p class="card-sub">{esc(g["intro"])}</p>' if g.get('intro') else '')
             + '<table class="bp-tab nm-tab"><thead><tr><th>Norm</th><th>2026</th><th>2027</th><th>Status</th></tr></thead><tbody>'
             + ''.join(rijen) + '</tbody></table></div>')

b.append('<p class="note">Mis je een norm of zie je een fout? Mail naar '
         '<a href="mailto:info@hypothecairplanner.nl">info@hypothecairplanner.nl</a>. '
         'Zie ook het <a href="belastingplan-2027.html">Belastingplan 2027</a>.</p>')

JS = r'''<script>
(function(){
var f=document.getElementById('nm-filter');
f.addEventListener('input',function(){var q=f.value.toLowerCase().trim();
document.querySelectorAll('.card.nm').forEach(function(c){var n=0;
c.querySelectorAll('tbody tr').forEach(function(tr){var t=tr.textContent.toLowerCase();var ok=!q||t.indexOf(q)>-1||c.querySelector('.card-t').textContent.toLowerCase().indexOf(q)>-1;tr.hidden=!ok;if(ok)n++;});
c.hidden=n===0;});});
document.getElementById('nm-print').addEventListener('click',function(){
var css=Array.prototype.map.call(document.querySelectorAll('link[rel=stylesheet]'),function(l){return '<link rel="stylesheet" href="'+l.href+'">';}).join('');
var inh=Array.prototype.map.call(document.querySelectorAll('main h1,.intro-box,.status-bar,.card.nm'),function(e){return e.outerHTML;}).join('');
var w=window.open('','_blank');if(!w){window.print();return;}
w.document.write('<!DOCTYPE html><html lang="nl"><head><meta charset="utf-8"><title>Normen-overzicht 2027 – FINrecht.nl</title>'+css+'<style>body{background:#fff;padding:24px}.card{break-inside:avoid;box-shadow:none;border:1px solid #ddd}a.bd-link{display:none}</style></head><body><div class="wrap">'+inh+'<p style="font-size:12px">Bron: finrecht.nl/normen-2027.html</p></div></body></html>');
w.document.close();w.onload=function(){w.focus();w.print();};setTimeout(function(){try{w.focus();w.print();}catch(e){}},800);
});
})();
</script>'''

h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITEL)} | FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(OMS)}">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace(f'<a href="{FN}">', f'<a href="{FN}" class="active" aria-current="page">')
h = re.sub(r'(<nav class="crumbs"[^>]*>.*?<li[^>]*aria-current="page"[^>]*>)(.*?)(</li>)',
           lambda m: m.group(1) + TITEL + m.group(3), h, flags=re.S)
p = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(b) + '\n</div></section>' + FOOT
p = p.replace('</body>', JS + '\n</body>', 1)
p = re.sub(r'(<span class="ico"[^>]*>(?:(?!</span>).)*</span>)\s*(<h2 class="card-t">.*?</h2>)', r'<div class="card-kop">\1\2</div>', p, flags=re.S)
open(FN, 'w', encoding='utf-8').write(p)

zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if r.get('p') != 'normen']
idx.append({'t': TITEL, 'd': OMS, 'u': FN, 'c': 'Normen 2027', 'p': 'normen'})
idx += idx_items
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'normen: {sum(len(g["rijen"]) for g in D["groepen"])} regels in {len(D["groepen"])} groepen')
