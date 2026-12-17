#!/usr/bin/env python3
"""FINrecht.nl – Kifid-uitspraken voor de hypotheekadviseur.

Bouwt uit kifid/uitspraken.json:
  - kifid-uitspraken.html          (uitspraken per thema, met duiding en lessen voor de adviseur)
  - kifid-items in assets/zoekindex.js (zoekbalk)

Per uitspraak: nummer, datum, instantie, thema, partij, uitkomst, titel, feiten, oordeel,
lessen (wat leert de adviseur ervan), normen en de link naar kifid.nl.
Samenvattingen in eigen woorden; partijen niet herleidbaar.

Gebruik:  python3 tools/kifid.py
"""
import datetime as dt
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
FN = 'kifid-uitspraken.html'
MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus',
           'september', 'oktober', 'november', 'december']
THEMA_VOLGORDE = ['Zorgplicht en advies', 'Aflossingsvrij en renteaanpassing', 'Oversluiten en vergoeding',
                  'Verzekeringen bij hypotheek', 'Inkomen, pensioen en scheiding', 'Kosten en beloning',
                  'Aanvraag, acceptatie en NHG', 'Verjaring en termijnen', 'Bouwdepot en duurzaamheid']
UITKOMST = {'toegewezen': ('ok', 'Klacht toegewezen'), 'gedeeltelijk toegewezen': ('vs', 'Deels toegewezen'),
            'afgewezen': ('nb', 'Klacht afgewezen')}


def esc(s):
    return html.escape(str(s), quote=True).replace('€ ', '€\u00a0')


def datum_nl(d):
    d = dt.date.fromisoformat(d)
    return f'{d.day} {MAANDEN[d.month - 1]} {d.year}'


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)
FOOT = rest[rest.index('\n<section class="band">'):]

D = json.load(open('kifid/uitspraken.json', encoding='utf-8'))
U = sorted(D['uitspraken'], key=lambda u: u['datum'], reverse=True)
TITEL = 'Kifid-uitspraken voor de hypotheekadviseur'
OMS = ('Selectie van Kifid-uitspraken over hypotheekadvies, met duiding: wat speelde er, wat besliste Kifid '
       'en wat kan de Hypothecair Planner of hypotheekadviseur ervan leren.')

themas = [t for t in THEMA_VOLGORDE if any(u['thema'] == t for u in U)] + \
         sorted({u['thema'] for u in U} - set(THEMA_VOLGORDE))

ICO_K = ('<span class="ico" aria-hidden="true"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M5 7h14"/><path d="M5 7l-3 7a3 3 0 006 0z"/>'
         '<path d="M19 7l-3 7a3 3 0 006 0z"/><path d="M8 21h8"/></svg></span>')

b = [f'<h1>{TITEL}</h1>',
     '<div class="intro-box"><p class="kicker">Kifid-uitspraken</p>'
     '<p>Het Klachteninstituut Financiële Dienstverlening (Kifid) beslist over klachten van consumenten over financiële '
     'dienstverleners. Deze selectie bevat uitspraken die ertoe doen voor de hypotheekpraktijk, met per uitspraak de feiten, '
     'het oordeel en de vraag: <strong>wat kan de Hypothecair Planner of hypotheekadviseur hiervan leren?</strong></p>'
     f'<p class="meta">Stand: {datum_nl(D["peildatum"])} · {len(U)} uitspraken</p></div>',
     '<div class="status-bar" role="note"><p><strong>Let op: duiding, geen advies.</strong> Een Kifid-uitspraak gaat over één '
     'concrete zaak; de uitkomst hangt af van de feiten en het dossier. De samenvattingen zijn in eigen woorden en vervangen de '
     'uitspraak niet. Lees altijd de volledige uitspraak op kifid.nl voordat je er in een advies of klachtbehandeling op leunt.</p></div>']

chips = ''.join(f'<button type="button" class="kf-chip" data-thema="{esc(t)}" aria-pressed="false">{esc(t)} '
                f'<span>({sum(u["thema"] == t for u in U)})</span></button>' for t in themas)
b.append('<div class="kf-tools"><div class="kf-chips" role="group" aria-label="Filter op thema">'
         '<button type="button" class="kf-chip" data-thema="" aria-pressed="true">Alle thema\'s</button>' + chips + '</div>'
         '<div class="kf-zoek"><label class="sr" for="kf-filter">Zoek in uitspraken</label>'
         '<input id="kf-filter" type="search" placeholder="Zoek, bijv. renteaanpassing of 2025-0" autocomplete="off">'
         '<label class="sr" for="kf-uitk">Uitkomst</label><select id="kf-uitk"><option value="">Alle uitkomsten</option>'
         + ''.join(f'<option value="{esc(k)}">{esc(v[1])}</option>' for k, v in UITKOMST.items()) +
         '</select></div><p class="kf-teller" id="kf-teller" aria-live="polite"></p></div>')

