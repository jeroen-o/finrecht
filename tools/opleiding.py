#!/usr/bin/env python3
"""FINrecht.nl – Opleiding hypotheekadviseur / Erkend Hypothecair Planner.

Bouwt opleiding-hypothecair-planner.html: de route van Wft-hypotheekadviseur naar Erkend
Hypothecair Planner (Leergang Hypothecair Planner, examen LHP, register NVHP), met de drie
opleidingsinstituten, kosten, examen en veelgestelde vragen. Schrijft ook opleiding/ld.json
(Course- en FAQPage-gegevens, gebruikt door tools/seo.py) en zoekindex-items (p 'opleiding').

Feiten komen uit de bronnen in BRONNEN (stand: PEIL). Onbekende prijzen: 'op aanvraag'.
Gebruik:  python3 tools/opleiding.py
"""
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
FN = 'opleiding-hypothecair-planner.html'
SITE = 'https://finrecht.nl/'
PEIL = '2026-12-06'
TITEL = 'Opleiding hypotheekadviseur: word Erkend Hypothecair Planner'
OMS = ('Opleiding hypotheekadviseur op hbo-niveau: van Wft Hypothecair Krediet naar Erkend Hypothecair Planner. '
       'Leergang (10 lesdagen), examen, kosten, startdata en de drie opleidingsinstituten op een rij.')

NVHP = 'https://www.hypothecairplanner.nl'
B = {
    'leergang': NVHP + '/adviseur/kenniscentrum/leergang-hypothecair-planner',
    'theorie': NVHP + '/examen-lhp/theorie-examen-leergang-hypothecair-planner',
    'praktijk': NVHP + '/examen-lhp/praktijk-examen-leergang-hypothecair-planner',
    'lid': NVHP + '/adviseur/lidmaatschap/lid-worden',
    'home': NVHP,
    'dfo': 'https://www.dfo-opleidingen.nl/cursus/leergang-hypothecair-planner',
    'impact': 'https://www.impact.nu/opleiding/leergang-hypothecair-planner',
    'lindenhaeghe': 'https://lindenhaeghe.nl/hypotheken/leergang-hypothecair-planner',
    'cdfd': 'https://www.cdfd.nl',
}


def esc(s):
    return html.escape(str(s), quote=True)


def a(key, tekst):
    return f'<a href="{B[key]}" target="_blank" rel="noopener">{tekst}</a>'


def kaal(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)
FOOT = rest[rest.index('\n<section class="band">'):]

AANBIEDERS = [
    {'naam': 'DFO Opleidingen', 'key': 'dfo', 'prijs': '€ 240 per lesdag (10 lesdagen), vrij van btw',
     'prijs_num': 2400, 'prijs_toel': '10 lesdagen à € 240, vrij van btw, inclusief lesmateriaal en catering',
     'opzet': '10 lesdagen; de 10e lesdag is assessmenttraining. Maximaal 15 deelnemers per leergang.',
     'extra': 'Vierdelige syllabus, wettenbundel, aspirant-lidmaatschap NVHP, examen- en assessmenttraining, vrijstelling SEH-PE voor 1 jaar.',
     'start': 'Hoevelaken: start woensdag 13 januari 2027 · Heerenveen: start dinsdag 20 april 2027',
     'inst': [('2027-01-13', '2027-06-30', 'Hoevelaken'), ('2027-04-20', '2027-11-30', 'Heerenveen')]},
    {'naam': 'Lindenhaeghe', 'key': 'lindenhaeghe', 'prijs': '€ 3.150 all-in, vrij van btw',
     'prijs_num': 3150, 'prijs_toel': 'all-in tarief, vrij van btw, exclusief het Examen LHP',
     'opzet': '10 klassikale opleidingsdagen van 9.30 tot 16.30 uur, plus 15 tot 20 uur zelfstudie per week.',
     'extra': 'Studieboeken NVHP, digitale syllabi, wetteksten, fiscaal memo, De Kleine Gids, casuïstiek, rekenmachine, vrijstelling SEH-PE in het opleidingsjaar.',
     'start': 'Data en locaties: zie de website van Lindenhaeghe', 'inst': []},
    {'naam': 'Impact Opleidingen', 'key': 'impact', 'prijs': 'Op aanvraag',
     'prijs_num': None, 'prijs_toel': 'op aanvraag',
     'opzet': '10 klassikale opleidingsdagen (samen met DFO vermeld door de NVHP), maximaal 15 deelnemers per leergang.',
     'extra': 'Op aanvraag.', 'start': 'Op aanvraag', 'inst': []},
]

