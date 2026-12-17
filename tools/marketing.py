#!/usr/bin/env python3
"""FINrecht.nl – Marketingmaterialen voor de Hypothecair Planner.

Bouwt:
- marketing-materialen.html: kant-en-klare berichten en afbeeldingen op basis van de NVHP-brochures
  (hypothecairplanner.nl/consument/brochures) en NVHP-thema's (hypothecairplanner.nl/adviseur/themas),
  met deelknoppen voor e-mail, WhatsApp, LinkedIn, Facebook en Instagram en eigen contactgegevens.
- deel/<slug>.html: een deelpagina per item voor de consument (met Open Graph-afbeelding), waarop de
  contactgegevens van de adviseur via de link (querystring) worden getoond.
- marketing/items.json: invoer voor tools/marketing_beelden.js (afbeeldingen 1080×1080 en 1200×630).
- zoekindex-items (p 'marketing').

Teksten zijn eigen samenvattingen; geen cijfers, rentes of productbeloftes.
Gebruik:  python3 tools/marketing.py   (daarna node tools/marketing_beelden.js en python3 tools/seo.py)
"""
import hashlib
import html
import json
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(R)
FN = 'marketing-materialen.html'
SITE = 'https://finrecht.nl/'
PEIL = '2026-12-17'
TITEL = 'Marketingmaterialen voor de Hypothecair Planner'
OMS = ('Kant-en-klare berichten en afbeeldingen op basis van de NVHP-brochures en -thema\'s. Vul je eigen gegevens in '
       'en deel direct via e-mail, WhatsApp, LinkedIn, Facebook of Instagram.')
NVHP = 'https://www.hypothecairplanner.nl'
PDF = NVHP + '/sites/default/files/2026-08/'
ZOEK = NVHP + '/zoek-een-hypotheekadviseur-voor-het-beste-advies'
BROCHURES = NVHP + '/consument/brochures'
THEMAS = NVHP + '/adviseur/themas'

