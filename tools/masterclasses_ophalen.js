// FINrecht.nl – haalt masterclasses + geplande data op van mc.hypothecairplanner.nl
// Gebruik: node tools/masterclasses_ophalen.js   (schrijft masterclasses/data.json)
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const BASE = 'https://mc.hypothecairplanner.nl/';
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1400, height: 1000 } });
  await p.goto(BASE, { waitUntil: 'networkidle', timeout: 90000 });
  const cursussen = await p.$$eval('a[href*="/cursus-nvhp/"]', as => {
    const seen = new Set(); const out = [];
    for (const a of as) {
      if (seen.has(a.href)) continue; seen.add(a.href);
      const cells = a.innerText.split(/\t|\n/).map(s => s.trim()).filter(Boolean);
      out.push({ url: a.href, titel: cells[0], pe: cells[1] || '', prijs: cells[2] || '', seh: cells[3] || '' });
    }
    return out;
  });
  for (const c of cursussen) {
    try {
      await p.goto(c.url, { waitUntil: 'networkidle', timeout: 90000 });
      const d = await p.evaluate(() => {
        const txt = document.body.innerText;
        const i = txt.indexOf('Docent');
        const j = txt.indexOf('Geplande data');
        const kop = document.querySelector('h1');
        // omschrijving: tekst tussen titel en "Docent"
        let start = kop ? txt.indexOf(kop.innerText.trim(), txt.indexOf(kop.innerText.trim()) + 1) : 0;
        if (start < 0) start = 0;
        const oms = txt.slice(start, i > 0 ? i : j).trim();
        const docent = i > 0 ? txt.slice(i + 6, j > 0 ? j : undefined).trim() : '';
        const imgs = [...document.images].filter(im => im.naturalWidth > 60 && !/themes|KPHeader|logo/i.test(im.src))
          .map(im => ({ src: im.src, alt: im.alt, w: im.naturalWidth, h: im.naturalHeight }));
        const rijen = [];
        const m = txt.slice(j).matchAll(/(\d{2}-\d{2}-\d{4})\s+(\d{2}:\d{2})\s+(\d{2}:\d{2})\s+([^\n]+)\s+([^\n]+)\s+([^\n]+)\s+(\d+)\s+(€\s?[\d.,]+)/g);
        for (const r of m) rijen.push({ datum: r[1], begin: r[2], eind: r[3], docent: r[5].trim(), locatie: r[6].trim(), plaatsen: +r[7], prijs: r[8] });
        return { oms, docent, imgs, rijen };
      });
      Object.assign(c, d);
    } catch (e) { c.fout = String(e).slice(0, 200); }
  }
  // foto's downloaden
  fs.mkdirSync(path.join(ROOT, 'assets/img/trainers'), { recursive: true });
  for (const c of cursussen) {
    c.foto = '';
    const im = (c.imgs || [])[0];
    if (!im) continue;
    const slug = c.url.split('/').pop();
    try {
      const r = await p.request.get(im.src);
      if (r.ok()) {
        const ext = (r.headers()['content-type'] || '').includes('png') ? 'png' : 'jpg';
        const f = `assets/img/trainers/${slug}.${ext}`;
        fs.writeFileSync(path.join(ROOT, f), await r.body());
        c.foto = f;
      }
    } catch (e) {}
  }
  if (!cursussen.length) { console.error('Geen cursussen opgehaald – data.json niet overschreven'); await b.close(); process.exit(1); }
  fs.writeFileSync(path.join(ROOT, 'masterclasses/data.json'),
    JSON.stringify({ opgehaald: new Date().toISOString(), bron: BASE, cursussen }, null, 1));
  console.log(cursussen.length, 'cursussen,', cursussen.reduce((n, c) => n + (c.rijen || []).length, 0), 'data,',
    cursussen.filter(c => c.foto).length, 'foto\'s');
  await b.close();
})();