FAQ = [
    ('Welke opleiding heb je nodig om hypotheekadviseur te worden?',
     'Om consumenten over een hypotheek te adviseren heb je de Wft-diploma\'s Basis en Hypothecair Krediet nodig. Die examens neemt het CDFD af. '
     'Daarna kun je je met de Leergang Hypothecair Planner, een opleiding op hbo-niveau, verder specialiseren tot Erkend Hypothecair Planner.'),
    ('Wat is een Erkend Hypothecair Planner?',
     'Een Erkend Hypothecair Planner (EHP) is een hypotheekadviseur die de Leergang Hypothecair Planner met het examen heeft afgerond en is ingeschreven in het register van de '
     'Nederlandse Vereniging van Hypothecair Planners (NVHP). De titel is beschermd. Volgens de NVHP voeren ongeveer 1.200 van de ruim 20.000 hypotheekadviseurs in Nederland deze titel.'),
    ('Wat is het verschil tussen een Wft-hypotheekadviseur en een Erkend Hypothecair Planner?',
     'Het Wft-diploma Hypothecair Krediet is het wettelijke minimum om te mogen adviseren. De Hypothecair Planner gaat verder: hij of zij maakt een hypothecair plan op basis van het '
     'besteedbaar inkomen en neemt life events (arbeidsongeschiktheid, overlijden, scheiden, pensioen), vermogen, schenken en erven en het ondernemerschap van de klant mee in het advies.'),
    ('Hoe lang duurt de opleiding tot Hypothecair Planner?',
     'De Leergang Hypothecair Planner bestaat uit 10 lesdagen, verspreid over ongeveer een half jaar. Lindenhaeghe adviseert daarnaast 15 tot 20 uur zelfstudie per week. '
     'Daarna volgen het theorie-examen en het praktijkexamen (assessment).'),
    ('Wat kost de opleiding tot Hypothecair Planner?',
     'Bij DFO Opleidingen kost de leergang € 240 per lesdag (10 lesdagen), bij Lindenhaeghe € 3.150 all-in, beide vrij van btw. De prijs bij Impact Opleidingen is op aanvraag. '
     'Het examen is apart: het assessment kostte in 2025 € 325,50; de prijs van het theorie-examen is op aanvraag bij examenbureau Eureka.'),
    ('Welke vooropleiding heb ik nodig?',
     'Je moet het Wft-diploma Hypothecair Krediet hebben voordat je aan het theorie-examen van de leergang mag deelnemen (vanaf 1 april 2025, volgens het examenreglement). '
     'Een mbo- of hbo-niveau en de diploma\'s Wft Basis en Wft Vermogen worden aanbevolen.'),
    ('Hoe ziet het examen eruit?',
     'Het theorie-examen bestaat uit 50 gesloten vragen in 180 minuten; met 33 punten of meer ben je geslaagd. Vanaf januari 2026 neemt examenbureau Eureka het theorie-examen online af '
     'op ongeveer veertien locaties. Bij het praktijkexamen (assessment) schrijf je een adviesrapport over een casus en presenteer je je advies aan de "klant".'),
    ('Wanneer mag ik de titel Erkend Hypothecair Planner voeren?',
     'Na het met goed gevolg afleggen van het volledige examen (theorie en praktijk) ontvang je het Diploma Leergang Hypothecair Planner. Met dat diploma schrijf je je in bij de NVHP; '
     'pas na inschrijving in het register voer je de beschermde titel.'),
    ('Kan ik de opleiding naast mijn werk volgen?',
     'Ja. De lesdagen zijn verspreid over enkele maanden, zodat je de leergang naast je werk als adviseur kunt volgen. Reken wel op een flinke studielast tussen de lesdagen door.'),
    ('Hoe houd ik mijn kennis als Hypothecair Planner actueel?',
     'Erkend Hypothecair Planners volgen jaarlijks verplicht opleidingen en trainingen. De NVHP organiseert daarvoor masterclasses over actuele thema\'s; die zijn ook open voor '
     'hypotheek- en financieel professionals die (nog) geen Hypothecair Planner zijn.'),
]

