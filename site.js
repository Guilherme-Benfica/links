/* Comportamento das páginas: abas por provedor, botões PT / EN de cada curso e aviso de idioma. */
'use strict';
(function () {
  // Abas por provedor (AWS, Azure...). Sem JavaScript, todos os provedores aparecem um embaixo do outro.
  var list = document.querySelector('.ptabs');
  if (!list) return;
  var tabs = [].slice.call(list.querySelectorAll('[role="tab"]'));
  var panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
  function select(i, focus) {
    tabs.forEach(function (t, j) {
      var on = i === j;
      t.setAttribute('aria-selected', on ? 'true' : 'false');
      t.tabIndex = on ? 0 : -1;
      panels[j].hidden = !on;
    });
    if (focus) tabs[i].focus();
  }
  function fromHash() {
    var id = (location.hash || '').slice(1);
    for (var i = 0; i < tabs.length; i++) if (tabs[i].getAttribute('aria-controls') === id) return i;
    return -1;
  }
  list.hidden = false;
  var start = fromHash();
  select(start < 0 ? 0 : start, false);
  if (start > 0) document.getElementById('simulados').scrollIntoView();
  tabs.forEach(function (t, i) {
    t.addEventListener('click', function () {
      select(i, false);
      try { history.replaceState(null, '', '#' + t.getAttribute('aria-controls')); } catch (e) {}
    });
    t.addEventListener('keydown', function (ev) {
      var n = tabs.length, j;
      if (ev.key === 'ArrowRight') j = (i + 1) % n;
      else if (ev.key === 'ArrowLeft') j = (i - 1 + n) % n;
      else if (ev.key === 'Home') j = 0;
      else if (ev.key === 'End') j = n - 1;
      else return;
      ev.preventDefault();
      select(j, true);
    });
  });
  window.addEventListener('hashchange', function () {
    var i = fromHash();
    if (i >= 0) { select(i, false); document.getElementById('simulados').scrollIntoView(); }
  });
})();
(function () {
  document.querySelectorAll('.card').forEach(function (card) {
    var group = card.querySelector('.clang'), link = card.querySelector('h4 a'),
        img = card.querySelector('.card-media img'), label = card.querySelector('.btn-label');
    if (!group) return;  // curso que existe em um idioma só: não tem botão PT / EN
    group.hidden = false;
    group.querySelectorAll('button').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var l = btn.getAttribute('data-set');
        group.querySelectorAll('button').forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        link.href = card.getAttribute('data-href-' + l);
        link.setAttribute('aria-label', card.getAttribute('data-aria-' + l));
        img.src = card.getAttribute('data-img-' + l);
        label.textContent = card.getAttribute('data-btn-' + l);
      });
    });
  });
})();
(function () {
  // Carrossel de artigos: as setas rolam uma "página" de cards; sem JavaScript, a lista continua rolando para o lado.
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('.car-nav').forEach(function (nav) {
    var track = document.getElementById(nav.getAttribute('data-target'));
    if (!track) return;
    var prev = nav.querySelector('[data-dir="-1"]'), next = nav.querySelector('[data-dir="1"]');
    function step() {
      var first = track.querySelector('li');
      if (!first) return track.clientWidth;
      var gap = parseFloat(getComputedStyle(first.parentElement).columnGap) || 0;
      var card = first.getBoundingClientRect().width + gap;
      return Math.max(1, Math.floor((track.clientWidth + gap) / card)) * card;
    }
    function update() {
      var max = track.scrollWidth - track.clientWidth;
      nav.hidden = max <= 2;
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= max - 2;
    }
    [prev, next].forEach(function (b) {
      b.addEventListener('click', function () {
        track.scrollBy({ left: Number(b.getAttribute('data-dir')) * step(), behavior: reduce ? 'auto' : 'smooth' });
      });
    });
    track.addEventListener('scroll', function () { window.requestAnimationFrame(update); }, { passive: true });
    window.addEventListener('resize', update);
    update();
  });
})();
(function () {
  var hint = document.getElementById('hint'), key = 'links-hint-closed';
  if (!hint) return;
  var pageLang = hint.getAttribute('data-lang');
  var nav = (navigator.languages && navigator.languages[0]) || navigator.language || '';
  var wantsPt = /^pt/i.test(nav);
  var closed = false;
  try { closed = localStorage.getItem(key) === '1'; } catch (e) {}
  if (!closed && ((pageLang === 'pt' && nav && !wantsPt) || (pageLang === 'en' && wantsPt))) hint.hidden = false;
  document.getElementById('hint-close').addEventListener('click', function () {
    hint.hidden = true;
    try { localStorage.setItem(key, '1'); } catch (e) {}
  });
})();
(function () {
  var y = String(new Date().getFullYear());
  document.querySelectorAll('[data-year]').forEach(function (el) { el.textContent = y; });
})();
(function () {
  /* some o botão dourado assim que a aula começa a tocar */
  document.querySelectorAll('.vid-media.has-video').forEach(function (box) {
    var v = box.querySelector('video'), btn = box.querySelector('.vid-play');
    if (!v) return;
    v.controls = false;   /* capa limpa; os controles voltam quando a aula começa (sem JavaScript eles ficam sempre) */
    v.addEventListener('play', function () { box.classList.add('is-playing'); v.controls = true; });
    if (btn) btn.addEventListener('click', function () { var r = v.play(); if (r && r.catch) r.catch(function () {}); });
  });
})();
