/* FINrecht.nl – zoekbalk over alle wetten en links (geen opslag, geen externe diensten nodig) */
(function () {
  'use strict';
  var DATA = window.FR_INDEX || [];
  var form = document.getElementById('zoeker');
  var input = document.getElementById('zoeker-q');
  var box = document.getElementById('zoeker-res');
  if (!input) return;
  if (window.matchMedia && matchMedia('(max-width: 600px)').matches) input.placeholder = 'Zoek wet, afkorting, masterclass…';

  var norm = function (s) {
    return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
  };
  var esc = function (s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; });
  };
  var prep = function (r) { r._s = norm(r.t + ' ' + r.d + ' ' + r.c + ' ' + r.u + ' ' + (r.k || '')); r._t = norm(r.t); };
  DATA.forEach(prep);

  // Syllabus-index (groot) pas laden bij eerste gebruik van de zoekbalk
  var SRC = (document.currentScript && document.currentScript.src) || '';
  var sylStatus = 0;
  function laadSyllabus() {
    if (sylStatus) return;
    sylStatus = 1;
    var sc = document.createElement('script');
    sc.src = SRC.replace(/zoeker\.js/, 'zoekindex-syllabus.js') || 'assets/zoekindex-syllabus.js';
    sc.async = true;
    sc.onload = function () {
      sylStatus = 2;
      (window.FR_SYL || []).forEach(function (r) { prep(r); DATA.push(r); });
      if (input.value.trim()) toon();
    };
    sc.onerror = function () { sylStatus = 3; };
    document.head.appendChild(sc);
  }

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

  var kortUrl = function (u) { return u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, ''); };

  function item(r, q) {
    var ext = /^https?:/.test(r.u);
    return '<div class="zr-item" role="option"><a href="' + esc(r.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' +
      '<span class="zr-t">' + markeer(r.t, q) + '</span>' +
      '<span class="zr-m">' + esc(r.c) + ' · <span class="zr-u">' + markeer(kortUrl(r.u), q) + '</span></span></a></div>';
  }

  var actief = -1;
  function sluit() { box.hidden = true; input.setAttribute('aria-expanded', 'false'); }
  function toon() {
    var q = input.value.trim();
    actief = -1;
    if (!q) { sluit(); return; }
    var res = zoek(q);
    var html = '<div class="zr-kop">' + (res.length ? res.length + (res.length === 1 ? ' resultaat' : ' resultaten') : 'Geen links gevonden') +
      ' voor “' + esc(q) + '”' + (sylStatus === 1 ? ' · syllabus wordt geladen…' : '') + '</div>';
    html += res.slice(0, 60).map(function (r) { return item(r, q); }).join('');
    html += '<a class="zr-alles" target="_blank" rel="noopener" href="https://www.google.com/search?q=' +
      encodeURIComponent('site:wetten.overheid.nl ' + q) + '">Zoek “' + esc(q) + '” in de volledige wetteksten op wetten.overheid.nl &rarr;</a>';
    box.innerHTML = html;
    box.hidden = false;
    input.setAttribute('aria-expanded', 'true');
  }

  input.addEventListener('input', function () { laadSyllabus(); toon(); });
  input.addEventListener('pointerenter', laadSyllabus);
  input.addEventListener('focus', function () { laadSyllabus(); if (input.value.trim()) toon(); });
  input.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    var items = box.querySelectorAll('.zr-item a, .zr-alles');
    if (!items.length) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      actief = (actief + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length;
      items.forEach(function (a, i) { a.classList.toggle('on', i === actief); });
      items[actief].scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter') {
      e.preventDefault(); items[actief > -1 ? actief : 0].click();
    } else if (e.key === 'Escape') {
      sluit(); input.blur();
    }
  });
  document.addEventListener('click', function (e) { if (!form.contains(e.target)) sluit(); });

  // Oude links met ?q= ondersteunen
  var q0 = new URLSearchParams(location.search).get('q');
  if (q0) { input.value = q0; laadSyllabus(); toon(); input.focus(); }

})();