STAPPEN = [
    ('Haal je Wft-diploma\'s', 'Wft Basis en Wft Hypothecair Krediet zijn wettelijk verplicht om consumenten over een hypotheek te adviseren. '
     'De examens neemt het ' + a('cdfd', 'CDFD') + ' af. Het diploma Hypothecair Krediet is ook de toegangseis voor het examen van de leergang.'),
    ('Volg de Leergang Hypothecair Planner', '10 lesdagen op hbo-niveau bij ' + a('dfo', 'DFO Opleidingen') + ', ' + a('impact', 'Impact Opleidingen') +
     ' of ' + a('lindenhaeghe', 'Lindenhaeghe') + '. Je leert verder kijken dan de Wft-stof: fiscaliteit, huwelijksvermogensrecht, life events en financiële planning.'),
    ('Haal het examen LHP', 'Een theorie-examen (50 vragen, 180 minuten, via examenbureau Eureka) en een praktijkexamen: het assessment, waarin je een adviesrapport presenteert. '
     'Meer informatie: ' + a('theorie', 'theorie-examen') + ' en ' + a('praktijk', 'praktijkexamen') + '.'),
    ('Schrijf je in bij de NVHP', 'Met het Diploma Leergang Hypothecair Planner schrijf je je in in het register en voer je de beschermde titel Erkend Hypothecair Planner. '
     'Contributie 2026: € 352 per jaar. ' + a('lid', 'Lid worden van de NVHP') + '.'),
    ('Blijf bij', 'Als Erkend Hypothecair Planner volg je jaarlijks verplicht opleidingen en trainingen, bijvoorbeeld de <a href="masterclasses.html">NVHP Masterclasses</a>. '
     '<strong>Geen Hypothecair Planner of geen NVHP-lid? Ook dan ben je welkom:</strong> iedere hypotheek- of financieel professional kan zich inschrijven.'),
]

ONDERWERPEN = [
    'Recht en financiële rekenkunde', 'Fiscaliteit en netto besteedbaar inkomen', 'Fiscaliteit van de eigen woning',
    'Toekomstvoorzieningen: arbeidsongeschiktheid, werkloosheid en pensioen', 'Scheiden en de financiële gevolgen',
    'Estate planning: schenken en erven', 'Vermogen, beleggen en het depositogarantiestelsel', 'De IB-ondernemer en de dga',
    'Gezin en samenlevingsvormen', 'Examentraining: theorie-examen en assessment (adviesrapport en presentatie)',
]

b = [f'<h1>{TITEL}</h1>',
     '<div class="intro-box"><p class="kicker">Opleiding hypotheekadviseur</p>'
     '<p><strong>Kort antwoord:</strong> om hypotheekadviseur te worden haal je de Wft-diploma\'s Basis en Hypothecair Krediet. '
     'Wil je je onderscheiden, dan volg je daarna de <strong>Leergang Hypothecair Planner</strong>: een opleiding op hbo-niveau van 10 lesdagen, '
     'afgesloten met een theorie-examen en een assessment. Na inschrijving bij de NVHP voer je de beschermde titel <strong>Erkend Hypothecair Planner</strong>.</p>'
     '<p class="meta">Stand: 6 december 2026 · Bronnen: NVHP en de opleidingsinstituten</p></div>',
     '<div class="op-kern" role="list">'
     '<div role="listitem"><strong>10</strong><span>lesdagen, hbo-niveau</span></div>'
     '<div role="listitem"><strong>50</strong><span>vragen theorie-examen, 180 min</span></div>'
     '<div role="listitem"><strong>3</strong><span>opleidingsinstituten</span></div>'
     '<div role="listitem"><strong>± 1.200</strong><span>Erkend Hypothecair Planners (NVHP)</span></div></div>',
     '<nav class="nm-toc" aria-label="Op deze pagina"><a href="#route">Route in 5 stappen</a><a href="#verschil">Verschil met Wft</a>'
     '<a href="#aanbieders">Opleidingsinstituten en kosten</a><a href="#inhoud-leergang">Wat leer je?</a><a href="#examen">Examen</a>'
     '<a href="#waarom">Waarom?</a><a href="#faq">Veelgestelde vragen</a></nav>']

