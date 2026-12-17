// FINrecht.nl – statische deelafbeeldingen voor de marketingmaterialen (zonder adviseursgegevens).
// Tekent met assets/mk-render.js (hetzelfde ontwerp als de live pagina) per item uit marketing/items.json:
//   assets/img/marketing/<slug>.jpg     1080×1080 (voorbeeld op de pagina)
//   assets/img/marketing/og-<slug>.jpg  1200×630  (linkvoorbeeld deelpagina)
// Afbeeldingen worden alleen opnieuw gemaakt als renderer, foto of item is gewijzigd (of met --alles).
// Gebruik: node tools/marketing_beelden.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');

const R = path.resolve(__dirname, '..');
const UIT = path.join(R, 'assets/img/marketing');
const ALLES = process.argv.includes('--alles');
const HASHF = path.join(UIT, '.hashes.json');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.css': 'text/css', '.svg': 'image/svg+xml' };

(async () => {
  const items = JSON.parse(fs.readFileSync(path.join(R, 'marketing/items.json'), 'utf8')).items;
  const render = fs.readFileSync(path.join(R, 'assets/mk-render.js'));
  const oud = fs.existsSync(HASHF) ? JSON.parse(fs.readFileSync(HASHF, 'utf8')) : {};
  const nieuw = {};
  // kleine lokale server, zodat canvas niet 'tainted' raakt
  const srv = http.createServer((q, r) => {
    const f = path.join(R, decodeURIComponent(q.url.split('?')[0]));
    if (!f.startsWith(R) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const poort = srv.address().port;
  fs.writeFileSync(path.join(R, '.mk-tmp.html'), `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@500;700&family=Ruda:wght@500;700&display=swap" rel="stylesheet">
<script src="assets/mk-render.js"></script></head><body><p style="font-family:'League Spartan';font-weight:700">.</p><p style="font-family:Ruda">.</p></body></html>`);
  const b = await chromium.launch();
  const p = await b.newPage();
  let n = 0;
  try {
    await p.goto(`http://127.0.0.1:${poort}/.mk-tmp.html`, { waitUntil: 'networkidle' });
    await p.evaluate(() => Promise.all([document.fonts.load('700 60px "League Spartan"'), document.fonts.load('700 30px Ruda'), document.fonts.load('500 30px Ruda')]));
    for (const it of items) {
      const foto = `assets/img/marketing/foto/${it.slug}.jpg`;
      const h = crypto.createHash('md5').update(render).update(fs.readFileSync(path.join(R, foto))).update(JSON.stringify(it)).digest('hex');
      for (const [fmt, naam] of [['vierkant', `${it.slug}.jpg`], ['liggend', `og-${it.slug}.jpg`]]) {
        nieuw[naam] = h;
        const doel = path.join(UIT, naam);
        if (!ALLES && oud[naam] === h && fs.existsSync(doel)) continue;
        const data = await p.evaluate(async ([it, foto, fmt]) => {
          const L = (s) => new Promise((ok, nok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = nok; i.src = s; });
          const [f, nvhp] = await Promise.all([L(foto), L('assets/img/nvhp-logo.png')]);
          const c = document.createElement('canvas');
          MKRender.teken(c, it, {}, fmt, { foto: f, nvhp, logo: null });
          return c.toDataURL('image/jpeg', 0.86);
        }, [{ titel: it.titel, kicker: it.kicker, kort: it.kort, soort: it.soort }, foto, fmt]);
        fs.writeFileSync(doel, Buffer.from(data.split(',')[1], 'base64'));
        n++;
      }
    }
  } finally {
    await b.close(); srv.close(); fs.rmSync(path.join(R, '.mk-tmp.html'), { force: true });
  }
  for (const f of fs.readdirSync(UIT)) if (/\.(png|jpg)$/.test(f) && !nieuw[f]) fs.unlinkSync(path.join(UIT, f));
  fs.writeFileSync(HASHF, JSON.stringify(nieuw, null, 1) + '\n');
  console.log(`marketing-beelden: ${n} gemaakt, ${Object.keys(nieuw).length} totaal`);
})();
