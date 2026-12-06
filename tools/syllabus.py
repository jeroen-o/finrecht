#!/usr/bin/env python3
"""FINrecht.nl – zoekindex voor de NVHP-syllabus (nvhp-syllabus.nl).

Haalt de vier boeken en de bijlagen op en maakt per paragraaf (h3/h4 met id)
een zoekitem met een directe link naar die paragraaf. Van de tekst worden
alleen trefwoorden opgenomen (unieke woorden, zonder stopwoorden), geen
leesbare tekst: zo is de kennis doorzoekbaar zonder de syllabus over te nemen.

Schrijft assets/zoekindex-syllabus.js (window.FR_SYL). De zoekbalk laadt dit
bestand pas bij het eerste gebruik, zodat pagina's niet trager worden.
Mislukt het ophalen, dan blijft het bestaande bestand staan.

Gebruik:  python3 tools/syllabus.py
"""
import html
import json
import os
import re
import sys
import urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
BASIS = 'https://nvhp-syllabus.nl/'
BOEKEN = [('boek1.html', 'Boek 1 – Recht en fiscaliteit'), ('boek2.html', 'Boek 2 – Planning'),
          ('boek3.html', 'Boek 3 – Financieren'), ('boek4.html', 'Boek 4 – De klant in beeld'),
          ('bijlagen.html', 'Bijlagen')]
UIT = 'assets/zoekindex-syllabus.js'

STOP = set('''aan achter af al alle alleen als altijd ander andere anders bij bijvoorbeeld binnen boven daar daarbij daarom daarna daarvan
dan dat de deze die dit doen door dus een eens eigen elk elke en er ergens even geen gelijk geweest gewoon haar had heb hebben heeft hem
het hier hij hoe hun iets ieder iemand in is ja je jij kan kon kunnen kunt laat maar me meer men met mij mijn moet moeten na naar naast
niet niets nog nu of om omdat onder ons ook op over per reeds sinds sommige te tegen toch toe tot tussen u uit uw van veel voor vooral
waar waarbij waardoor waarin waarop wanneer want waren was wat we wel welk welke werd werden wie wij wil worden wordt zal ze zei zelf zich
zij zijn zo zoals zonder zou zouden zullen ofwel indien echter tevens namelijk zowel waarvan hierbij hiervan hierin daarin daarmee waarmee
eerst daarnaast verder steeds vaak meestal mogelijk sprake geval gevallen kader hiervoor daarvoor dient dienen gaat gaan komt komen
heel weer andere onze jouw wordt werd zullen kunnen moeten mogen zouden enkele aantal ongeveer behandelen behandeld hoofdstuk paragraaf
onderstaande bovenstaande volgende volgt blijkt zien zie bijlage voorbeeld'''.split())


def kaal(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


ACR = {'BW', 'IB', 'DGA', 'KEW', 'EWS', 'SEW', 'BEW', 'AOW', 'ANW', 'WW', 'WIA', 'WAO', 'WGA', 'IVA', 'NHG', 'AFM', 'DNB', 'AVG',
       'CBI', 'NBI', 'BV', 'NV', 'VOF', 'CV', 'WOZ', 'BKR', 'LTV', 'LTI', 'SEH', 'PE', 'EU', 'BTW', 'OVB', 'VPB', 'ZZP', 'SVB', 'UWV',
       'ABP', 'ANBI', 'BOR', 'DB', 'DC', 'NIBUD', 'KYC', 'ORV', 'AOV', 'VVE', 'NVHP', 'SVn', 'HRA', 'ETF', 'ETF\'s', 'OCW', 'II', 'III', 'IV'}
WETTEN = {'WFT': 'Wft', 'WTP': 'Wtp', 'WWFT': 'Wwft', 'BGFO': 'BGfo', 'PW': 'Pw', 'SW': 'SW', 'AWIR': 'Awir'}


def kop(t):
    t = kaal(t)
    m = re.match(r'^([\d.]+\s+)?(.*)$', t)
    nr, rest = m.group(1) or '', m.group(2)
    if rest.isupper() or sum(c.isupper() for c in rest) > 0.6 * max(1, sum(c.isalpha() for c in rest)):
        woorden = rest.split()
        def fix(w):
            k = re.sub(r'\W', '', w)
            if k in WETTEN:
                return w.replace(k, WETTEN[k])
            return w if k in ACR else w.lower()
        rest = ' '.join(fix(w) for w in woorden)
        rest = rest[:1].upper() + rest[1:]
    return (nr + rest).strip()


def trefwoorden(tekst_html):
    tekst = kaal(tekst_html)
    acr = {w.lower() for w in re.findall(r'\b[A-Z]{2,5}\b', tekst)}
    woorden = re.findall(r"[a-zà-ÿ0-9][a-zà-ÿ0-9'-]*[a-zà-ÿ0-9]", tekst.lower())
    gezien, uit = set(), []
    for w in woorden:
        if w in gezien or w in STOP:
            continue
        if w.isdigit() and not (len(w) == 4 and w.startswith('20')):
            continue
        if len(w) < 4 and w not in acr:
            continue
        gezien.add(w)
        uit.append(w)
    return ' '.join(uit[:220])


def haal(u):
    req = urllib.request.Request(BASIS + u, headers={'User-Agent': 'FINrecht-zoekindex/1.0'})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read().decode('utf-8', 'replace')


items = []
for fn, boek in BOEKEN:
    try:
        s = haal(fn)
    except Exception as e:
        print(f'syllabus: ophalen {fn} mislukt ({e}); bestaande index blijft staan', file=sys.stderr)
        sys.exit(0)
    s = re.sub(r'<(nav|script|style|header|footer)\b.*?</\1>', '', s, flags=re.S)
    delen = re.split(r'(<h[1-4]\b[^>]*>.*?</h[1-4]>)', s, flags=re.S)
    hoofdstuk = ''
    for i in range(1, len(delen), 2):
        h = delen[i]
        tekst = delen[i + 1] if i + 1 < len(delen) else ''
        niveau = int(h[2])
        idm = re.search(r'\bid="([^"]+)"', h)
        titel = kop(re.sub(r'^<h\d[^>]*>|</h\d>$', '', h))
        if not titel:
            continue
        if niveau <= 2:
            if niveau == 2:
                hoofdstuk = ''
            continue
        if 'class="chapter"' in h:
            hoofdstuk = titel
        if not idm and fn != 'bijlagen.html':
            continue
        url = BASIS + fn + ('#' + idm.group(1) if idm else '')
        c = 'Syllabus ' + boek + (f' › {hoofdstuk}' if hoofdstuk and hoofdstuk != titel else '')
        items.append({'t': titel, 'd': '', 'u': url, 'c': c, 'k': trefwoorden(tekst), 'p': 'syllabus'})

if len(items) < 50:
    print(f'syllabus: maar {len(items)} paragrafen gevonden; bestaande index blijft staan', file=sys.stderr)
    sys.exit(0)
open(UIT, 'w', encoding='utf-8').write(
    '/* NVHP-syllabus (nvhp-syllabus.nl): paragrafen + trefwoorden. Gegenereerd door tools/syllabus.py */\n'
    'window.FR_SYL=' + json.dumps(items, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'syllabus: {len(items)} paragrafen, {os.path.getsize(UIT) // 1024} kB')