b.append('<section class="card" aria-labelledby="route"><h2 class="card-h" id="route">Van hypotheekadviseur naar Erkend Hypothecair Planner in 5 stappen</h2><ol class="op-stappen">'
         + ''.join(f'<li><h3>{esc(t)}</h3><p>{p}</p></li>' for t, p in STAPPEN) + '</ol></section>')

b.append('<section class="card" aria-labelledby="verschil"><h2 class="card-h" id="verschil">Wft-hypotheekadviseur of Erkend Hypothecair Planner?</h2>'
         '<div class="bp26-tab-wrap" role="region" aria-label="Vergelijking Wft-hypotheekadviseur en Erkend Hypothecair Planner" tabindex="0">'
         '<table class="bp26-tab op-tab"><caption>Vergelijking</caption><thead><tr><td></td><th scope="col">Wft-hypotheekadviseur</th><th scope="col">Erkend Hypothecair Planner</th></tr></thead><tbody>'
         '<tr><th scope="row">Opleiding</th><td>Wft Basis en Wft Hypothecair Krediet</td><td>Daarnaast de Leergang Hypothecair Planner (hbo-niveau, 10 lesdagen)</td></tr>'
         '<tr><th scope="row">Status</th><td>Wettelijk minimum om te adviseren</td><td>Beschermde titel, register NVHP</td></tr>'
         '<tr><th scope="row">Blik op de klant</th><td>Hypotheek passend bij de huidige situatie</td><td>Hypothecair plan op basis van besteedbaar inkomen, met life events, vermogen, schenken en erven en ondernemerschap</td></tr>'
         '<tr><th scope="row">Kennis bijhouden</th><td>Permanente educatie Wft</td><td>Daarnaast jaarlijks verplichte opleidingen en trainingen</td></tr>'
         '<tr><th scope="row">Aantal</th><td>Ruim 20.000 (opgave NVHP)</td><td>Ongeveer 1.200 (opgave NVHP)</td></tr>'
         '</tbody></table></div></section>')

rij = ''.join(f'<tr><th scope="row">{a(x["key"], esc(x["naam"]))}</th><td data-l="Prijs">{esc(x["prijs"])}</td><td data-l="Opzet">{esc(x["opzet"])}</td>'
              f'<td data-l="Inbegrepen">{esc(x["extra"])}</td><td data-l="Start">{esc(x["start"])}</td></tr>' for x in AANBIEDERS)
b.append('<section class="card" aria-labelledby="aanbieders"><h2 class="card-h" id="aanbieders">Opleidingsinstituten, kosten en startdata</h2>'
         '<p>De NVHP noemt drie instituten die de Leergang Hypothecair Planner aanbieden (in alfabetische volgorde bij de NVHP: DFO/Impact en Lindenhaeghe).</p>'
         '<div class="bp26-tab-wrap" role="region" aria-label="Opleidingsinstituten Leergang Hypothecair Planner" tabindex="0">'
         '<table class="bp26-tab op-tab op-inst"><caption>Leergang Hypothecair Planner per instituut</caption><thead><tr><th scope="col">Instituut</th><th scope="col">Prijs</th>'
         '<th scope="col">Opzet</th><th scope="col">Inbegrepen</th><th scope="col">Start</th></tr></thead><tbody>' + rij + '</tbody></table></div>'
         '<p class="card-sub">Het examen LHP is niet bij de leergangprijs inbegrepen. Assessment: € 325,50 (tarief 2025; voor 2026 is indexatie mogelijk). '
         'Theorie-examen: op aanvraag bij examenbureau Eureka. Prijzen en data volgens de websites van de instituten op 6 december 2026; controleer ze vóór inschrijving.</p></section>')

