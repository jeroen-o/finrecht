#!/usr/bin/env python3
"""Eenmalige omzetting: 'Belangrijkste wijzigingen belastingen 2026' (Ministerie van Financiën,
16 december 2025, versie 1.1) van PDF-tekst (pdftotext -layout) naar HTML.

Gebruik: pdftotext -layout bron.pdf bron.txt && python3 tools/bp2026_omzetten.py bron.txt
Schrijft belastingplan2026/inhoud.html. Handmatige correcties daarna in dat bestand.
"""
import html, re, sys, os

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
regels = open(sys.argv[1], encoding='utf-8').read().replace('\f', '\n').split('\n')
# start bij hoofdstuk 1 (inleiding wordt apart geschreven)
start = next(i for i, l in enumerate(regels) if re.match(r'^\s*1\. Loon- en inkomstenbelasting', l))
eind = next((i for i, l in enumerate(regels) if l.strip().startswith('Deze brochure is een uitgave van')), len(regels))
regels = [l for l in regels[start:eind] if not re.search(r'BELANGRIJKSTE WIJZIGINGEN BELASTINGEN 2026 \|', l)]

esc = lambda s: html.escape(s, quote=False)
KOP = re.compile(r'^\s{0,4}(\d+(?:\.\d+){0,2})\.?\s+(\S.*)$')
TABEL = re.compile(r'^\s*(Tabel \d+)\s+(.*)$')
FIG = re.compile(r'^\s*(Figuur \d+)\s+(.*)$')
cellen = lambda l: [c.strip() for c in re.split(r'\s{2,}', re.sub(r'•\s+', '• ', l.strip())) if c.strip()]

uit, para, lijst = [], [], []
def flush():
    global para, lijst
    if para:
        uit.append('<p>' + esc(' '.join(para)) + '</p>'); para = []
    if lijst:
        uit.append('<ul>' + ''.join(f'<li>{esc(x)}</li>' for x in lijst) + '</ul>'); lijst = []

def is_kop(i):
    m = KOP.match(regels[i])
    if not m: return None
    nr, t = m.groups()
    delen = nr.split('.')
    if int(delen[0]) > 9 or any(len(d) > 2 for d in delen): return None
    if len(regels[i].strip()) > 110 or re.match(r'^[\d.,%€ ]+$', t): return None
    if '.' not in nr and not regels[i].lstrip().startswith(nr + '.'): return None  # hoofdstuk: "1. Titel"
    if re.search(r'\s{3,}\S', t): return None  # tabelregel
    return nr, t


def nabewerking(s):
    """Figuren als afbeelding of toegankelijke tabel; eenheden en hoofdstuknummers."""
    s = s.replace('<!--FIGUUR Figuur 1: Arbeidskorting in 2025 en 2026.-->', FIG1)
    s = s.replace('<!--FIGUUR Figuur 2: Aanpassing bpm-tabel.-->', FIG2)
    s = s.replace('<!--FIGUUR Figuur 3: Hogere kansspelbelasting-->', FIG3)
    s = re.sub(r'(\d) ?m3\b', r'\1 m³', s)
    s = re.sub(r'\bm3\b', 'm³', s)
    s = re.sub(r'<div class="bp26-tab-wrap"[^>]*aria-label="Tabel 7 .*?</div>', TAB7, s, flags=re.S)
    s = re.sub(r'<div class="bp26-tab-wrap"[^>]*aria-label="Tabel 39 .*?</div>', TAB39, s, flags=re.S)
    s = s.replace(' m aardgas 3', ' m³ aardgas').replace('per m3', 'per m³').replace('CO2', 'CO₂')
    s = re.sub(r'<h2 id="par-(\d)">(\d) ', r'<h2 id="par-\1">\2. ', s)
    return s


FIG1 = ('<figure class="bp26-fig"><img src="assets/img/bp2026-arbeidskorting.png" width="1253" height="704" loading="lazy" '
        'alt="Lijngrafiek van de arbeidskorting naar arbeidsinkomen in 2025 en 2026. De korting loopt op tot ruim € 5.000 rond € 45.000 '
        'inkomen en daalt daarna naar nul rond € 130.000. De lijn voor 2026 ligt iets boven die van 2025. De exacte bedragen staan in tabel 21.">'
        '<figcaption>Figuur 1 – Arbeidskorting in 2025 en 2026 (zie tabel 21 voor de bedragen)</figcaption></figure>')
