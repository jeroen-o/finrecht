// FINrecht.nl – deelafbeeldingen (1200×630) voor LinkedIn, Facebook en WhatsApp.
// Maakt assets/img/og/nieuws-<slug>.png per artikel en nvhp-nieuws.png voor het overzicht.
// Bestaande afbeeldingen worden overgeslagen (gebruik --alles om alles opnieuw te maken).
// Gebruik: node tools/og_beelden.js   (daarna python3 tools/seo.py)
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const R = path.resolve(__dirname, '..');
const UIT = path.join(R, 'assets/img/og');
const ALLES = process.argv.includes('--alles');
fs.mkdirSync(UIT, { recursive: true });

const MAANDEN = ['januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'];
const datumNl = (d) => { const [j, m, dg] = d.split('-').map(Number); return `${dg} ${MAANDEN[m - 1]} ${j}`; };
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const svg = fs.readFileSync(path.join(R, 'assets/img/finrecht-icoon.svg'), 'utf8').replace('<svg', '<svg width="64" height="64"');

function html({ kicker, titel, sub }) {
  const grootte = titel.length > 95 ? 46 : titel.length > 70 ? 52 : 60;
  return `<html><head><link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@500;700&family=Ruda:wght@500;700&display=swap" rel="stylesheet"></head>
<body style="margin:0;width:1200px;height:630px;background:#234765;color:#fff;font-family:'League Spartan',sans-serif;position:relative;overflow:hidden">
<div style="position:absolute;left:80px;top:64px;display:flex;align-items:center;gap:18px">
  <div style="width:84px;height:84px;background:#fff;border-radius:16px;display:flex;align-items:center;justify-content:center">${svg}</div>
  <div style="font-size:44px;font-weight:700">FIN<span style="color:#80c7a4">recht</span><span style="font-size:28px;color:#d9a531">.nl</span></div>
</div>
<div style="position:absolute;left:80px;right:80px;top:190px">
  <div style="display:inline-block;background:#80c7a4;color:#234765;font:700 22px/1 Ruda,sans-serif;letter-spacing:2px;text-transform:uppercase;padding:10px 16px;border-radius:4px">${esc(kicker)}</div>
  <div style="font-size:${grootte}px;line-height:1.12;font-weight:700;margin-top:26px;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden">${esc(titel)}</div>
</div>
<div style="position:absolute;left:80px;bottom:46px;font:500 24px Ruda,sans-serif;color:#cfe3d8">${esc(sub)}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:14px;background:#80c7a4"></div>
</body></html>`;
}

(async () => {
  const data = JSON.parse(fs.readFileSync(path.join(R, 'nieuws/artikelen.json'), 'utf8')).artikelen;
  const taken = data.map((a) => ({
    bestand: `nieuws-${a.slug}.png`,
    kicker: `NVHP Nieuws · ${a.categorie}`,
    titel: a.titel,
    sub: `${datumNl(a.datum)} · finrecht.nl`,
  }));
  const laatste = data.map((a) => a.editie).sort().pop();
  taken.push({ bestand: 'nvhp-nieuws.png', kicker: 'NVHP Nieuws', titel: 'Actueel nieuws voor de Hypothecair Planner',
    sub: `Editie ${datumNl(laatste)} · ${data.length} berichten · finrecht.nl`, altijd: true });
  taken.push({ bestand: 'normen-2027.png', kicker: 'Normen 2026 en 2027', titel: 'Normen-overzicht voor de Hypothecair Planner',
    sub: 'Leennormen · NHG · eigen woning · box 3 · schenken · finrecht.nl' });
  taken.push({ bestand: 'kifid-uitspraken.png', kicker: 'Kifid-uitspraken', titel: 'Wat leert de hypotheekadviseur van Kifid?',
    sub: 'Uitspraken met duiding · finrecht.nl' });
  taken.push({ bestand: 'marketing-materialen.png', kicker: 'Marketingmaterialen', titel: 'Deel de NVHP-brochures met je klanten',
    sub: 'E-mail · WhatsApp · LinkedIn · Facebook · Instagram · finrecht.nl' });
  taken.push({ bestand: 'opleiding-hypothecair-planner.png', kicker: 'Opleiding hypotheekadviseur', titel: 'Word Erkend Hypothecair Planner',
    sub: 'Leergang · examen · kosten · opleidingsinstituten · finrecht.nl' });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  let n = 0;
  for (const t of taken) {
    const doel = path.join(UIT, t.bestand);
    if (!ALLES && !t.altijd && fs.existsSync(doel)) continue;
    await p.setContent(html(t), { waitUntil: 'networkidle' });
    await p.screenshot({ path: doel, type: 'png' });
    n++;
  }
  // opruimen: afbeeldingen van verwijderde artikelen
  const geldig = new Set(taken.map((t) => t.bestand));
  for (const f of fs.readdirSync(UIT)) if (f.startsWith('nieuws-') && !geldig.has(f)) fs.unlinkSync(path.join(UIT, f));
  await b.close();
  console.log(`og-beelden: ${n} gemaakt, ${taken.length} totaal`);
})();
