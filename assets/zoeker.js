/* FINrecht.nl – directe zoeker over alle wetten en links (geen externe diensten, geen opslag) */
(function () {
  'use strict';
  var DATA = window.FR_INDEX || [];
  var form = document.getElementById('zoeker');
  var input = document.getElementById('zoeker-q');
  var box = document.getElementById('zoeker-res');
  var lijst = document.getElementById('zoek-lijst');      // alleen op de zoekpagina
  var status = document.getElementById('zoek-status');
  var head = document.querySelector('.site-head');
  if (!input) return;

  var norm = function (s) {
    return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  };
  var esc = function (s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  };
  DATA.forEach(function (r) { r._s = norm(r.t + ' ' + r.d + ' ' + r.c + ' ' + r.u); r._t = norm(r.t); });

  function zoek(q) {
    var woorden = norm(q).split(/\s+/).filter(Boolean);
    if (!woorden.length) return [];
    var res = [];
    DATA.forEach(function (r) {
      for (var i = 0; i < woorden.length; i++) if (r._s.indexOf(woorden[i]) < 0) return;
      var score = 0;
      woorden.forEach(function (w) {
        if (r._t.indexOf(w) === 0) score += 6;
        else if (r._t.indexOf(w) > -1) score += 3;
        if (norm(r.u).indexOf(w) > -1) score += 1;
      });
      res.push({ r: r, s: score });
    });
    res.sort(function (a, b) { return b.s - a.s || a.r.t.localeCompare(b.r.t, 'nl'); });
    return res.map(function (x) { return x.r; });
  }

  function markeer(tekst, q) {
    var n = norm(tekst);
    if (n.length !== tekst.length) return esc(tekst);
    var aan = new Array(tekst.length).fill(false);
    norm(q).split(/\s+/).filter(function (w) { return w.length > 1; }).forEach(function (w) {
      var i = n.indexOf(w);
      while (i > -1) { for (var k = i; k < i + w.length; k++) aan[k] = true; i = n.indexOf(w, i + w.length); }
    });
    var out = '', open = false;
    for (var j = 0; j < tekst.length; j++) {
      if (aan[j] && !open) { out += '<mark>'; open = true; }
      if (!aan[j] && open) { out += '</mark>'; open = false; }
      out += esc(tekst[j]);
    }
    return out + (open ? '</mark>' : '');
  }

  function kortUrl(u) {
    return u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
  }

  function item(r, q, tag) {
    var ext = /^https?:/.test(r.u);
    return '<' + tag + ' class="zr-item" role="option"><a href="' + esc(r.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' +
      '<span class="zr-t">' + markeer(r.t, q) + '</span>' +
      '<span class="zr-m">' + esc(r.c) + ' · <span class="zr-u">' + markeer(kortUrl(r.u), q) + '</span></span></a></' + tag + '>';
  }

  var actief = -1;
  function toonDropdown() {
    var q = input.value.trim();
    var res = zoek(q);
    actief = -1;
    if (!q) { box.hidden = true; input.setAttribute('aria-expanded', 'false'); return; }
    var html = res.slice(0, 8).map(function (r) { return item(r, q, 'div'); }).join('');
    if (!res.length) html = '<div class="zr-leeg">Geen links gevonden voor “' + esc(q) + '”. Druk op Enter om in de wetteksten te zoeken.</div>';
    html += '<a class="zr-alles" href="zoeken-in-alle-wetten.html?q=' + encodeURIComponent(q) + '">' +
      (res.length > 8 ? 'Toon alle ' + res.length + ' resultaten' : 'Zoek ook in de wetteksten') + ' &rarr;</a>';
    box.innerHTML = html;
    box.hidden = false;
    input.setAttribute('aria-expanded', 'true');
  }

  function toonLijst() {
    if (!lijst) return;
    var q = input.value.trim();
    var res = zoek(q);
    lijst.innerHTML = res.map(function (r) { return item(r, q, 'li'); }).join('');
    status.textContent = !q ? 'Typ bovenaan in het zoekveld om alle wetten, afkortingen en links te doorzoeken.'
      : res.length ? res.length + (res.length === 1 ? ' resultaat' : ' resultaten') + ' voor “' + q + '”'
      : 'Geen links gevonden voor “' + q + '”. Bekijk hieronder de resultaten uit de wetteksten.';
  }

  input.addEventListener('input', function () { lijst ? toonLijst() : toonDropdown(); });
  input.addEventListener('focus', function () { if (!lijst && input.value.trim()) toonDropdown(); });
  input.addEventListener('keydown', function (e) {
    if (lijst || box.hidden) return;
    var items = box.querySelectorAll('.zr-item a, .zr-alles');
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      actief = (actief + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
      items.forEach(function (a, i) { a.classList.toggle('on', i === actief); });
      items[actief].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && actief > -1) {
      e.preventDefault(); items[actief].click();
    } else if (e.key === 'Escape') {
      box.hidden = true; input.setAttribute('aria-expanded', 'false');
    }
  });
  document.addEventListener('click', function (e) {
    if (!form.contains(e.target)) { box.hidden = true; input.setAttribute('aria-expanded', 'false'); }
  });

  // Zoekpagina: vraag uit de URL overnemen
  if (lijst) {
    var q0 = new URLSearchParams(location.search).get('q');
    if (q0) input.value = q0;
    toonLijst();
  }

  // Sticky header compacter bij scrollen
  if (head) {
    var tik = false;
    window.addEventListener('scroll', function () {
      if (tik) return; tik = true;
      requestAnimationFrame(function () { head.classList.toggle('klein', window.scrollY > 60); tik = false; });
    }, { passive: true });
  }
})();