FIG2 = ('<div class="bp26-tab-wrap" role="region" aria-label="Figuur 2 – Aanpassing bpm-tabel" tabindex="0"><table class="bp26-tab">'
        '<caption>Figuur 2 – Aanpassing bpm-tabel 2026: hoe werkt het?</caption><thead><tr><th scope="col">I. CO₂-uitstoot vanaf</th>'
        '<th scope="col">II. en tot</th><th scope="col">III. Vast bedrag</th><th scope="col">IV. Per gram boven kolom I</th></tr></thead><tbody>'
        '<tr><th scope="row">0 gram/km</th><td>77 gram/km</td><td>€ 687</td><td>€ 2</td></tr>'
        '<tr><th scope="row">77 gram/km</th><td>100 gram/km</td><td>€ 841</td><td>€ 82</td></tr>'
        '<tr><th scope="row">100 gram/km</th><td>139 gram/km</td><td>€ 2.727</td><td>€ 181</td></tr>'
        '<tr><th scope="row">139 gram/km</th><td>155 gram/km</td><td>€ 9.786</td><td>€ 297</td></tr>'
        '<tr><th scope="row">155 gram/km</th><td>–</td><td>€ 14.538</td><td>€ 594</td></tr></tbody></table></div>'
        '<p class="bp26-noot">Berekening: trek van de CO₂-uitstoot van de auto de waarde uit kolom I af, vermenigvuldig de uitkomst met het '
        'bedrag uit kolom IV en tel daar het bedrag uit kolom III bij op. De dieseltoeslag is € 114,83 per gram CO₂-uitstoot boven de '
        '69 gram CO₂-uitstoot per kilometer.</p>')
TAB7 = ('<div class="bp26-tab-wrap" role="region" aria-label="Tabel 7 – Tarieven energiebelasting 2025-2026 voor aardgas bij glastuinbouw per m³ (excl. btw)" tabindex="0">'
        '<table class="bp26-tab"><caption>Tabel 7 – Tarieven energiebelastingtarieven 2025-2026 voor aardgas bij glastuinbouw per m³ (excl. btw)</caption>'
        '<thead><tr><td></td><th scope="col">2025</th><th scope="col">2026</th></tr></thead><tbody>'
        '<tr><th scope="row">0 - 170.000 m³ aardgas</th><td>€ 0,13298</td><td>€ 0,18020</td></tr>'
        '<tr><th scope="row">170.000 - 1 mln. m³ aardgas</th><td>€ 0,13576</td><td>€ 0,15881</td></tr></tbody></table></div>')
TAB39 = ('<div class="bp26-tab-wrap" role="region" aria-label="Tabel 39 – Maximale extra lijfrentepremieaftrek bij stakende ondernemers" tabindex="0">'
         '<table class="bp26-tab"><caption>Tabel 39 – Maximale extra lijfrentepremieaftrek bij stakende ondernemers</caption>'
         '<thead><tr><td></td><th scope="col">2025</th><th scope="col">2026</th></tr></thead><tbody>'
         '<tr><th scope="row"><ul class="bp26-cel"><li>Stakingen door ondernemers die ten hoogste 5 jaar jonger zijn dan de AOW-leeftijd</li>'
         '<li>Staking door ondernemer die 45% of meer arbeidsongeschikt is, mits de lijfrente-uitkeringen ingaan binnen zes maanden na het staken</li>'
         '<li>Het staken van de onderneming door overlijden</li></ul></th><td>€ 566.197</td><td>€ 574.867</td></tr>'
         '<tr><th scope="row"><ul class="bp26-cel"><li>Stakingen door ondernemers met een leeftijd tussen de 15 en 5 jaar lager dan de AOW-leeftijd</li>'
         '<li>Stakingen door ondernemers indien de lijfrente-uitkeringen direct ingaan</li></ul></th><td>€ 283.110</td><td>€ 287.445</td></tr>'
         '<tr><th scope="row">Overige gevallen</th><td>€ 141.564</td><td>€ 143.732</td></tr></tbody></table></div>')
FIG3 = ('<div class="bp26-tab-wrap" role="region" aria-label="Figuur 3 – Hogere kansspelbelasting" tabindex="0"><table class="bp26-tab">'
        '<caption>Figuur 3 – Hogere kansspelbelasting: stapsgewijze verhoging</caption><thead><tr><td></td><th scope="col">2024</th>'
        '<th scope="col">2025</th><th scope="col">2026</th></tr></thead><tbody><tr><th scope="row">Tarief kansspelbelasting</th>'
        '<td>30,5%</td><td>34,2%</td><td>37,8%</td></tr></tbody></table></div>')

