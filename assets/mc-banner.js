/* FINrecht.nl – roulerende banner met aankomende NVHP-masterclasses (geen opslag, geen externe diensten) */
(function () {
  'use strict';
  var data = (window.FR_MC || []).filter(function (m) {
    var vandaag = new Date(); vandaag.setHours(0, 0, 0, 0);
    return new Date(m.d + 'T00:00:00') >= vandaag;
  });
  var vrij = data.filter(function (m) { return m.p > 0; });
  var lijst = (vrij.length ? vrij : data).slice(0, 12);
  var main = document.getElementById('inhoud');
  if (!lijst.length || !main) return;

  var DAG = ['zo', 'ma', 'di', 'wo', 'do', 'vr', 'za'];
  var MND = ['jan', 'feb', 'mrt', 'apr', 'mei', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var plek = function (p) { return p <= 0 ? 'Vol' : p <= 3 ? 'Nog ' + p + (p === 1 ? ' plek' : ' plekken') : p + ' plekken'; };

  var el = document.createElement('section');
  el.className = 'mc-banner';
  el.setAttribute('aria-roledescription', 'carrousel');
  el.setAttribute('aria-label', 'Aankomende masterclasses');
  el.innerHTML = '<div class="wrap mcb-in">' +
    '<a class="mcb-kop" href="masterclasses.html">Masterclasses</a>' +
    '<div class="mcb-vlak" aria-live="polite">' + lijst.map(function (m, i) {
      var d = new Date(m.d + 'T00:00:00');
      return '<div class="mcb-item' + (i ? '' : ' on') + '"' + (i ? ' hidden' : '') + '>' +
        '<span class="mcb-dat"><b>' + d.getDate() + '</b> ' + MND[d.getMonth()] + '</span>' +
        '<span class="mcb-txt"><a class="mcb-t" href="masterclasses.html#' + esc(m.a) + '">' + esc(m.t) + '</a>' +
        '<span class="mcb-m">' + DAG[d.getDay()] + ' ' + m.b + '–' + m.e + ' · ' + esc(m.l) + '</span></span>' +
        '<span class="mcb-p' + (m.p <= 3 ? ' bijna' : '') + '">' + plek(m.p) + '</span>' +
        '<a class="mcb-btn" href="' + esc(m.u) + '" target="_blank" rel="noopener">Inschrijven</a></div>';
    }).join('') + '</div>' +
    '<div class="mcb-nav"><button type="button" class="mcb-vorige" aria-label="Vorige masterclass">&#8249;</button>' +
    '<span class="mcb-tel">1/' + lijst.length + '</span>' +
    '<button type="button" class="mcb-volgende" aria-label="Volgende masterclass">&#8250;</button></div>' +
    '<a class="mcb-alle" href="masterclasses.html">Alle masterclasses &#8250;</a></div>';
  main.insertBefore(el, main.firstChild);

  var items = el.querySelectorAll('.mcb-item'), tel = el.querySelector('.mcb-tel'), i = 0, timer = null;
  function toon(n) {
    items[i].classList.remove('on'); items[i].hidden = true;
    i = (n + items.length) % items.length;
    items[i].hidden = false; void items[i].offsetWidth; items[i].classList.add('on');
    tel.textContent = (i + 1) + '/' + items.length;
  }
  var stil = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function start() { if (!stil && items.length > 1 && !timer) timer = setInterval(function () { toon(i + 1); }, 5000); }
  function stop() { clearInterval(timer); timer = null; }
  el.querySelector('.mcb-vorige').addEventListener('click', function () { stop(); toon(i - 1); start(); });
  el.querySelector('.mcb-volgende').addEventListener('click', function () { stop(); toon(i + 1); start(); });
  el.addEventListener('mouseenter', stop); el.addEventListener('mouseleave', start);
  el.addEventListener('focusin', stop); el.addEventListener('focusout', start);
  document.addEventListener('visibilitychange', function () { document.hidden ? stop() : start(); });
  start();
})();