# ---- inhoud ----------------------------------------------------------------------------------
# soort, slug, titel, kicker, kort (social), tekst (deelpagina), pdf, tags
ITEMS = [
    # Brochures (titels zoals op hypothecairplanner.nl/consument/brochures)
    dict(soort='brochure', slug='stap-voor-stap-hypotheek', titel='Stap voor stap uitleg over een hypotheek',
         kicker='Brochure · Eerste woning',
         kort='Een huis kopen en geen idee waar je moet beginnen? We zetten de stappen van oriëntatie tot de sleutel voor je op een rij, in begrijpelijke taal.',
         tekst=['Een hypotheek afsluiten is voor de meeste mensen een eenmalige, grote beslissing. In deze brochure lopen we het hele traject stap voor stap door: van je eerste oriëntatie en de vraag wat je kunt lenen, tot het advies, de offerte en het moment bij de notaris.',
                'Zo weet je vooraf wat er komt en welke keuzes je moet maken. We lopen het traject graag samen met je door.'],
         pdf='Stap%20voor%20stap%20uitleg%20over%20een%20hypotheek.pdf', tags=['hypotheek', 'huiskopen', 'starters']),
    dict(soort='brochure', slug='laten-we-gaan-bouwen', titel='Laten we gaan bouwen!', kicker='Brochure · Nieuwbouw en zelfbouw',
         kort='Plannen om te bouwen? Bij nieuwbouw of zelfbouw komt er bij de financiering meer kijken dan bij een bestaande woning. We vertellen je graag waar je op let.',
         tekst=['Bouwen vraagt om een andere financiering dan het kopen van een bestaande woning. Denk aan een bouwdepot, betalen in termijnen en de periode waarin je mogelijk dubbele lasten hebt.',
                'In deze brochure leggen we op hoofdlijnen uit hoe financieren bij nieuwbouw en zelfbouw werkt. We bespreken graag met je welke punten voor jouw plannen belangrijk zijn.'],
         pdf='Laten%20we%20gaan%20bouwen.pdf', tags=['nieuwbouw', 'zelfbouw', 'hypotheek']),
    dict(soort='brochure', slug='echtscheiding-hypotheek', titel='Echtscheiding en de gevolgen voor je hypotheek', kicker='Brochure · Scheiding',
         kort='Uit elkaar gaan is ingrijpend. Wat gebeurt er met het huis en de hypotheek? Wij zetten de belangrijkste vragen op een rij.',
         tekst=['Bij een scheiding komen veel vragen tegelijk: kan een van beiden in de woning blijven, wat gebeurt er met de hypotheek en hoe zit het met de renteaftrek en het pensioen?',
                'Deze brochure helpt je overzicht te krijgen. We kijken graag met je mee naar de financiële gevolgen, nu en later.'],
         pdf='Echtscheiding%20en%20de%20gevolgen%20voor%20je%20hypotheek.pdf', tags=['scheiding', 'hypotheek', 'financieleplanning']),
    dict(soort='brochure', slug='aflossingsvrije-hypotheek', titel='De aflossingsvrije hypotheek', kicker='Brochure · Aflossingsvrij',
         kort='Heb je een aflossingsvrije hypotheek? Dan is het verstandig om op tijd na te denken over het einde van de looptijd. We leggen je graag uit waarom.',
         tekst=['Bij een aflossingsvrije hypotheek los je tijdens de looptijd niet af. Aan het einde staat de schuld dus nog open. Geldverstrekkers kijken hier steeds kritischer naar, bijvoorbeeld bij het verlengen van de rente, verhuizen of verhogen.',
                'In deze brochure leggen we uit wat een aflossingsvrije hypotheek is en waarom het loont om er tijdig naar te kijken. We bespreken graag met je hoe je er aan het einde van de looptijd voor staat.'],
         pdf='De%20aflossingsvrije%20hypotheek.pdf', tags=['aflossingsvrij', 'hypotheek', 'zorgplicht']),
    dict(soort='brochure', slug='aflossing-hypotheek', titel='De aflossing van je hypotheek', kicker='Brochure · Aflossen',
         kort='Extra aflossen, sparen of beleggen? Wat past bij jou hangt af van je situatie en plannen. We zetten de mogelijkheden voor je op een rij.',
         tekst=['Aflossen verlaagt je schuld en je maandlasten, maar het geld zit daarna in je huis. Of extra aflossen verstandig is, hangt af van je inkomen, je buffer, je plannen en de fiscale gevolgen.',
                'In deze brochure zetten we de mogelijkheden en aandachtspunten op een rij. We bespreken graag met je wat in jouw situatie past.'],
         pdf='Aflossing%20hypotheek.pdf', tags=['aflossen', 'hypotheek', 'geldzaken']),
    dict(soort='brochure', slug='duurzaam-verbouwen', titel='Duurzaam verbouwen', kicker='Brochure · Verduurzamen',
         kort='Je huis verduurzamen: minder energieverbruik, meer comfort. Maar hoe financier je het? We geven je graag een overzicht.',
         tekst=['Isoleren, een warmtepomp of zonnepanelen: verduurzamen kost geld, maar kan je woonlasten op termijn verlagen en je woning aantrekkelijker maken.',
                'In deze brochure laten we zien welke maatregelen er zijn. We bespreken graag met je welke financieringsmogelijkheden bij jouw woning passen.'],
         pdf='Duurzaamheid_0.pdf', tags=['duurzaamheid', 'verduurzamen', 'hypotheek']),
    dict(soort='brochure', slug='omdat-het-om-jouw-toekomst-gaat', titel='Omdat het om jouw toekomst gaat', kicker='Brochure · Hypothecair Planner',
         kort='Een hypotheek loopt vaak dertig jaar mee. Daarom kijken we verder dan vandaag: naar je hele financiële toekomst.',
         tekst=['Een hypotheek is geen handtekening op één dag, maar een verbintenis die jaren meegaat. Een Erkend Hypothecair Planner kijkt daarom niet alleen naar de lening, maar ook naar wat er in je leven kan veranderen: gezin, werk, pensioen en onvoorziene situaties.',
                'In deze brochure lees je hoe we als Hypothecair Planner werken en waarom dat verschil maakt.'],
         pdf='Omdat%20het%20om%20jouw%20toekomst%20gaat.pdf', tags=['hypothecairplanner', 'financieleplanning', 'hypotheek']),
    dict(soort='brochure', slug='huren-of-kopen', titel='Woning: huren of kopen?', kicker='Brochure · Huren of kopen',
         kort='Blijven huren of toch kopen? Het antwoord hangt af van meer dan alleen de maandlast. We helpen je graag de afweging te maken.',
         tekst=['Kopen geeft vrijheid en kan vermogen opbouwen, huren geeft flexibiliteit. Welke keuze bij jou past, hangt af van je inkomen, je plannen en hoe zeker je je toekomst inschat.',
                'In deze brochure zetten we de voor- en nadelen op een rij. We denken graag met je mee over de keuze die bij jou past.'],
         pdf='Huren%20of%20kopen.pdf', tags=['hurenofkopen', 'woning', 'starters']),
    dict(soort='brochure', slug='maandlasten-huishouding', titel='Passen de maandlasten in jouw financiële huishouding?', kicker='Brochure · Leenruimte',
         kort='Wat je mag lenen is niet altijd wat je wilt betalen. We kijken samen met je naar wat er overblijft voor de rest van je leven.',
         tekst=['De maximale hypotheek volgt uit de leennormen. Maar of de maandlasten echt passen, hangt af van jouw uitgaven, je wensen en wat je opzij wilt zetten.',
                'In deze brochure helpen we je om je leenruimte te zien in het licht van je hele huishoudboekje. We rekenen het graag samen met je door.'],
         pdf='Leenruimte.pdf', tags=['leenruimte', 'maandlasten', 'hypotheek']),
    dict(soort='brochure', slug='hypotheek-onderhoud', titel='Je hypotheek is jouw en onze blijvende aandacht waard', kicker='Brochure · Onderhoud',
         kort='Je hypotheek afgesloten? Dan begint het eigenlijk pas. Je leven verandert, dus we kijken regelmatig samen met je naar je hypotheek.',
         tekst=['Een nieuwe baan, gezinsuitbreiding, een scheiding of het einde van je rentevaste periode: je situatie verandert, en daarmee soms ook wat de beste hypotheek voor je is.',
                'In deze brochure leggen we uit waarom het verstandig is je hypotheek periodiek te laten bekijken. We kijken graag samen met je of je hypotheek nog past.'],
         pdf='Hypotheek%20onderhoud.pdf', tags=['hypotheekonderhoud', 'nazorg', 'hypotheek']),
    dict(soort='brochure', slug='ondernemer-hypotheek', titel='De ondernemer en "zijn" hypotheek', kicker='Brochure · Ondernemers',
         kort='Ondernemer en een hypotheek nodig? Je inkomen wordt anders beoordeeld dan dat van iemand in loondienst. We leggen je graag uit hoe.',
         tekst=['Voor ondernemers is het aanvragen van een hypotheek vaak ingewikkelder. Geldverstrekkers kijken naar je cijfers over meerdere jaren en naar de vooruitzichten van je onderneming.',
                'In deze brochure zetten we op een rij waar je als ondernemer op let, ook rond pensioen en arbeidsongeschiktheid. We bespreken graag met je wat in jouw situatie past.'],
         pdf='De%20ondernemer%20en%20zijn%20hypotheek.pdf', tags=['ondernemer', 'zzp', 'hypotheek']),
    dict(soort='brochure', slug='schenking-familie', titel='Schenking vanuit familie voor de eigen woning', kicker='Brochure · Schenken',
         kort='Wil (schoon)familie helpen bij de aankoop van een huis? Een schenking kan, maar de regels luisteren nauw. We zetten ze graag voor je op een rij.',
         tekst=['Een schenking van ouders of familie kan helpen om een woning te kopen of de hypotheek te verlagen. Voor de schenkbelasting en de gevolgen voor je hypotheek gelden wel voorwaarden.',
                'In deze brochure geven we een overzicht. We kijken graag met je mee voordat de schenking plaatsvindt.'],
         pdf='Schenking%20vanuit%20familie.pdf', tags=['schenken', 'familie', 'eigenwoning']),
    dict(soort='brochure', slug='gedragscode', titel='Waarom de NVHP-gedragscode van belang is', kicker='Brochure · Gedragscode',
         kort='Een Erkend Hypothecair Planner werkt volgens de gedragscode van de NVHP. Wat betekent dat voor jou als klant? We leggen het je graag uit.',
         tekst=['Naast de wettelijke eisen houdt een Erkend Hypothecair Planner zich aan de gedragscode van de NVHP. Die gaat over deskundigheid, zorgvuldigheid en het belang van de klant.',
                'In deze brochure lees je wat de gedragscode inhoudt en waarom die voor jou als klant belangrijk is. Daar houden we ons aan.'],
         pdf='Gedragscode.pdf', tags=['gedragscode', 'hypothecairplanner', 'kwaliteit']),
    dict(soort='brochure', slug='familiehypotheek-brochure', titel='Familiehypotheek', kicker='Brochure · Lenen in de familie',
         kort='Geld lenen van je ouders voor je huis? Een familiehypotheek kan aantrekkelijk zijn, mits je het goed vastlegt. We helpen je daar graag bij.',
         tekst=['Bij een familiehypotheek leen je (een deel van) het geld voor je woning van familie. Dat kan voordelen hebben, maar de Belastingdienst stelt eisen en ook de onderlinge verhoudingen verdienen aandacht.',
                'In deze brochure leggen we uit hoe een familiehypotheek werkt en wat je goed moet regelen. We helpen je graag om het goed vast te leggen.'],
         pdf='Familiehypotheek.pdf', tags=['familiehypotheek', 'lenen', 'eigenwoning']),
    # Thema's (naar hypothecairplanner.nl/adviseur/themas; consumentgerichte vertaling)
    dict(soort='thema', slug='thema-aflossingsvrij', titel='Aflossingsvrije hypotheek: geldverstrekkers worden kritischer', kicker='Thema · Aflossingsvrij',
         kort='Geldverstrekkers passen sinds 2026 hun beleid voor aflossingsvrije hypotheken aan. Heb jij een aflossingsvrij deel? We bekijken graag tijdig met je wat dit voor je betekent.',
         tekst=['Toezichthouders DNB en de ECB vragen banken om scherper te kijken naar aflossingsvrije hypotheken. Geldverstrekkers passen daarom hun beleid aan. Dat kan gevolgen hebben bij het verlengen van je rentevaste periode, bij verhuizen, oversluiten of verhogen.',
                'Het beleid verschilt per geldverstrekker en verandert nog. We kijken graag met je mee hoe je er aan het einde van de looptijd voor staat en welke stappen nu verstandig zijn.'],
         pdf='De%20aflossingsvrije%20hypotheek.pdf', tags=['aflossingsvrij', 'hypotheek', 'geldzaken'],
         bron=NVHP + '/themas/aflossingsvrije-hypotheek'),
    dict(soort='thema', slug='thema-fundering', titel='Funderingsrisico: bespreek het vóór je een bod doet', kicker='Thema · Fundering',
         kort='Sinds 1 april 2026 staat in elk taxatierapport een funderingsrisicoklasse. Die komt vaak pas na het kopen op tafel. We bespreken het daarom graag met je vóór je een bod doet.',
         tekst=['In het taxatierapport staat sinds 1 april 2026 een funderingsrisicoklasse, van A tot en met E. Het taxatierapport komt meestal pas na het tekenen van de koopovereenkomst. Bij een ongunstige klasse kan financieren lastig worden, juist op een moment dat je weinig meer kunt veranderen.',
                'Vraag daarom vóór je een bod doet naar informatie over de fundering. We bespreken het risico graag met je voordat je biedt.'],
         pdf=None, tags=['fundering', 'huiskopen', 'taxatie'], bron=NVHP + '/themas/funderingsrisicos-het-hypotheekadvies'),
    dict(soort='thema', slug='thema-onderhoud-nazorg', titel='Je hypotheek na het afsluiten: maak heldere afspraken', kicker='Thema · Onderhoud en nazorg',
         kort='Wat doen we nog voor je nadat de hypotheek is afgesloten? We spreken het vooraf met je af, dan weet je waar je aan toe bent.',
         tekst=['Na het afsluiten verandert je leven en soms ook je product. Je adviseur moet je informeren bij een belangrijke wijziging van je product. Wat daarnaast gebeurt, zoals periodiek je hypotheek bekijken of je waarschuwen voor het einde van je rentevaste periode, hangt af van de afspraken die je maakt.',
                'We maken graag heldere afspraken met je over de nazorg en leggen die vast.'],
         pdf='Hypotheek%20onderhoud.pdf', tags=['nazorg', 'hypotheekonderhoud', 'hypotheek'], bron=NVHP + '/themas/onderhoud-en-nazorg'),
    dict(soort='thema', slug='thema-familiehypotheek', titel='Familiehypotheek: zakelijk vastleggen voorkomt problemen', kicker='Thema · Familiehypotheek',
         kort='Lenen binnen de familie wordt steeds vaker gebruikt om een huis te kopen. Het werkt alleen goed als je het zakelijk regelt en ook echt zo uitvoert. We helpen je daar graag bij.',
         tekst=['Voor renteaftrek op een familielening gelden dezelfde eisen als bij een gewone eigenwoningschuld: het geld gaat naar de woning, je lost af binnen maximaal dertig jaar, je betaalt een marktconforme rente en je geeft de lening elk jaar op in je aangifte.',
                'In de praktijk gaat het vaak mis bij de uitvoering, bijvoorbeeld als de rente niet echt wordt betaald. We helpen je graag het goed vast te leggen en kijken ook naar schenken als alternatief.'],
         pdf='Familiehypotheek.pdf', tags=['familiehypotheek', 'schenken', 'eigenwoning'], bron=NVHP + '/themas/familiehypotheek'),
    dict(soort='thema', slug='thema-verzilveren', titel='Overwaarde opnemen zonder te verhuizen', kicker='Thema · Verzilveren',
         kort='Wil je op latere leeftijd de waarde van je huis gebruiken zonder te verhuizen? Er zijn verschillende vormen. We informeren je er graag over.',
         tekst=['Steeds meer senioren willen een deel van de overwaarde van hun woning gebruiken, bijvoorbeeld om de woning aan te passen of om meer te kunnen besteden. Daarvoor zijn grofweg twee vormen: een lening waarover je rente betaalt, of een lening waarbij de rente wordt bijgeschreven en de schuld dus groeit.',
                'Welke vorm past, hangt af van je inkomen, je wensen en wat je wilt nalaten. We zetten de mogelijkheden en gevolgen graag voor je op een rij.'],
         pdf=None, tags=['overwaarde', 'senioren', 'wonen'], bron=NVHP + '/themas/verzilveren-overwaarde-opnemen'),
    dict(soort='thema', slug='thema-duurzaamheid', titel='Verduurzamen hoort bij een goed hypotheekadvies', kicker='Thema · Duurzaamheid',
         kort='Bij een hypotheekadvies hoort ook de vraag: hoe duurzaam is je woning, en wat wil je daaraan doen? We nemen het graag mee in je plannen.',
         tekst=['Verduurzamen raakt je woonlasten, het comfort en de waarde van je woning. Daarom hoort het thuis in het hypotheekadvies: welke maatregelen passen bij je woning, je budget en je plannen, en hoe financier je ze?',
                'We brengen graag samen met jou in beeld welke stappen logisch zijn.'],
         pdf='Duurzaamheid_0.pdf', tags=['duurzaamheid', 'verduurzamen', 'woning'], bron=NVHP + '/adviseur/themas/duurzaamheid-informatie'),
]


