// FINrecht.nl – deelafbeeldingen voor de marketingmaterialen (NVHP-stijl).
// Maakt per item in marketing/items.json:
//   assets/img/marketing/<slug>.png     1080×1080 (Instagram, WhatsApp, LinkedIn)
//   assets/img/marketing/og-<slug>.png  1200×630  (linkvoorbeeld deelpagina)
// Bestaande afbeeldingen worden overgeslagen (gebruik --alles om alles opnieuw te maken).
// Gebruik: node tools/marketing_beelden.js
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const R = path.resolve(__dirname, '..');
const UIT = path.join(R, 'assets/img/marketing');
const ALLES = process.argv.includes('--alles');
fs.mkdirSync(UIT, { recursive: true });
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const logo = 'data:image/png;base64,' + fs.readFileSync(path.join(R, 'assets/img/nvhp-logo.png')).toString('base64');
const FONT = '<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@500;700&family=Ruda:wght@500;700&display=swap" rel="stylesheet">';
const PAY = 'Voor een hypotheek die kl<span style="color:#e0405a">&#9829;</span>pt';

function vierkant({ kicker, titel, soort }) {
  const g = titel.length > 60 ? 64 : titel.length > 40 ? 74 : 86;
  const sub = soort === 'brochure' ? 'Gratis brochure · vraag je Hypothecair Planner' : 'Bespreek het met je Hypothecair Planner';
  return `<html><head>${FONT}</head><body style="margin:0;width:1080px;height:1080px;font-family:'League Spartan',sans-serif;overflow:hidden;position:relative;background:#234765">
<div style="position:absolute;left:0;right:0;top:0;height:300px;background:#fff;display:flex;align-items:center;justify-content:center">
  <img src="${logo}" style="height:250px;width:auto"></div>
<div style="position:absolute;left:84px;right:84px;top:360px;color:#fff">
  <div style="display:inline-block;background:#80c7a4;color:#234765;font:700 26px/1 Ruda,sans-serif;letter-spacing:2px;text-transform:uppercase;padding:12px 18px;border-radius:4px">${esc(kicker)}</div>
  <div style="font-size:${g}px;line-height:1.08;font-weight:700;margin-top:34px;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden">${esc(titel)}</div>
  <div style="font:500 30px Ruda,sans-serif;color:#cfe3d8;margin-top:30px">${sub}</div>
</div>
<div style="position:absolute;left:84px;bottom:58px;font:700 36px 'League Spartan',sans-serif;color:#fff">${PAY}</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:18px;background:#80c7a4"></div></body></html>`;
}

function breed({ kicker, titel }) {
  const g = titel.length > 60 ? 50 : 58;
  return `<html><head>${FONT}</head><body style="margin:0;width:1200px;height:630px;font-family:'League Spartan',sans-serif;overflow:hidden;position:relative;background:#234765">
<div style="position:absolute;left:0;top:0;bottom:0;width:400px;background:#fff;display:flex;align-items:center;justify-content:center">
  <img src="${logo}" style="width:340px;height:auto"></div>
<div style="position:absolute;left:460px;right:60px;top:90px;color:#fff">
  <div style="display:inline-block;background:#80c7a4;color:#234765;font:700 20px/1 Ruda,sans-serif;letter-spacing:2px;text-transform:uppercase;padding:10px 14px;border-radius:4px">${esc(kicker)}</div>
  <div style="font-size:${g}px;line-height:1.1;font-weight:700;margin-top:26px;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden">${esc(titel)}</div>
</div>
<div style="position:absolute;left:460px;bottom:44px;font:700 28px 'League Spartan',sans-serif;color:#fff">${PAY}</div>
<div style="position:absolute;left:400px;right:0;bottom:0;height:14px;background:#80c7a4"></div></body></html>`;
}

(async () => {
  const items = JSON.parse(fs.readFileSync(path.join(R, 'marketing/items.json'), 'utf8')).items;
  const b = await chromium.launch();
  const sq = await b.newPage({ viewport: { width: 1080, height: 1080 } });
  const og = await b.newPage({ viewport: { width: 1200, height: 630 } });
  let n = 0;
  const geldig = new Set();
  for (const it of items) {
    for (const [p, f, naam] of [[sq, vierkant, `${it.slug}.png`], [og, breed, `og-${it.slug}.png`]]) {
      geldig.add(naam);
      const doel = path.join(UIT, naam);
      if (!ALLES && fs.existsSync(doel)) continue;
      await p.setContent(f(it), { waitUntil: 'networkidle' });
      await p.screenshot({ path: doel, type: 'png' });
      n++;
    }
  }
  for (const f of fs.readdirSync(UIT)) if (!geldig.has(f)) fs.unlinkSync(path.join(UIT, f));
  await b.close();
  console.log(`marketing-beelden: ${n} gemaakt, ${geldig.size} totaal`);
})();
