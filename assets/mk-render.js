/* FINrecht.nl – marketingafbeeldingen in NVHP-huisstijl (canvas).
   Gebruikt door marketing-materialen.html (live, met gegevens van de adviseur) en door
   tools/marketing_beelden.js (statische deelafbeeldingen zonder adviseur).
   MKRender.teken(canvas, item, profiel, formaat, beelden)
     item:    {titel, kicker, kort, soort}
     profiel: {n, k, t, e, w, r, logo} (mag leeg zijn)
     formaat: 'vierkant' (1080×1080) | 'story' (1080×1920) | 'liggend' (1200×630)
     beelden: {foto: Image, nvhp: Image, logo: Image|null}                                  */
(function () {
  var ROOD = '#b00038', ROOD_D = '#8a002c', NAVY = '#003078', NAVY_D = '#001f52', ROZE = '#fbe9ee', WIT = '#ffffff';
  var KOP = '"League Spartan", Arial, sans-serif', TXT = 'Ruda, Arial, sans-serif';
  var MATEN = { vierkant: [1080, 1080], story: [1080, 1920], liggend: [1200, 630] };

  function rr(c, x, y, w, h, r) {
    c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath();
  }
  function cover(c, img, x, y, w, h) {
    if (!img || !img.width) { c.fillStyle = NAVY; c.fillRect(x, y, w, h); return; }
    var s = Math.max(w / img.width, h / img.height), iw = img.width * s, ih = img.height * s;
    c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
    c.drawImage(img, x + (w - iw) / 2, y + (h - ih) * 0.3, iw, ih); c.restore();
  }
  function contain(c, img, x, y, w, h) {
    var nw = img.naturalWidth || img.width || 1, nh = img.naturalHeight || img.height || 1;
    var s = Math.min(w / nw, h / nh), iw = nw * s, ih = nh * s;
    c.drawImage(img, x + (w - iw) / 2, y + (h - ih) / 2, iw, ih); return [iw, ih];
  }
  function regels(c, tekst, max) {
    var w = String(tekst).split(/\s+/), r = [], cur = '';
    for (var i = 0; i < w.length; i++) {
      var t = cur ? cur + ' ' + w[i] : w[i];
      if (c.measureText(t).width > max && cur) { r.push(cur); cur = w[i]; } else cur = t;
    }
    if (cur) r.push(cur); return r;
  }
  // past tekst in maxRegels door het lettertype te verkleinen
  function passend(c, tekst, max, maxR, groot, klein, gewicht, font) {
    for (var g = groot; g >= klein; g -= 2) {
      c.font = gewicht + ' ' + g + 'px ' + font; var r = regels(c, tekst, max);
      if (r.length <= maxR) return { r: r, g: g };
    }
    c.font = gewicht + ' ' + klein + 'px ' + font; var r2 = regels(c, tekst, max);
    if (r2.length > maxR) { r2 = r2.slice(0, maxR); r2[maxR - 1] = r2[maxR - 1].replace(/\s*\S*$/, '') + '…'; }
    return { r: r2, g: klein };
  }
  // als passend(), maar ook binnen een maximale hoogte (regelafstand f)
  function inVak(c, tekst, max, maxR, hoogte, groot, klein, gewicht, font, f) {
    for (var g = groot; g >= klein; g -= 2) {
      c.font = gewicht + ' ' + g + 'px ' + font; var r = regels(c, tekst, max);
      if (r.length <= maxR && r.length * g * f <= hoogte) return { r: r, g: g };
    }
    return passend(c, tekst, max, Math.max(1, Math.floor(hoogte / (klein * f))), klein, klein, gewicht, font);
  }
  function hart(c, x, y, s, kleur) {
    c.save(); c.translate(x, y); c.scale(s / 32, s / 32); c.fillStyle = kleur; c.beginPath();
    c.moveTo(16, 29); c.bezierCurveTo(4, 20, 0, 13, 4, 7); c.bezierCurveTo(8, 1, 14, 3, 16, 8);
    c.bezierCurveTo(18, 3, 24, 1, 28, 7); c.bezierCurveTo(32, 13, 28, 20, 16, 29); c.fill(); c.restore();
  }
  // boog zoals in het NVHP-logo
  function boog(c, cx, cy, rx, ry, dik, kleur, van, tot) {
    c.save(); c.strokeStyle = kleur; c.lineWidth = dik; c.lineCap = 'round';
    c.beginPath(); c.ellipse(cx, cy, rx, ry, -0.06, van, tot); c.stroke(); c.restore();
  }
  function payoff(c, x, y, g, kleur, hartKleur) {
    c.font = '700 ' + g + 'px ' + KOP; c.fillStyle = kleur; c.textBaseline = 'alphabetic';
    var a = 'Voor een hypotheek die kl'; c.fillText(a, x, y);
    var w = c.measureText(a).width; hart(c, x + w + g * 0.04, y - g * 0.7, g * 0.66, hartKleur);
    c.fillText('pt', x + w + g * 0.74, y); return w + g * 0.74 + c.measureText('pt').width;
  }
  function pil(c, tekst, x, y, g, bg, fg) {
    c.font = '700 ' + g + 'px ' + TXT; var t = tekst.toUpperCase();
    c.save(); if (c.letterSpacing !== undefined) c.letterSpacing = (g * 0.12) + 'px';
    var w = c.measureText(t).width + g * 1.4, h = g * 2;
    rr(c, x, y, w, h, h / 2); c.fillStyle = bg; c.fill(); c.fillStyle = fg; c.textBaseline = 'middle';
    c.fillText(t, x + g * 0.7, y + h / 2 + 1); c.restore(); return h;
  }
  function badge(c, img, x, y, w) {
    var h = w * 0.68; c.save(); c.shadowColor = 'rgba(0,20,60,.28)'; c.shadowBlur = 24; c.shadowOffsetY = 6;
    rr(c, x, y, w, h, 22); c.fillStyle = WIT; c.fill(); c.restore();
    if (img && img.width) contain(c, img, x + 14, y + 10, w - 28, h - 20);
  }
  // onderbalk met gegevens van de adviseur (of NVHP-pay-off)
  function adviseur(c, p, b, x, y, w, h, schaal) {
    var logo = b.logo, pf = b.pf;
    var heeft = p && (p.n || p.k || logo || pf);
    c.fillStyle = WIT; c.fillRect(x, y, w, h);
    c.fillStyle = ROOD; c.fillRect(x, y, w, 6 * schaal);
    var pad = 44 * schaal, tx = x + pad;
    if (!heeft) {
      payoff(c, tx, y + h / 2 + 14 * schaal, 40 * schaal, NAVY, ROOD);
      c.font = '500 ' + (24 * schaal) + 'px ' + TXT; c.fillStyle = '#5b6573';
      c.fillText('Vraag je Erkend Hypothecair Planner', tx, y + h / 2 + 52 * schaal); return;
    }
    if (pf && pf.width) {
      var dm = h - 56 * schaal, cy = y + 6 * schaal + (h - 6 * schaal) / 2;
      c.save(); c.beginPath(); c.arc(tx + dm / 2, cy, dm / 2, 0, Math.PI * 2); c.closePath(); c.clip();
      c.drawImage(pf, tx, cy - dm / 2, dm, dm); c.restore();
      c.strokeStyle = ROOD; c.lineWidth = 4 * schaal; c.beginPath(); c.arc(tx + dm / 2, cy, dm / 2 + 2 * schaal, 0, Math.PI * 2); c.stroke();
      tx += dm + 26 * schaal;
    }
    if (logo && logo.width) {
      var lh = h - 50 * schaal, lw = Math.min(260 * schaal, lh * 2.6);
      var d = contain(c, logo, tx, y + 28 * schaal, lw, lh); tx += d[0] + 30 * schaal;
      c.fillStyle = '#d9dde3'; c.fillRect(tx - 15 * schaal, y + 34 * schaal, 2 * schaal, h - 60 * schaal);
    }
    var rest = x + w - pad - tx, ry = y + 26 * schaal;
    var r1 = p.n || p.k || '', r2 = p.n ? [p.r ? 'Erkend Hypothecair Planner' : 'Hypotheekadviseur', p.k].filter(Boolean).join(' · ') : '';
    var r3 = [p.t, p.w ? p.w.replace(/^https?:\/\//, '').replace(/\/$/, '') : '', !p.t ? p.e : ''].filter(Boolean).join('  ·  ');
    var f1 = passend(c, r1, rest, 1, 40 * schaal, 26 * schaal, '700', KOP);
    c.fillStyle = NAVY; c.textBaseline = 'top'; c.fillText(f1.r[0] || '', tx, ry); ry += f1.g * 1.15;
    if (r2) { var f2 = passend(c, r2, rest, 1, 26 * schaal, 18 * schaal, '700', TXT); c.fillStyle = ROOD; c.fillText(f2.r[0], tx, ry); ry += f2.g * 1.35; }
    if (r3) { var f3 = passend(c, r3, rest, 1, 24 * schaal, 16 * schaal, '500', TXT); c.fillStyle = '#4a5462'; c.fillText(f3.r[0], tx, ry); }
    c.textBaseline = 'alphabetic';
  }

  function vierkant(c, it, p, b) {
    var W = 1080, H = 1080, FH = (p && (p.n || p.k || b.logo || b.pf)) ? 190 : 170, fotoH = 560;
    c.fillStyle = WIT; c.fillRect(0, 0, W, H);
    cover(c, b.foto, 0, 0, W, fotoH + 60);
    var g = c.createLinearGradient(0, fotoH - 220, 0, fotoH + 60); g.addColorStop(0, 'rgba(0,31,82,0)'); g.addColorStop(1, 'rgba(0,31,82,.55)');
    c.fillStyle = g; c.fillRect(0, 0, W, fotoH + 60);
    // navy vlak met boog
    c.fillStyle = NAVY; c.beginPath(); c.moveTo(0, fotoH + 40); c.quadraticCurveTo(W / 2, fotoH - 70, W, fotoH + 10); c.lineTo(W, H); c.lineTo(0, H); c.fill();
    boog(c, W / 2 + 40, fotoH + 175, W * 0.66, 215, 20, ROOD, Math.PI * 1.06, Math.PI * 1.94);
    hart(c, W - 118, 52, 54, ROOD);
    badge(c, b.nvhp, 44, 40, 250);
    var y = fotoH + 70; pil(c, it.kicker, 70, y, 24, ROOD, WIT); y += 76;
    var t = inVak(c, it.titel, W - 140, 3, H - FH - 24 - y, 78, 44, '700', KOP, 1.06); c.fillStyle = WIT; c.textBaseline = 'top';
    t.r.forEach(function (r, i) { c.fillText(r, 70, y + i * t.g * 1.06); });
    y += t.r.length * t.g * 1.06 + 22;
    var ruimte = Math.floor((H - FH - 30 - y) / 44);
    if (ruimte >= 1) { var k = passend(c, it.kort, W - 140, Math.min(ruimte, 3), 32, 28, '500', TXT); c.fillStyle = '#cdd8ee';
      k.r.forEach(function (r, i) { c.fillText(r, 70, y + i * k.g * 1.38); }); }
    c.textBaseline = 'alphabetic';
    adviseur(c, p, b, 0, H - FH, W, FH, 1);
  }

  function story(c, it, p, b) {
    var W = 1080, H = 1920, FH = 250, fotoH = 820;
    c.fillStyle = NAVY; c.fillRect(0, 0, W, H);
    cover(c, b.foto, 0, 0, W, fotoH + 80);
    var g = c.createLinearGradient(0, 0, 0, 380); g.addColorStop(0, 'rgba(0,31,82,.45)'); g.addColorStop(1, 'rgba(0,31,82,0)');
    c.fillStyle = g; c.fillRect(0, 0, W, 380);
    c.fillStyle = NAVY; c.beginPath(); c.moveTo(0, fotoH + 60); c.quadraticCurveTo(W / 2, fotoH - 90, W, fotoH + 20); c.lineTo(W, H); c.lineTo(0, H); c.fill();
    boog(c, W / 2 + 40, fotoH + 205, W * 0.68, 240, 24, ROOD, Math.PI * 1.06, Math.PI * 1.94);
    badge(c, b.nvhp, 60, 110, 300); hart(c, W - 140, 130, 70, WIT);
    var y = fotoH + 110; pil(c, it.kicker, 80, y, 28, ROOD, WIT); y += 92;
    var t = inVak(c, it.titel, W - 160, 4, 440, 92, 56, '700', KOP, 1.05); c.fillStyle = WIT; c.textBaseline = 'top';
    t.r.forEach(function (r, i) { c.fillText(r, 80, y + i * t.g * 1.05); }); y += t.r.length * t.g * 1.05 + 36;
    var k = inVak(c, it.kort, W - 160, 5, H - FH - 130 - y, 38, 30, '500', TXT, 1.38); c.fillStyle = '#d6def0';
    k.r.forEach(function (r, i) { c.fillText(r, 80, y + i * k.g * 1.38); });
    c.textBaseline = 'alphabetic';
    payoff(c, 80, H - FH - 56, 40, WIT, '#ff5a78');
    adviseur(c, p, b, 0, H - FH, W, FH, 1.15);
  }

  function liggend(c, it, p, b) {
    var W = 1200, H = 630, FH = 150, fx = 560;
    c.fillStyle = NAVY; c.fillRect(0, 0, W, H);
    cover(c, b.foto, fx - 60, 0, W - fx + 60, H - FH);
    c.fillStyle = NAVY; c.beginPath(); c.moveTo(0, 0); c.lineTo(fx + 40, 0); c.quadraticCurveTo(fx - 90, (H - FH) / 2, fx + 40, H - FH); c.lineTo(0, H - FH); c.fill();
    c.save(); c.strokeStyle = ROOD; c.lineWidth = 14; c.lineCap = 'round'; c.beginPath(); c.moveTo(fx + 70, -10);
    c.quadraticCurveTo(fx - 60, (H - FH) / 2, fx + 70, H - FH + 10); c.stroke(); c.restore();
    badge(c, b.nvhp, W - 230, 24, 200);
    var y = 46; pil(c, it.kicker, 54, y, 18, ROOD, WIT); y += 62;
    var t = inVak(c, it.titel, fx - 110, 4, H - FH - 20 - y, 54, 32, '700', KOP, 1.06); c.fillStyle = WIT; c.textBaseline = 'top';
    t.r.forEach(function (r, i) { c.fillText(r, 54, y + i * t.g * 1.06); });
    adviseur(c, p, b, 0, H - FH, W, FH, 0.85);
  }

  window.MKRender = {
    MATEN: MATEN,
    teken: function (canvas, item, profiel, formaat, beelden) {
      var m = MATEN[formaat] || MATEN.vierkant; canvas.width = m[0]; canvas.height = m[1];
      var c = canvas.getContext('2d'); c.clearRect(0, 0, m[0], m[1]);
      (formaat === 'story' ? story : formaat === 'liggend' ? liggend : vierkant)(c, item, profiel || {}, beelden);
      return canvas;
    }
  };
})();