b.append('<section class="card" aria-labelledby="inhoud-leergang"><h2 class="card-h" id="inhoud-leergang">Wat leer je in de Leergang Hypothecair Planner?</h2>'
         '<ul class="op-lijst">' + ''.join(f'<li>{esc(o)}</li>' for o in ONDERWERPEN) + '</ul>'
         '<p>De lesstof staat in de vier NVHP-leerboeken: bekijk de <a href="syllabus.html">syllabus Leergang Hypothecaire Planning</a>. '
         'Tijdens het examen gebruik je onder meer wetteksten; zie de <a href="wettenbundel.html">NVHP Wettenbundel</a>.</p></section>')

b.append('<section class="card" aria-labelledby="examen"><h2 class="card-h" id="examen">Het examen Leergang Hypothecair Planner (LHP)</h2>'
         '<div class="op-twee"><div><h3 class="mini">Theorie-examen</h3><ul>'
         '<li>50 gesloten vragen, 180 minuten, online</li><li>Geslaagd vanaf 33 punten</li>'
         '<li>Vanaf januari 2026 afgenomen door examenbureau Eureka, op ongeveer veertien locaties</li>'
         '<li>Toegestaan: wetteksten, Fiscaal memo, Memo Financiële Planning, De Kleine Gids, financiële rekenmachine</li>'
         '<li>Oefenexamen: 30 vragen in 120 minuten</li></ul>'
         f'<p>{a("theorie", "Alles over het theorie-examen")}</p></div>'
         '<div><h3 class="mini">Praktijkexamen (assessment)</h3><ul>'
         '<li>Je schrijft vooraf een adviesrapport over een casus</li><li>Je presenteert je advies aan de "klant"; rapport, presentatie en gesprek worden beoordeeld</li>'
         '<li>Toegang vanaf 33 punten op het theorie-examen; met 29 tot 32 punten mag je ook deelnemen, met een extra mondelinge toets</li>'
         '<li>Assessmentmomenten 2027: januari, april, juni/juli en oktober</li></ul>'
         f'<p>{a("praktijk", "Alles over het assessment")}</p></div></div></section>')

b.append('<section class="card" aria-labelledby="waarom"><h2 class="card-h" id="waarom">Waarom de opleiding tot Hypothecair Planner?</h2><ul class="op-lijst">'
         '<li><strong>Onderscheidend:</strong> volgens de NVHP voeren ongeveer 1.200 van de ruim 20.000 hypotheekadviseurs de titel.</li>'
         '<li><strong>Breder advies:</strong> je adviseert op basis van het besteedbaar inkomen en neemt de hele levensloop van de klant mee.</li>'
         '<li><strong>Sterker dossier:</strong> een onderbouwd plan sluit aan bij de zorgplicht; zie de lessen uit de <a href="kifid-uitspraken.html">Kifid-uitspraken</a>.</li>'
         '<li><strong>Netwerk en kennis:</strong> als lid van de NVHP krijg je toegang tot de <a href="masterclasses.html">masterclasses</a> en het <a href="nvhp-nieuws.html">NVHP Nieuws</a>.</li>'
         '</ul></section>')

b.append('<section class="card op-faq" aria-labelledby="faq"><h2 class="card-h" id="faq">Veelgestelde vragen over de opleiding</h2>'
         + ''.join(f'<details><summary><h3>{esc(v)}</h3></summary><p>{esc(t)}</p></details>' for v, t in FAQ) + '</section>')

b.append('<div class="status-bar" role="note"><p><strong>Let op:</strong> FINrecht.nl is geen opleidingsinstituut. De gegevens komen van de NVHP en de '
         'opleidingsinstituten (stand 6 december 2026) en kunnen wijzigen. Voor inschrijving, prijzen en examenreglement gelden de websites van de instituten, de NVHP en Eureka. '
         'De Leergang Hypothecair Planner is geen Wft-diploma en vervangt de Wft-diploma\'s niet.</p></div>')

h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITEL)} | FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(OMS)}">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace(f'<a href="{FN}">', f'<a href="{FN}" class="active" aria-current="page">')
p = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(b) + '\n</div></section>' + FOOT
open(FN, 'w', encoding='utf-8').write(p)