def esc(s):
    return html.escape(str(s), quote=True)


for it in ITEMS:
    it['url'] = f'{SITE}deel/{it["slug"]}.html'
    it['pdf_url'] = PDF + it['pdf'] if it.get('pdf') else None
    it['sq'] = f'assets/img/marketing/{it["slug"]}.jpg'
    it['og'] = f'assets/img/marketing/og-{it["slug"]}.jpg'

os.makedirs('marketing', exist_ok=True)
json.dump({'peildatum': PEIL, 'items': [{k: it[k] for k in ('slug', 'soort', 'titel', 'kicker', 'kort')} for it in ITEMS]},
          open('marketing/items.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---- deelpagina's voor de consument ------------------------------------------------------------
DEEL_CSS = '''
:root{--navy:#003078;--navy-d:#001f52;--rood:#b00038;--rood-d:#8a002c;--roze:#fbe9ee;--text:#24303f;--muted:#5f6b76;--line:#e6e9ef;--bg:#f5f7fb}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font:400 17px/1.7 Ruda,Arial,sans-serif}
a{color:var(--navy)}
.w{max-width:820px;margin:0 auto;padding:0 20px}
.kop{background:#fff;box-shadow:0 1px 0 var(--line)}
.kop .w{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:78px}
.kop img{display:block;height:54px;width:auto}
.kop img.eigen{height:50px;max-width:45%;object-fit:contain}.kop img[hidden]{display:none}
.hero{position:relative;color:#fff;background:var(--navy) center/cover no-repeat;min-height:420px;display:flex;align-items:flex-end;overflow:hidden}
.hero::before{content:"";position:absolute;inset:0;background:linear-gradient(100deg,rgba(0,31,82,.94) 0%,rgba(0,48,120,.82) 42%,rgba(0,48,120,.25) 75%,rgba(0,48,120,.05) 100%)}
.hero .w{position:relative;padding-top:56px;padding-bottom:110px;width:100%}
.hero svg.boog{position:absolute;left:0;right:0;bottom:-1px;width:100%;height:90px;display:block}
.k{display:inline-block;background:var(--rood);color:#fff;font:700 12px/1 Ruda,sans-serif;letter-spacing:1.6px;text-transform:uppercase;padding:8px 13px;border-radius:999px}
h1{font:700 44px/1.08 "League Spartan",Arial,sans-serif;margin:0 0 14px;max-width:620px;text-wrap:balance}
.lead{font-size:19px;line-height:1.55;max-width:560px;margin:0;color:#e3eaf7}
.inhoud{position:relative;margin-top:-56px}
.kaart{background:#fff;border-radius:16px;box-shadow:0 12px 40px rgba(0,31,82,.12);padding:30px 32px}
.kaart p{margin:0 0 14px}.kaart p:last-of-type{margin-bottom:0}
.acties{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.knop{display:inline-flex;align-items:center;gap:10px;text-decoration:none;font:700 16px/1 Ruda,sans-serif;padding:15px 20px;border-radius:999px;transition:transform .15s,box-shadow .15s}
.knop:hover{transform:translateY(-1px);box-shadow:0 6px 18px rgba(176,0,56,.25)}
.knop svg{width:18px;height:18px;flex:none}
.knop.p{background:var(--rood);color:#fff}.knop.s{background:#fff;color:var(--navy);box-shadow:inset 0 0 0 2px var(--navy)}
.adv{margin-top:22px;background:#fff;border-radius:16px;box-shadow:0 12px 40px rgba(0,31,82,.10);overflow:hidden}
.adv[hidden]{display:none}
.adv-kop{background:var(--navy);color:#fff;padding:14px 32px;font:700 15px/1.3 "League Spartan",Arial,sans-serif;letter-spacing:.3px}
.adv-in{display:flex;gap:22px;align-items:center;padding:24px 32px 28px;flex-wrap:wrap}
.adv-beeld{width:88px;height:88px;border-radius:50%;background:var(--roze);display:flex;align-items:center;justify-content:center;flex:none;overflow:hidden;
  font:700 30px "League Spartan",Arial,sans-serif;color:var(--rood);box-shadow:inset 0 0 0 3px #fff,0 0 0 2px var(--roze)}
.adv-beeld img{width:78%;height:78%;object-fit:contain}.adv-beeld.foto img{width:100%;height:100%;object-fit:cover}.adv-beeld.logo{background:#fff}
.adv-tekst{flex:1;min-width:200px}
.adv-naam{font:700 24px/1.2 "League Spartan",Arial,sans-serif;color:var(--navy);margin:0}
.adv-rol{color:var(--rood);font-weight:700;margin:4px 0 0;font-size:15px}
.adv-kantoor{color:var(--muted);margin:2px 0 0;font-size:15px}
.adv-knoppen{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.adv-knoppen .knop{padding:11px 16px;font-size:15px}
.pay{margin:34px 0 0;background:var(--navy);color:#fff;border-radius:16px;padding:22px 28px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.pay b{font:700 22px "League Spartan",Arial,sans-serif}.pay b span{color:#ff5a78}
.pay small{color:#c9d4ea;font-size:13px}
footer{padding:22px 0 40px;font-size:13px;color:var(--muted);line-height:1.6}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
@media (max-width:640px){body{font-size:16px}.hero{min-height:360px}.hero .w{padding-top:36px;padding-bottom:96px}
 h1{font-size:32px}.lead{font-size:17px}.kaart{padding:22px 20px}.adv-kop{padding:12px 20px}.adv-in{padding:20px;gap:14px;align-items:flex-start}.adv-beeld{width:60px;height:60px;font-size:22px}.adv-tekst{min-width:0}
 .knop{width:100%;justify-content:center}.adv-knoppen .knop{width:auto;flex:1 1 auto}.kop img{height:44px}.kop img.eigen{height:40px}}
'''

ICO_DL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>'

DEEL_JS = r'''
(function(){var q=new URLSearchParams(location.search),v=function(k){return (q.get(k)||'').slice(0,120).trim()};
var h=new URLSearchParams(location.hash.slice(1));
var bron=function(k){var m=h.get(k)||'';if(/^[wjp][A-Za-z0-9_-]{20,8000}$/.test(m)){var b=m.slice(1).replace(/-/g,'+').replace(/_/g,'/');while(b.length%4)b+='=';
  return 'data:'+{w:'image/webp',j:'image/jpeg',p:'image/png'}[m[0]]+';base64,'+b}var u=(q.get(k)||'').slice(0,300).trim();return /^https:\/\/[^\s<>"]+$/i.test(u)?u:''};
var l=bron('l'),okL=!!l,f=bron('f'),okF=!!f;
if(okL){var lg=document.getElementById('eigen-logo');lg.onload=function(){lg.hidden=false};lg.onerror=function(){lg.remove()};lg.src=l}
var n=v('n'),k=v('k'),t=v('t'),e=v('e'),w=v('w'),r=v('r');if(!(n||k||t||e||w))return;
var box=document.getElementById('adviseur');box.hidden=false;
var SVG={tel:'<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 mail:'<path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/>',web:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>'};
var el=function(tag,cls,txt){var x=document.createElement(tag);if(cls)x.className=cls;if(txt)x.textContent=txt;return x};
var beeld=document.getElementById('adv-beeld');
var zet=function(src,cls){var bi=new Image();bi.alt='';bi.referrerPolicy='no-referrer';bi.onload=function(){beeld.textContent='';beeld.className='adv-beeld '+cls;beeld.appendChild(bi)};bi.onerror=function(){if(cls==='foto'&&okL)zet(l,'logo')};bi.src=src};
if(okF)zet(f,'foto');else if(okL)zet(l,'logo');
var ini=(n||k).split(/\s+/).filter(Boolean);beeld.textContent=((ini[0]||'')[0]||'').toUpperCase()+(ini.length>1?(ini[ini.length-1][0]||'').toUpperCase():'');
var tx=document.getElementById('adv-tekst');
tx.appendChild(el('p','adv-naam',n||k));
if(n)tx.appendChild(el('p','adv-rol',r==='1'?'Erkend Hypothecair Planner':'Hypotheekadviseur'));
if(n&&k)tx.appendChild(el('p','adv-kantoor',k));
var kn=el('div','adv-knoppen');
var knop=function(href,label,ico,cls){var a=el('a','knop '+cls);a.href=href;a.rel='noopener';
 a.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+SVG[ico]+'</svg>';
 a.appendChild(document.createTextNode(label));kn.appendChild(a)};
if(t&&/^[+0-9 ()-]{6,20}$/.test(t))knop('tel:'+t.replace(/[^+0-9]/g,''),'Bel mij','tel','p');
if(e&&/^[^@\s<>]+@[^@\s<>]+\.[a-z]{2,}$/i.test(e))knop('mailto:'+e,'Mail mij','mail','s');
if(w&&/^https?:\/\/[^\s<>"]+$/i.test(w)){knop(w,w.replace(/^https?:\/\/(www\.)?/,'').replace(/\/$/,''),'web','s');kn.lastChild.target='_blank'}
if(kn.children.length)tx.appendChild(kn);})();
'''


def deelpagina(it):
    titel = it['titel']
    oms = it['kort']
    knoppen = ''
    if it['pdf_url']:
        knoppen += f'<a class="knop p" href="{esc(it["pdf_url"])}" target="_blank" rel="noopener">{ICO_DL}Download de brochure (PDF)</a>'
    tekst = ''.join(f'<p>{esc(p)}</p>' for p in it['tekst'])
    foto = f'../assets/img/marketing/foto/{it["slug"]}.jpg'
    return f'''<!doctype html>
<html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(titel)} | NVHP</title>
<meta name="description" content="{esc(oms)}">
<link rel="canonical" href="{esc(it['url'])}">
<meta property="og:type" content="article"><meta property="og:locale" content="nl_NL"><meta property="og:site_name" content="NVHP · FINrecht.nl">
<meta property="og:title" content="{esc(titel)}"><meta property="og:description" content="{esc(oms)}">
<meta property="og:url" content="{esc(it['url'])}"><meta property="og:image" content="{SITE}{it['og']}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(titel)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#003078">
<link rel="icon" href="../assets/img/finrecht-icoon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@700&family=Ruda:wght@400;700&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="{foto}">
<style>{DEEL_CSS}</style></head>
<body><header class="kop"><div class="w"><a href="{NVHP}" target="_blank" rel="noopener"><img src="../assets/img/nvhp-logo.png" alt="NVHP – Nederlandse Vereniging van Hypothecair Planners" width="640" height="430"></a><img id="eigen-logo" class="eigen" alt="Logo van je adviseur" hidden referrerpolicy="no-referrer"></div></header>
<main>
<section class="hero" style="background-image:url('{foto}')"><div class="w"><h1>{esc(titel)}</h1><p class="lead">{esc(oms)}</p></div>
<svg class="boog" viewBox="0 0 1440 90" preserveAspectRatio="none" aria-hidden="true"><path d="M0 60 Q720 -20 1440 50 L1440 90 L0 90Z" fill="#f5f7fb"/><path d="M0 60 Q720 -20 1440 50" fill="none" stroke="#b00038" stroke-width="8"/></svg></section>
<div class="w inhoud">
<article class="kaart">{tekst}<div class="acties">{knoppen}</div></article>
<section class="adv" id="adviseur" hidden aria-labelledby="adv-h"><h2 class="adv-kop" id="adv-h" style="margin:0">Vragen? Neem gerust contact met ons op</h2>
<div class="adv-in"><div class="adv-beeld" id="adv-beeld" aria-hidden="true"></div><div class="adv-tekst" id="adv-tekst"></div></div></section>
<div class="pay"><b>Voor een hypotheek die kl<span role="img" aria-label="o">&#9829;</span>pt</b><small>Nederlandse Vereniging van Hypothecair Planners</small></div>
</div></main>
<footer><div class="w">Deze pagina geeft algemene informatie en is geen persoonlijk advies. Voor advies over jouw situatie neem je contact op met een hypotheekadviseur, bij voorkeur een Erkend Hypothecair Planner.
Brochures en thema's: <a href="{BROCHURES}" target="_blank" rel="noopener">NVHP</a>. Pagina gemaakt via <a href="../{FN}">FINrecht.nl</a>.</div></footer>
<script>{DEEL_JS}</script></body></html>
'''


os.makedirs('deel', exist_ok=True)
geldig = set()
for it in ITEMS:
    f = f'deel/{it["slug"]}.html'
    geldig.add(f)
    open(f, 'w', encoding='utf-8').write(deelpagina(it))
for f in os.listdir('deel'):
    if f'deel/{f}' not in geldig:
        os.remove(f'deel/{f}')

# ---- hoofdpagina ------------------------------------------------------------------------------
T = open('disclaimer.html', encoding='utf-8').read()
HEAD, rest = T.split('<main id="inhoud">', 1)
HEAD = re.sub(r'<!--seo-->.*?<!--/seo-->\n?', '', HEAD, flags=re.S)
FOOT = rest[rest.index('\n<section class="band">'):]

data_js = [{'s': it['slug'], 'soort': it['soort'], 't': it['titel'], 'kicker': it['kicker'], 'kort': it['kort'], 'u': it['url'],
            'sq': it['sq'], 'foto': f'assets/img/marketing/foto/{it["slug"]}.jpg', 'tags': it['tags']} for it in ITEMS]

ICO = {
    'mail': '<path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/>',
    'wa': '<path d="M4 20l1.3-3.9A8 8 0 1 1 8 19z"/><path d="M9 9.5c.5 2 2.5 4 4.5 4.5l1.2-1.2 2 1-.5 1.7c-3.5.3-7.5-3.7-7.2-7.2l1.7-.5 1 2z"/>',
    'li': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>',
    'fb': '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H7v4h3v7h4v-7h3l1-4h-4V8z"/>',
    'ig': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.01"/>',
    'kop': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h3"/>',
    'dl': '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
}


def ico(k):
    return (f'<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICO[k]}</svg>')


KNOPPEN = [('mail', 'E-mail'), ('wa', 'WhatsApp'), ('li', 'LinkedIn'), ('fb', 'Facebook'), ('ig', 'Instagram'),
           ('kop', 'Kopieer tekst'), ('dl', 'Download')]

b = []
b.append('<div class="intro-box"><p class="kicker">Marketing</p><h1 class="mk-h1">Marketingmaterialen voor de Hypothecair Planner</h1>'
         '<p class="kort-antwoord">Kant-en-klare berichten en afbeeldingen die aansluiten bij de '
         f'<a href="{BROCHURES}" target="_blank" rel="noopener">NVHP-brochures</a> en de <a href="{THEMAS}" target="_blank" rel="noopener">NVHP-thema\'s</a>. '
         'Vul je eigen gegevens in, pas de tekst eventueel aan en deel direct via e-mail, WhatsApp, LinkedIn, Facebook of Instagram. '
         'Elke link opent een deelpagina voor je klant met de brochure en jouw contactgegevens.</p>'
         f'<p class="meta">{len([i for i in ITEMS if i["soort"] == "brochure"])} brochures · {len([i for i in ITEMS if i["soort"] == "thema"])} thema\'s · stand 17 december 2026</p></div>')

b.append('<section class="card" aria-labelledby="mk-zo"><h2 class="card-h" id="mk-zo">Zo werkt het</h2><ol class="mk-stap">'
         '<li><strong>Maak je profiel:</strong> naam, kantoor, contactgegevens en je eigen logo. Ze komen in elke afbeelding, onder elk bericht en op de deelpagina.</li>'
         '<li><strong>Bewaar je profiel</strong> op dit apparaat, of exporteer het als bestand voor een ander apparaat. Er gaat niets naar FINrecht.nl.</li>'
         '<li><strong>Kies een formaat en onderwerp</strong> en pas de tekst aan; ook je aangepaste teksten worden bewaard.</li>'
         '<li><strong>Deel.</strong> Elke knop stuurt de afbeelding mee met de tekst. Op je telefoon opent het deelmenu: kies de app en alles staat klaar. '
         'Op de computer opent WhatsApp met de tekst en staat de afbeelding op je klembord (plakken met Ctrl+V). Bij de andere knoppen wordt de afbeelding gedownload en opent de app of website; voeg daar de afbeelding toe (bij LinkedIn, Facebook en Instagram staat de tekst al op het klembord).</li></ol></section>')

b.append('<section class="card mk-gegevens" aria-labelledby="mk-geg"><h2 class="card-h" id="mk-geg">Jouw profiel</h2>'
         '<div class="mk-prof"><div class="mk-form">'
         '<label>Naam<input id="mk-n" autocomplete="name" maxlength="80" placeholder="Voornaam Achternaam"></label>'
         '<label>Kantoor<input id="mk-k" autocomplete="organization" maxlength="80" placeholder="Naam adviespraktijk"></label>'
         '<label>Telefoon<input id="mk-t" type="tel" autocomplete="tel" maxlength="20" placeholder="06 12345678"></label>'
         '<label>E-mail<input id="mk-e" type="email" autocomplete="email" maxlength="80" placeholder="naam@kantoor.nl"></label>'
         '<label>Website<input id="mk-w" type="url" autocomplete="url" maxlength="120" placeholder="https://www.kantoor.nl"></label>'
         '<label class="mk-check"><input id="mk-r" type="checkbox"> Ik sta ingeschreven als Erkend Hypothecair Planner (NVHP)</label>'
         '</div><div class="mk-logo"><p class="mk-lbl" id="mk-logo-lbl">Eigen logo</p>'
         '<div class="mk-logo-vak" id="mk-logo-vak"><span>Nog geen logo</span></div>'
         '<div class="mk-knoppen"><label class="mk-b mk-kop mk-upl">Logo kiezen<input id="mk-logo" type="file" accept="image/png,image/jpeg,image/webp" class="sr" aria-describedby="mk-logo-lbl"></label>'
         '<button type="button" class="mk-b mk-kop" id="mk-logo-weg" hidden>Verwijderen</button></div>'
         '<p class="mk-noot">PNG met transparante achtergrond werkt het mooist. Max. 5 MB.</p>'
         '<p class="mk-lbl" id="mk-foto-lbl">Profielfoto</p>'
         '<div class="mk-logo-vak mk-foto-vak" id="mk-foto-vak"><span>Nog geen foto</span></div>'
         '<div class="mk-knoppen"><label class="mk-b mk-kop mk-upl">Foto kiezen<input id="mk-foto" type="file" accept="image/png,image/jpeg,image/webp" class="sr" aria-describedby="mk-foto-lbl"></label>'
         '<button type="button" class="mk-b mk-kop" id="mk-foto-weg" hidden>Verwijderen</button></div>'
         '<p class="mk-noot">Je logo en foto komen in je afbeeldingen.</p>'
         '<label class="mk-check"><input id="mk-mee" type="checkbox" checked> Logo en foto ook tonen op de pagina die je klant opent (de link wordt daardoor langer)</label>'
         '<label class="mk-check"><input id="mk-kort" type="checkbox" checked aria-describedby="mk-kort-uitleg"> Korte link maken (is.gd)</label>'
         '<p class="mk-noot" id="mk-kort-uitleg">De lange link met je gegevens en foto gaat dan naar de externe dienst is.gd, die er een korte link van maakt. Liever niet? Zet dit vinkje uit.</p>'
         '<button type="button" class="mk-b mk-kop" id="mk-voorbeeld">Bekijk je klantpagina</button></div></div>'
         '<div class="mk-opslag"><label class="mk-check"><input id="mk-bewaar" type="checkbox" checked> Profiel en teksten bewaren op dit apparaat</label>'
         '<span class="mk-status" id="mk-status" role="status" aria-live="polite"></span>'
         '<div class="mk-knoppen"><button type="button" class="mk-b mk-kop" id="mk-export">Profiel exporteren</button>'
         '<label class="mk-b mk-kop mk-upl">Profiel importeren<input id="mk-import" type="file" accept="application/json,.json" class="sr"></label>'
         '<button type="button" class="mk-b mk-kop" id="mk-wis">Bewaarde gegevens wissen</button></div>'
         '<p class="mk-noot">Bewaren gebeurt alleen in deze browser op dit apparaat. Gebruik je een gedeelde computer, zet het vinkje dan uit of wis je gegevens na afloop. '
         'Met exporteren maak je een bestand dat je op een ander apparaat weer importeert.</p></div></section>')

b.append('<div class="mk-balk"><div class="mk-filter" role="group" aria-label="Filter materialen">'
         '<button type="button" class="mk-f" aria-pressed="true" data-f="alle">Alles</button>'
         '<button type="button" class="mk-f" aria-pressed="false" data-f="brochure">Brochures</button>'
         '<button type="button" class="mk-f" aria-pressed="false" data-f="thema">Thema\'s</button></div>'
         '<label class="mk-fmt">Formaat afbeelding <select id="mk-fmt">'
         '<option value="vierkant">Vierkant 1080 × 1080 (feed)</option><option value="story">Staand 1080 × 1920 (story, status)</option>'
         '<option value="liggend">Liggend 1200 × 630 (LinkedIn, Facebook)</option></select></label></div>')

kaarten = []
for i, it in enumerate(ITEMS):
    links = ''
    if it['pdf_url']:
        links += f'<a href="{esc(it["pdf_url"])}" target="_blank" rel="noopener">Brochure (PDF)</a>'
    links += f'<a href="deel/{it["slug"]}.html" target="_blank" rel="noopener">Deelpagina bekijken</a>'
    if it.get('bron'):
        links += f'<a href="{esc(it["bron"])}" target="_blank" rel="noopener">NVHP-thema (leden)</a>'
    knoppen = ''.join(f'<button type="button" class="mk-b mk-{k}" data-act="{k}" data-i="{i}">{ico(k)}<span>{lbl}</span></button>'
                      for k, lbl in KNOPPEN)
    kaarten.append(
        f'<article class="mk-kaart" id="{it["slug"]}" data-soort="{it["soort"]}">'
        f'<div class="mk-beeld"><img id="mk-img-{i}" src="{it["sq"]}" alt="Deelafbeelding: {esc(it["titel"])}" width="1080" height="1080" loading="lazy"></div>'
        f'<div class="mk-in"><p class="mk-kick">{esc(it["kicker"])}</p><h2 class="mk-t">{esc(it["titel"])}</h2>'
        f'<label class="sr" for="mk-txt-{i}">Berichttekst {esc(it["titel"])}</label>'
        f'<textarea id="mk-txt-{i}" class="mk-txt" rows="6" data-i="{i}"></textarea>'
        f'<div class="mk-knoppen">{knoppen}</div><p class="mk-links">{links}<button type="button" class="mk-herstel" data-i="{i}">Standaardtekst</button></p></div></article>')
b.append('<div class="mk-grid">' + '\n'.join(kaarten) + '</div>')

b.append('<div class="status-bar" role="note"><p><strong>Let op: jij bent verantwoordelijk voor wat je deelt.</strong> '
         'Marketinguitingen over financiële diensten moeten correct, duidelijk en niet misleidend zijn (art. 4:19 Wft). '
         'Noem geen rentes of bedragen zonder actuele bron en doe geen toezeggingen over acceptatie of uitkomsten. '
         'Voer de titel Erkend Hypothecair Planner en het NVHP-logo alleen als je in het register van de NVHP staat. '
         'De brochures zijn van de NVHP (stand augustus 2026); de NVHP aanvaardt geen aansprakelijkheid voor inhoud of gebruik. '
         'Deel geen klantgegevens via sociale media.</p></div>')
b.append('<div class="mk-toast" role="status" aria-live="polite" id="mk-toast"></div>')

JS = r'''
<script id="mk-data" type="application/json">%DATA%</script>
<script src="assets/mk-render.js?v=%V%"></script>
<script>
(function(){
var D=JSON.parse(document.getElementById('mk-data').textContent);
var $=function(id){return document.getElementById(id)};
var SLEUTEL='finrecht-marketing-v1',VELDEN=['n','k','t','e','w'];
var P={n:'',k:'',t:'',e:'',w:'',r:false,mee:true,kort:true,logo:'',foto:'',teksten:{}};
var logoImg=null,fotoImg=null,mini={l:'',f:''},nvhp=null,fotos={},fmt='vierkant';
/* ---------- opslag (alleen in deze browser) ---------- */
function lees(){try{var s=localStorage.getItem(SLEUTEL);return s?JSON.parse(s):null}catch(e){return null}}
function schoon(o){var x={n:'',k:'',t:'',e:'',w:'',r:false,mee:true,kort:true,logo:'',foto:'',teksten:{}};if(!o||typeof o!=='object')return x;
 VELDEN.forEach(function(k){if(typeof o[k]==='string')x[k]=o[k].slice(0,k==='w'?120:80)});x.r=!!o.r;if(o.mee===false)x.mee=false;if(o.kort===false)x.kort=false;
 if(typeof o.logo==='string'&&/^data:image\/png;base64,[A-Za-z0-9+\/=]+$/.test(o.logo)&&o.logo.length<1500000)x.logo=o.logo;
 if(typeof o.foto==='string'&&/^data:image\/jpeg;base64,[A-Za-z0-9+\/=]+$/.test(o.foto)&&o.foto.length<1500000)x.foto=o.foto;
 if(o.teksten&&typeof o.teksten==='object')D.forEach(function(d){var t=o.teksten[d.s];if(typeof t==='string')x.teksten[d.s]=t.slice(0,3000)});return x}
function status(m){$('mk-status').textContent=m}
function bewaar(){if(!$('mk-bewaar').checked){status('Niet bewaard (vinkje staat uit).');return}
 try{localStorage.setItem(SLEUTEL,JSON.stringify(P));status('Bewaard op dit apparaat · '+new Date().toLocaleTimeString('nl-NL',{hour:'2-digit',minute:'2-digit'}))}
 catch(e){status('Bewaren lukt niet in deze browser (privévenster of opslag vol). Exporteer je profiel als bestand.')}}
var bewaarT;function bewaarLater(){clearTimeout(bewaarT);bewaarT=setTimeout(bewaar,500)}
/* ---------- profiel in formulier ---------- */
function naarForm(){VELDEN.forEach(function(k){$('mk-'+k).value=P[k]});$('mk-r').checked=P.r;$('mk-mee').checked=P.mee;$('mk-kort').checked=P.kort;toonLogo();toonFoto()}
function uitForm(){VELDEN.forEach(function(k){P[k]=($('mk-'+k).value||'').trim()});P.r=$('mk-r').checked;P.mee=$('mk-mee').checked;P.kort=$('mk-kort').checked}
function toonLogo(){var v=$('mk-logo-vak');v.textContent='';
 if(P.logo){var i=new Image();i.src=P.logo;i.alt='Jouw logo';v.appendChild(i);$('mk-logo-weg').hidden=false;
   logoImg=new Image();logoImg.onload=herteken;logoImg.src=P.logo;maakMini('l')}
 else{var s=document.createElement('span');s.textContent='Nog geen logo';v.appendChild(s);$('mk-logo-weg').hidden=true;logoImg=null;mini.l=''}}
/* logo verkleinen en als PNG bewaren */
$('mk-logo').addEventListener('change',function(){var f=this.files&&this.files[0];this.value='';if(!f)return;
 if(!/^image\/(png|jpeg|webp)$/.test(f.type)){toast('Kies een PNG-, JPG- of WebP-bestand.');return}
 if(f.size>5*1024*1024){toast('Het logo is groter dan 5 MB.');return}
 var u=URL.createObjectURL(f),im=new Image();im.onload=function(){var m=Math.min(1,600/im.width,300/im.height),c=document.createElement('canvas');
   c.width=Math.max(1,Math.round(im.width*m));c.height=Math.max(1,Math.round(im.height*m));c.getContext('2d').drawImage(im,0,0,c.width,c.height);
   URL.revokeObjectURL(u);P.logo=c.toDataURL('image/png');toonLogo();bewaarLater()};
 im.onerror=function(){toast('Dit bestand kan niet als afbeelding worden gelezen.')};im.src=u});
$('mk-logo-weg').addEventListener('click',function(){P.logo='';toonLogo();herteken();bewaarLater()});
function toonFoto(){var v=$('mk-foto-vak');v.textContent='';
 if(P.foto){var i=new Image();i.src=P.foto;i.alt='Jouw profielfoto';v.appendChild(i);$('mk-foto-weg').hidden=false;
   fotoImg=new Image();fotoImg.onload=herteken;fotoImg.src=P.foto;maakMini('f')}
 else{var s=document.createElement('span');s.textContent='Nog geen foto';v.appendChild(s);$('mk-foto-weg').hidden=true;fotoImg=null;mini.f=''}}
/* foto vierkant bijsnijden en als JPG bewaren */
$('mk-foto').addEventListener('change',function(){var f=this.files&&this.files[0];this.value='';if(!f)return;
 if(!/^image\/(png|jpeg|webp)$/.test(f.type)){toast('Kies een PNG-, JPG- of WebP-bestand.');return}
 if(f.size>8*1024*1024){toast('De foto is groter dan 8 MB.');return}
 var u=URL.createObjectURL(f),im=new Image();im.onload=function(){var z=Math.min(im.width,im.height),c=document.createElement('canvas');c.width=c.height=Math.min(480,z);
   var x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,c.width,c.height);x.drawImage(im,(im.width-z)/2,Math.max(0,(im.height-z)*0.3),z,z,0,0,c.width,c.height);
   URL.revokeObjectURL(u);P.foto=c.toDataURL('image/jpeg',0.86);toonFoto();herteken();bewaarLater()};
 im.onerror=function(){toast('Dit bestand kan niet als afbeelding worden gelezen.')};im.src=u});
$('mk-voorbeeld').addEventListener('click',function(){uitForm();var go=function(){open_(langeLink(D[0]))};if((P.foto&&!mini.f)||(P.logo&&!mini.l))setTimeout(go,400);else go()});
$('mk-foto-weg').addEventListener('click',function(){P.foto='';toonFoto();herteken();bewaarLater()});
/* kleine versies van logo en foto voor de link naar de deelpagina */
function maakMini(k){var src=k==='l'?P.logo:P.foto;if(!src){mini[k]='';return}var im=new Image();im.onload=function(){
  var c=document.createElement('canvas'),x=c.getContext('2d');
  if(k==='f'){c.width=c.height=56;x.drawImage(im,0,0,56,56)}else{var m=Math.min(1,150/im.width,50/im.height);c.width=Math.max(1,Math.round(im.width*m));c.height=Math.max(1,Math.round(im.height*m));x.drawImage(im,0,0,c.width,c.height)}
  var d=c.toDataURL('image/webp',0.42),t='w';if(d.indexOf('data:image/webp')!==0){if(k==='f'){d=c.toDataURL('image/jpeg',0.6);t='j'}else{d=c.toDataURL('image/png');t='p'}}
  mini[k]=t+d.split(',')[1].replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')};im.src=src}
VELDEN.concat(['r','mee','kort']).forEach(function(k){$('mk-'+k).addEventListener('input',function(){uitForm();vulTeksten();hertekenLater();bewaarLater()})});
$('mk-bewaar').addEventListener('change',function(){if(this.checked)bewaar();else{try{localStorage.removeItem(SLEUTEL)}catch(e){}status('Bewaren uitgezet; opgeslagen gegevens verwijderd.')}});
$('mk-wis').addEventListener('click',function(){try{localStorage.removeItem(SLEUTEL)}catch(e){}
 P=schoon(null);naarForm();document.querySelectorAll('.mk-txt').forEach(function(t){delete t.dataset.bewerkt});vulTeksten();herteken();status('Bewaarde gegevens gewist.')});
$('mk-export').addEventListener('click',function(){var b=new Blob([JSON.stringify(P,null,1)],{type:'application/json'}),a=document.createElement('a');
 a.href=URL.createObjectURL(b);a.download='finrecht-marketingprofiel.json';document.body.appendChild(a);a.click();a.remove();toast('Profiel geëxporteerd als bestand.')});
$('mk-import').addEventListener('change',function(){var f=this.files&&this.files[0];this.value='';if(!f)return;
 if(f.size>3*1024*1024){toast('Dit bestand is te groot voor een profiel.');return}
 var r=new FileReader();r.onload=function(){try{P=schoon(JSON.parse(r.result));naarForm();
   document.querySelectorAll('.mk-txt').forEach(function(t){delete t.dataset.bewerkt});vulTeksten();herteken();bewaar();toast('Profiel geïmporteerd.')}
   catch(e){toast('Dit is geen geldig profielbestand.')}};r.readAsText(f)});
/* ---------- teksten ---------- */
function langeLink(d){var q=[];[['n',P.n],['k',P.k],['t',P.t],['e',P.e],['w',/^https?:\/\//i.test(P.w)?P.w:'']].forEach(function(p){if(p[1])q.push(p[0]+'='+encodeURIComponent(p[1]))});
 if(P.r&&P.n)q.push('r=1');var h=[];if(P.mee){if(mini.l)h.push('l='+mini.l);if(mini.f)h.push('f='+mini.f)}
 return d.u+(q.length?'?'+q.join('&'):'')+(h.length?'#'+h.join('&'):'')}
/* korte link via is.gd (optioneel, standaard aan) */
var kortCache={};
function kortLink(u){var c=kortCache[u];if(c)return c;
 c=fetch('https://is.gd/create.php?format=json&url='+encodeURIComponent(u)).then(function(r){return r.json()}).then(function(j){
   return (j&&typeof j.shorturl==='string'&&/^https:\/\/is\.gd\/[A-Za-z0-9_]+$/.test(j.shorturl))?j.shorturl:u},function(){return u})
  .then(function(v){c.v=v;if(v===u)setTimeout(function(){if(kortCache[u]===c)delete kortCache[u]},60000);return v});
 kortCache[u]=c;return c}
function link(d){var u=langeLink(d);if(P.kort&&(P.n||P.k)){var c=kortCache[u];if(c&&c.v)return c.v}return u}
var vkT={};function voorKort(i,direct){clearTimeout(vkT[i]);var go=function(){if(P.kort&&(P.n||P.k))kortLink(langeLink(D[i]))};if(direct)go();else vkT[i]=setTimeout(go,1500)}
function handtekening(){var r=[];if(P.n)r.push(P.n+(P.r?', Erkend Hypothecair Planner':', hypotheekadviseur'));
 var c=[P.k,P.t,P.e,P.w].filter(Boolean);if(c.length)r.push(c.join(' · '));return r.join('\n')}
function tags(d){return d.tags.map(function(x){return '#'+x}).join(' ')+' #NVHP'}
function tekst(i,kanaal){var d=D[i],t=$('mk-txt-'+i).value.trim(),s=handtekening(),l=link(d);
 if(kanaal==='ig')return t+(s?'\n\n'+s:'')+'\n\nLink in bio of vraag me om de brochure.\n\n'+tags(d);
 if(kanaal==='wa'){var w=[];if(P.n)w.push('*'+P.n+'*');var rol=[P.n?(P.r?'Erkend Hypothecair Planner':'Hypotheekadviseur'):'',P.k].filter(Boolean).join(' · ');if(rol)w.push(P.n?rol:'*'+rol+'*');
   if(P.t)w.push('📞 '+P.t);if(P.e)w.push('✉️ '+P.e);if(/^https?:\/\//i.test(P.w))w.push('🌐 '+P.w.replace(/^https?:\/\/(www\.)?/i,'').replace(/\/$/,''));
   return '*'+d.t+'*\n\n'+t+'\n\n👉 Lees meer en download de brochure:\n'+l+(w.length?'\n\n'+w.join('\n'):'')}
 var uit=t+'\n\nLees meer: '+l;if(s)uit+='\n\n'+s;if(kanaal==='social')uit+='\n\n'+tags(d);return uit}
function vulTeksten(){D.forEach(function(d,i){var ta=$('mk-txt-'+i);if(!ta.dataset.bewerkt){var eigen=P.teksten[d.s];ta.value=eigen||d.kort;if(eigen)ta.dataset.bewerkt='1'}})}
document.querySelectorAll('.mk-txt').forEach(function(ta){ta.addEventListener('input',function(){ta.dataset.bewerkt='1';P.teksten[D[+ta.dataset.i].s]=ta.value;bewaarLater()})});
document.querySelectorAll('.mk-herstel').forEach(function(b){b.addEventListener('click',function(){var i=+b.dataset.i,ta=$('mk-txt-'+i);
 delete P.teksten[D[i].s];delete ta.dataset.bewerkt;ta.value=D[i].kort;bewaarLater();toast('Standaardtekst teruggezet.')})});
/* ---------- afbeeldingen ---------- */
function laad(src){return new Promise(function(ok,nok){var i=new Image();i.onload=function(){ok(i)};i.onerror=nok;i.src=src})}
var klaar=Promise.all([document.fonts?Promise.all([document.fonts.load('700 60px "League Spartan"'),document.fonts.load('700 30px Ruda'),document.fonts.load('500 30px Ruda')]):0,
 laad('assets/img/nvhp-logo.png').then(function(i){nvhp=i})]).catch(function(){});
function foto(d){if(!fotos[d.s])fotos[d.s]=laad(d.foto).catch(function(){return null});return fotos[d.s]}
function render(i,f){var d=D[i];return klaar.then(function(){return foto(d)}).then(function(fo){var c=document.createElement('canvas');
 MKRender.teken(c,{titel:d.t,kicker:d.kicker,kort:d.kort,soort:d.soort},P,f,{foto:fo,nvhp:nvhp,logo:logoImg,pf:fotoImg});return c})}
function blob(c){return new Promise(function(ok){c.toBlob(ok,'image/png')})}
var heeftProfiel=function(){return !!(P.n||P.k||P.logo||P.foto)};
var urls={};
function voorbeeld(i){var img=$('mk-img-'+i);
 if(!heeftProfiel()&&fmt==='vierkant'){if(urls[i]){URL.revokeObjectURL(urls[i]);delete urls[i]}img.src=D[i].sq;img.width=1080;img.height=1080;return Promise.resolve()}
 return render(i,fmt).then(blob).then(function(b){if(urls[i])URL.revokeObjectURL(urls[i]);urls[i]=URL.createObjectURL(b);img.src=urls[i];
  var m=MKRender.MATEN[fmt];img.width=m[0];img.height=m[1]})}
var zichtbaar={},io=('IntersectionObserver' in window)?new IntersectionObserver(function(es){es.forEach(function(e){var i=+e.target.dataset.i;
 if(e.isIntersecting&&!zichtbaar[i]){zichtbaar[i]=1;voorbeeld(i);voorKort(i)}})},{rootMargin:'400px'}):null;
function herteken(){zichtbaar={};document.querySelectorAll('.mk-kaart').forEach(function(k,i){k.dataset.i=i;
 if(io){io.unobserve(k);io.observe(k)}else voorbeeld(i)})}
var hT;function hertekenLater(){clearTimeout(hT);hT=setTimeout(herteken,350)}
$('mk-fmt').addEventListener('change',function(){fmt=this.value;document.querySelector('.mk-grid').dataset.fmt=fmt;herteken()});
/* ---------- delen ---------- */
var toastT;function toast(m){var t=$('mk-toast');t.textContent=m;t.classList.add('aan');clearTimeout(toastT);toastT=setTimeout(function(){t.classList.remove('aan')},4200)}
function kopieer(s){if(navigator.clipboard&&window.isSecureContext)return navigator.clipboard.writeText(s).catch(function(){});
 var ta=document.createElement('textarea');ta.value=s;ta.style.position='fixed';ta.style.opacity='0';document.body.appendChild(ta);ta.select();
 try{document.execCommand('copy')}catch(e){}document.body.removeChild(ta);return Promise.resolve()}
function open_(u){if(/^mailto:/i.test(u)){location.href=u;return}var a=document.createElement('a');a.href=u;a.target='_blank';a.rel='noopener';document.body.appendChild(a);a.click();a.remove()}
function naam(i,f){return 'nvhp-'+D[i].s+'-'+f+'.png'}
function download(i,f){return render(i,f).then(blob).then(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=naam(i,f);
 document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)})}
function kanBestanden(){try{return !!(navigator.canShare&&window.File&&navigator.canShare({files:[new File([''],'x.png',{type:'image/png'})]}))}catch(e){return false}}
var mobiel=/Android|iPhone|iPad|iPod/i.test(navigator.userAgent)||(navigator.maxTouchPoints>1&&/Mac/.test(navigator.platform));
/* afbeeldingen vooraf klaarzetten, zodat delen direct in de klik kan (iPhone eist dat) */
var cache={};function sleutel(i,f){return i+'|'+f+'|'+JSON.stringify([P.n,P.k,P.t,P.e,P.w,P.r,P.logo.length,P.foto.length])}
function bereid(i,f){var k=sleutel(i,f);if(!cache[k])cache[k]=render(i,f).then(blob).then(function(b){cache[k].b=b;return b});return cache[k]}
function deelFmt(act){return (act==='wa'||act==='ig')?(fmt==='liggend'?'vierkant':fmt):(act==='li'||act==='fb')?(fmt==='story'?'vierkant':fmt):fmt}
document.addEventListener('pointerdown',function(ev){var b=ev.target.closest('.mk-b[data-act]');if(!b)return;voorKort(+b.dataset.i,true);if(b.dataset.act!=='kop')bereid(+b.dataset.i,deelFmt(b.dataset.act))},true);
document.addEventListener('mouseover',function(ev){var k=ev.target.closest('.mk-kaart');if(k){voorKort(+k.dataset.i)}if(k&&!k.dataset.vooraf){k.dataset.vooraf='1';var i=+k.dataset.i;['wa','li'].forEach(function(a){bereid(i,deelFmt(a))})}});
function deel(i,f,t,b){var fl=new File([b],naam(i,f),{type:'image/png'});
 return navigator.share({files:[fl],text:t}).then(function(){return true},function(e){if(e&&e.name==='AbortError')return true;throw e})}
function deelBeeld(i,f,t,melding,anders,altijd){
 if(mobiel&&kanBestanden()){var p=bereid(i,f);
   var fout=function(){kopieer(t);toastKnop('Tik nog een keer om te delen.','Delen',function(){p.then(function(b){deel(i,f,t,b).catch(function(){toast('Delen lukte niet. Tekst gekopieerd; gebruik Download voor de afbeelding.')})})})};
   if(p.b)deel(i,f,t,p.b).catch(fout);else p.then(function(b){return deel(i,f,t,b)}).catch(fout);return}
 if(altijd&&window.ClipboardItem&&navigator.clipboard&&navigator.clipboard.write){
   navigator.clipboard.write([new ClipboardItem({'image/png':bereid(i,f)})]).then(function(){toast('Afbeelding gekopieerd. Plak hem in WhatsApp met Ctrl+V (Mac: Cmd+V); de tekst staat al klaar.');anders()},
     function(){download(i,f).then(function(){toast(melding)});anders()});return}
 download(i,f).then(function(){toast(melding)});anders()}
function toastKnop(m,label,fn){var t=$('mk-toast');t.textContent=m+' ';var b=document.createElement('button');b.type='button';b.className='mk-toastknop';b.textContent=label;
 b.addEventListener('click',function(){t.classList.remove('aan');fn()});t.appendChild(b);t.classList.add('aan');clearTimeout(toastT);clearTimeout(toastKnop.t);toastKnop.t=setTimeout(function(){t.classList.remove('aan')},12000)}
document.addEventListener('click',function(ev){var b=ev.target.closest('.mk-b[data-act]');if(!b)return;var i=+b.dataset.i,d=D[i],act=b.dataset.act;
 var t,f;
 if(P.kort&&(P.n||P.k)&&/^(mail|wa|li|fb|kop)$/.test(act)){var c=kortLink(langeLink(d));if(!c.v){toast('Korte link wordt gemaakt…');
   c.then(function(){toastKnop('Korte link is klaar.',b.textContent.trim()||'Delen',function(){b.click()})});return}}
 if(act==='mail'){t=tekst(i,'mail');deelBeeld(i,fmt,t,'Afbeelding gedownload. Voeg hem als bijlage toe aan je e-mail; de tekst staat al klaar.',function(){open_('mailto:?subject='+encodeURIComponent(d.t)+'&body='+encodeURIComponent(t))})}
 else if(act==='wa'){t=tekst(i,'wa');deelBeeld(i,deelFmt('wa'),t,'Afbeelding gedownload. Voeg hem in WhatsApp toe met de paperclip; de tekst staat al klaar.',function(){open_('https://wa.me/?text='+encodeURIComponent(t))},true)}
 else if(act==='li'){t=tekst(i,'social');deelBeeld(i,fmt==='story'?'vierkant':fmt,t,'Afbeelding gedownload en tekst gekopieerd. Voeg in LinkedIn de afbeelding toe en plak de tekst.',function(){kopieer(t);open_('https://www.linkedin.com/feed/?shareActive=true')})}
 else if(act==='fb'){t=tekst(i,'social');deelBeeld(i,fmt==='story'?'vierkant':fmt,t,'Afbeelding gedownload en tekst gekopieerd. Voeg in Facebook de afbeelding toe en plak de tekst.',function(){kopieer(t);open_('https://www.facebook.com/')})}
 else if(act==='ig'){t=tekst(i,'ig');kopieer(t);deelBeeld(i,fmt==='liggend'?'vierkant':fmt,t,'Afbeelding gedownload en bijschrift gekopieerd. Plaats de afbeelding in Instagram en plak het bijschrift.',function(){})}
 else if(act==='kop'){kopieer(tekst(i,'mail')).then(function(){toast('Tekst met link gekopieerd.')})}
 else if(act==='dl'){var m=MKRender.MATEN[fmt];download(i,fmt).then(function(){toast('Afbeelding gedownload ('+m[0]+' × '+m[1]+').')})}
});
document.querySelectorAll('.mk-f').forEach(function(f){f.addEventListener('click',function(){
 document.querySelectorAll('.mk-f').forEach(function(x){x.setAttribute('aria-pressed',x===f?'true':'false')});
 document.querySelectorAll('.mk-kaart').forEach(function(k){k.hidden=!(f.dataset.f==='alle'||k.dataset.soort===f.dataset.f)})})});
/* ---------- start ---------- */
var opgeslagen=lees();if(opgeslagen){P=schoon(opgeslagen);status('Profiel geladen van dit apparaat.')}
naarForm();vulTeksten();herteken();
})();
</script>'''.replace('%V%', hashlib.md5(open('assets/mk-render.js', 'rb').read()).hexdigest()[:8]).replace('%DATA%', json.dumps(data_js, ensure_ascii=False).replace('</', '<\\/'))

h = re.sub(r'<title>.*?</title>', f'<title>{esc(TITEL)} | FINrecht.nl</title>', HEAD, flags=re.S)
h = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(OMS)}">', h)
h = h.replace(' class="active" aria-current="page"', '')
h = h.replace(f'<a href="{FN}">', f'<a href="{FN}" class="active" aria-current="page">')
p = h + '<main id="inhoud">\n<section class="band top"><div class="wrap">\n' + '\n'.join(b) + '\n</div></section>' + FOOT
p = p.replace('</body>', JS + '\n</body>', 1)
open(FN, 'w', encoding='utf-8').write(p)

# ---- zoekindex ----
zi = open('assets/zoekindex.js', encoding='utf-8').read()
idx = json.loads(zi[zi.index('['):zi.rindex(']') + 1])
idx = [r for r in idx if r.get('p') != 'marketing']
idx.append({'t': TITEL, 'd': OMS, 'u': FN, 'c': 'Marketing', 'p': 'marketing'})
for it in ITEMS:
    idx.append({'t': f'Marketing – {it["titel"]}', 'd': it['kort'], 'u': f'{FN}#{it["slug"]}', 'c': 'Marketingmaterialen', 'p': 'marketing'})
open('assets/zoekindex.js', 'w', encoding='utf-8').write(
    'window.FR_INDEX=' + json.dumps(idx, ensure_ascii=False, separators=(',', ':')) + ';\n')
print(f'marketing: {len(ITEMS)} items, {len(geldig)} deelpagina\'s')