idx_items = []
for t in themas:
    kaarten = []
    for u in [u for u in U if u['thema'] == t]:
        uid = ('cvb-' if u['instantie'].startswith('Commissie van Beroep') else 'gc-') + slug(u['nummer'])
        cls, lbl = UITKOMST.get(u['uitkomst'], ('nb', u['uitkomst']))
        lessen = ''.join(f'<li>{esc(l)}</li>' for l in u.get('lessen', []))
        normen = ''.join(f'<span class="kf-norm">{esc(n)}</span>' for n in u.get('normen', []))
        kaarten.append(
            f'<article class="kf-u" id="{uid}" data-thema="{esc(t)}" data-uitk="{esc(u["uitkomst"])}">'
            f'<p class="kf-meta"><span class="tag {cls}">{lbl}</span> Uitspraak {esc(u["nummer"])} · {datum_nl(u["datum"])} · '
            f'{esc(u["instantie"])} · {esc(u["partij"])}</p>'
            f'<h3 class="kf-t">{esc(u["titel"])}</h3>'
            f'<p><strong>Wat speelde er?</strong> {esc(u["feiten"])}</p>'
            f'<p><strong>Oordeel Kifid:</strong> {esc(u["oordeel"])}</p>'
            + (f'<p class="kf-beroep" role="note"><strong>Hoger beroep:</strong> {esc(u["beroep"])}</p>' if u.get('beroep') else '') +
            f'<div class="kf-les"><p class="kf-les-t">Wat leert de hypotheekadviseur hiervan?</p><ul>{lessen}</ul></div>'
            + (f'<p class="kf-normen">{normen}</p>' if normen else '') +
            f'<a class="bd-link" href="{esc(u["url"])}" target="_blank" rel="noopener">Lees uitspraak {esc(u["nummer"])} op kifid.nl</a>'
            '</article>')
        idx_items.append({'t': f'Kifid {u["nummer"]}: {u["titel"]}',
                          'd': ' '.join([u['feiten'], ' '.join(u.get('lessen', [])), ' '.join(u.get('normen', []))]),
                          'u': f'{FN}#{uid}', 'c': f'Kifid-uitspraken › {t}', 'p': 'kifid'})
    b.append(f'<section class="card kf" id="{slug(t)}" data-thema="{esc(t)}"><div class="card-kop">{ICO_K}'
             f'<h2 class="card-t">{esc(t)}</h2></div>' + ''.join(kaarten) + '</section>')

b.append('<p class="note">Bron: <a href="https://www.kifid.nl/kifid-kennis-en-uitspraken/uitspraken/" target="_blank" rel="noopener">'
         'Kifid – uitspraken</a>. Zie ook het <a href="nvhp-nieuws.html">NVHP Nieuws</a> en het <a href="normen-2027.html">Normen-overzicht 2027</a>. '
         'Mis je een uitspraak? Mail naar <a href="mailto:info@hypothecairplanner.nl">info@hypothecairplanner.nl</a>.</p>')

JS = r'''<script>
(function(){
var thema='',f=document.getElementById('kf-filter'),s=document.getElementById('kf-uitk'),tel=document.getElementById('kf-teller');
var chips=document.querySelectorAll('.kf-chip');
function pas(){var q=f.value.toLowerCase().trim(),uk=s.value,n=0;
document.querySelectorAll('section.card.kf').forEach(function(sec){var m=0;
sec.querySelectorAll('.kf-u').forEach(function(a){var ok=(!thema||a.dataset.thema===thema)&&(!uk||a.dataset.uitk===uk)&&(!q||a.textContent.toLowerCase().indexOf(q)>-1);a.hidden=!ok;if(ok)m++;});
sec.hidden=m===0;n+=m;});
tel.textContent=n+(n===1?' uitspraak':' uitspraken');}
chips.forEach(function(c){c.addEventListener('click',function(){thema=c.dataset.thema;chips.forEach(function(x){x.setAttribute('aria-pressed',x===c?'true':'false');});pas();});});
f.addEventListener('input',pas);s.addEventListener('change',pas);pas();
})();
</script>'''

h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITEL)} | FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(OMS)}">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace(f'<a href="{FN}">', f'<a href="{FN}" class="active" aria-current="page">')
p = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(b) + '\n</div></section>' + FOOT
p = p.replace('</body>', JS + '\n</body>', 1)
open(FN, 'w', encoding='utf-8').write(p)

zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if r.get('p') != 'kifid']
idx.append({'t': 'Kifid-uitspraken voor de hypotheekadviseur', 'd': OMS, 'u': FN, 'c': 'Kifid-uitspraken', 'p': 'kifid'})
idx += idx_items
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'kifid: {len(U)} uitspraken in {len(themas)} thema\'s')