# homepage: link 'Opleiding Hypothecair planner' naar deze pagina i.p.v. extern
ix = open('index.html', encoding='utf-8').read()
ix = ix.replace('<strong>Opleiding Hypothecair planner: </strong><a target="_blank" rel="noopener" href="https://www.hypothecairplanner.nl/adviseur/lidmaatschap/lid-worden">Lees meer&gt;&gt;</a>',
                '<strong>Opleiding hypotheekadviseur / Hypothecair Planner: </strong><a href="opleiding-hypothecair-planner.html">Stappen, kosten en examen&gt;&gt;</a>')
open('index.html', 'w', encoding='utf-8').write(ix)

# ---- gestructureerde gegevens voor tools/seo.py ----
URL = SITE + FN
cursussen = []
for x in AANBIEDERS:
    c = {'@type': 'Course', '@id': URL + '#cursus-' + x['key'], 'name': 'Leergang Hypothecair Planner – ' + x['naam'],
         'description': 'Opleiding op hbo-niveau voor hypotheekadviseurs tot Erkend Hypothecair Planner (NVHP): ' + x['opzet'],
         'url': B[x['key']], 'inLanguage': 'nl', 'educationalLevel': 'HBO',
         'coursePrerequisites': 'Wft-diploma Hypothecair Krediet',
         'educationalCredentialAwarded': 'Diploma Leergang Hypothecair Planner (na examen LHP); titel Erkend Hypothecair Planner na inschrijving NVHP',
         'provider': {'@type': 'EducationalOrganization', 'name': x['naam'], 'url': B[x['key']].split('/', 3)[0] + '//' + B[x['key']].split('/')[2]},
         'about': ['hypotheekadvies', 'hypothecaire planning', 'financiële planning']}
    if x['prijs_num']:
        c['offers'] = {'@type': 'Offer', 'category': 'Paid', 'price': x['prijs_num'], 'priceCurrency': 'EUR',
                       'description': x['prijs_toel'], 'url': B[x['key']]}
    if x['inst']:
        c['hasCourseInstance'] = [{'@type': 'CourseInstance', 'courseMode': 'onsite', 'startDate': s, 'endDate': e,
                                   'location': {'@type': 'Place', 'name': plaats, 'address': {'@type': 'PostalAddress', 'addressLocality': plaats, 'addressCountry': 'NL'}},
                                   'courseSchedule': {'@type': 'Schedule', 'repeatCount': 10, 'duration': 'P1D'}} for s, e, plaats in x['inst']]
    cursussen.append(c)
faq = {'@type': 'FAQPage', '@id': URL + '#faq', 'mainEntity': [
    {'@type': 'Question', 'name': v, 'acceptedAnswer': {'@type': 'Answer', 'text': t}} for v, t in FAQ]}
os.makedirs('opleiding', exist_ok=True)
json.dump({'peildatum': PEIL, 'graph': cursussen + [faq], 'bronnen': list(B.values())},
          open('opleiding/ld.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- zoekindex ----
zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if r.get('p') != 'opleiding']
idx.append({'t': 'Opleiding hypotheekadviseur / Erkend Hypothecair Planner', 'd': OMS, 'u': FN, 'c': 'Opleiding', 'p': 'opleiding'})
for i, (t, _) in enumerate(STAPPEN):
    idx.append({'t': f'Opleiding – stap {i + 1}: {t}', 'd': kaal(STAPPEN[i][1]), 'u': FN + '#route', 'c': 'Opleiding', 'p': 'opleiding'})
for x in AANBIEDERS:
    idx.append({'t': 'Leergang Hypothecair Planner – ' + x['naam'], 'd': f'{x["prijs"]}. {x["opzet"]} {x["start"]}', 'u': FN + '#aanbieders', 'c': 'Opleiding', 'p': 'opleiding'})
for v, t in FAQ:
    idx.append({'t': v, 'd': t, 'u': FN + '#faq', 'c': 'Opleiding › veelgestelde vragen', 'p': 'opleiding'})
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'opleiding: {len(AANBIEDERS)} instituten, {len(FAQ)} vragen')