i = 0
BIJLAGE = False
while i < len(regels):
    l = regels[i]
    s = l.strip()
    if not s:
        flush(); i += 1; continue
    if s.startswith('BIJLAGE 1'):
        flush(); uit.append('<h2 id="bijlage-1">Bijlage 1 – Fiscale parameters 2025-2026</h2>'); BIJLAGE = True; i += 1; continue
    m = TABEL.match(l)
    if m:
        flush()
        cap = m.group(1) + ' – ' + m.group(2).rstrip('.')
        i += 1
        rijen, noot = [], []
        leeg = 0
        while i < len(regels):
            t = regels[i]
            if not t.strip():
                leeg += 1
                if leeg >= 2 and rijen: break
                i += 1; continue
            if TABEL.match(t) or is_kop(i) or t.strip().startswith('BIJLAGE'): break
            c = cellen(t)
            if t.strip().startswith('*'):
                noot.append(t.strip()); i += 1; continue
            # lopende tekst na tabel: lange regel zonder kolommen
            if len(c) == 1 and len(t.strip()) > 70 and not t.startswith(' '):
                break
            volgende = next((regels[j] for j in range(i + 1, min(i + 4, len(regels))) if regels[j].strip()), '')
            if len(c) == 1 and (volgende.strip().startswith('•') or c[0].endswith(':')) and not c[0].startswith('•'):
                rijen.append(['§' + c[0]])  # groepskop
            elif len(c) == 1 and rijen and len(rijen[-1]) > 1:
                rijen[-1][0] += ' ' + c[0]
            else:
                rijen.append(c)
            leeg = 0; i += 1
        if rijen:
            kop = rijen[0] if all(re.match(r'^(\d{4}|[€>]|tot|vanaf|Schijf|Tarief|Grondslag|Per|Vanaf|Tot)', x) or len(x) < 25 for x in rijen[0]) and not re.search(r'\d,\d|%', ' '.join(rijen[0][1:])) else None
            n = max(len(r) for r in rijen)
            h = f'<div class="bp26-tab-wrap" role="region" aria-label="{esc(cap)}" tabindex="0"><table class="bp26-tab"><caption>{esc(cap)}</caption>'
            body = rijen
            if kop:
                kc = ([''] * (n - len(kop))) + kop
                h += '<thead><tr>' + ''.join(f'<th scope="col">{esc(x)}</th>' if x else '<td></td>' for x in kc) + '</tr></thead>'
                body = rijen[1:]
            h += '<tbody>'
            for r in body:
                if r[0].startswith('§'):
                    h += f'<tr class="groep"><th scope="colgroup" colspan="{n}">{esc(r[0][1:])}</th></tr>'; continue
                if len(r) < n: r = r[:1] + [''] * (n - len(r)) + r[1:]
                sub = r[0].startswith('•')
                lbl = r[0].lstrip('• ').strip()
                h += '<tr' + (' class="sub"' if sub else '') + f'><th scope="row">{esc(lbl)}</th>' + ''.join(f'<td>{esc(x)}</td>' for x in r[1:]) + '</tr>'
            h += '</tbody></table></div>'
            if noot: h += '<p class="bp26-noot">' + esc(' '.join(noot)) + '</p>'
            uit.append(h)
        continue
    m = FIG.match(l)
    if m:
        flush(); uit.append(f'<!--FIGUUR {m.group(1)}: {esc(m.group(2))}-->'); i += 1; continue
    k = is_kop(i)
    if k:
        flush()
        nr, t = k
        # vervolgregel van de kop (ingesprongen, kort)
        insp = len(regels[i]) - len(regels[i].lstrip())
        while i + 1 < len(regels) and regels[i + 1].strip() and (len(regels[i + 1]) - len(regels[i + 1].lstrip())) > insp + 1 and not KOP.match(regels[i + 1]) and len(regels[i + 1].strip()) < 75:
            t += ' ' + regels[i + 1].strip(); i += 1
        niv = nr.count('.')
        tag = {0: 'h2', 1: 'h3', 2: 'h4'}[niv]
        uit.append(f'<{tag} id="par-{nr.replace(".", "-")}">{esc(nr)} {esc(t)}</{tag}>')
        i += 1; continue
    if re.match(r'^[•▪\-–]\s', s):
        if para: flush()
        lijst.append(re.sub(r'^[•▪\-–]\s+', '', s)); i += 1; continue
    if lijst and l.startswith('  ') and not para:
        lijst[-1] += ' ' + s; i += 1; continue
    para.append(s); i += 1
flush()
s = '\n'.join(uit) + '\n'
s = nabewerking(s)
open(os.path.join(R, 'belastingplan2026/inhoud.html'), 'w', encoding='utf-8').write(s)
print(len(uit), 'blokken;', sum(1 for x in uit if 'bp26-tab' in x), 'tabellen;', sum(1 for x in uit if x.startswith('<h')), 'koppen')
