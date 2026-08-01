/* One Earth — shared chrome (nav, footer) and the lazy corpus loader.
   Load order on every page:  data-core.js → site.js → the page's own script. */
window.OneEarth = (function () {
  'use strict';

  var PAGES = [
    ['index.html', 'timeline'],
    ['tellings.html', 'tellings'],
    ['values.html', 'values'],
    ['figures.html', 'figures'],
    ['atlas.html', 'atlas'],
    ['quiz.html', 'quiz'],
  ];

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  /* Language: ?lang= wins and is remembered; localStorage carries it across
     pages (nav links have no query string). Unknown codes fall back to en. */
  var LANGS = [['en', 'EN'], ['zh', '中文'], ['ja', '日本語'], ['fr', 'FR'], ['es', 'ES']];
  var LANG = (function () {
    var q = null;
    try { q = new URLSearchParams(location.search).get('lang'); } catch (e) {}
    if (q) { try { localStorage.setItem('oe-lang', q); } catch (e) {} }
    var l = q || (function () { try { return localStorage.getItem('oe-lang'); } catch (e) { return null; } })();
    return LANGS.some(function (p) { return p[0] === l; }) ? l : 'en';
  })();

  /* Patch the translation overlay over the corpus in place. Fields the
     overlay lacks keep their English text — never a blank. */
  function applyOverlay(d, ov) {
    if (!ov) return d;
    var ev = ov.events || {};
    (d.events || []).forEach(function (e) {
      var t = ev[e.id];
      if (!t) return;
      if (t.title && e.title) e.title.en = t.title;
      if (t.date && e.date) e.date.display = t.date;
      if (t.loc) e.location = t.loc;
      if (t.act) e.actors = t.act;
      if (t.sum) e.summary_as_taught = t.sum;
      if (t.fra) e.framing_notes = t.fra;
      if (t.q) { if (!e.quote) e.quote = {}; e.quote.translation_en = t.q; }
    });
    var st = ov.stance || {};
    if (d.mined && d.mined.stance) {
      Object.keys(st).forEach(function (k) {
        if (d.mined.stance[k]) d.mined.stance[k].a = st[k];
      });
    }
    var al = ov.align || {};
    (d.alignKeys || []).forEach(function (k) {
      var t = al[k.key];
      if (t) { if (t.title) k.title = t.title; if (t.note) k.note = t.note; }
    });
    var vocab = ov.vocab || {};
    var cn = vocab.countries || {};
    (d.countries || []).forEach(function (c) { if (cn[c.code]) c.name = cn[c.code]; });
    var vd = vocab.values || {};
    if (d.mined && d.mined.values) {
      Object.keys(vd).forEach(function (k) {
        if (d.mined.values[k]) d.mined.values[k].def = vd[k];
      });
    }
    return d;
  }

  /* Display-layer lifts for lane colors that fall below 3:1 contrast on the
     dark surface (same hue, raised lightness). One shared definition — applied
     to every countries[] the pages see, so all six pages stay consistent. */
  var LANE_COLOR_LIFT = { US: '#5b7ca3', RU: '#a34e60' };
  function liftLaneColors(d) {
    if (d && d.countries) {
      d.countries.forEach(function (c) {
        if (LANE_COLOR_LIFT[c.code]) c.color = LANE_COLOR_LIFT[c.code];
      });
    }
    return d;
  }
  liftLaneColors(window.WORLD_CORE);
  liftLaneColors(window.WORLD);

  /* Render the shared nav into #sitenav and footer into #sitefoot. */
  function chrome(current, footLine) {
    var nav = document.getElementById('sitenav');
    if (nav) {
      nav.innerHTML = '<div class="sn-in">' +
        '<a class="sn-brand" href="index.html">One <span class="accent">Earth</span></a>' +
        '<nav class="sn-links" aria-label="Site">' +
        PAGES.map(function (p) {
          var cur = p[1] === current ? ' aria-current="page"' : '';
          return '<a class="sn-link" href="' + p[0] + '"' + cur + '>' + p[1] + '</a>';
        }).join('') +
        '</nav>' +
        '<nav class="sn-langs" aria-label="Language">' +
        LANGS.map(function (p) {
          var cur = p[0] === LANG ? ' aria-current="true"' : '';
          return '<a class="sn-lang" href="#" data-lang="' + p[0] + '"' + cur + '>' + p[1] + '</a>';
        }).join('') +
        '</nav></div>';
      nav.addEventListener('click', function (ev) {
        var a = ev.target.closest ? ev.target.closest('.sn-lang') : null;
        if (!a) return;
        ev.preventDefault();
        var code = a.getAttribute('data-lang');
        if (code === LANG) return;
        try { localStorage.setItem('oe-lang', code); } catch (e) {}
        var u = new URL(location.href);
        u.searchParams.set('lang', code);
        location.href = u.href;
      });
    }
    var foot = document.getElementById('sitefoot');
    if (foot) {
      foot.innerHTML = '<div class="sf-mark">No one country · One earth</div>' +
        (footLine ? '<div class="sf-line">' + footLine + '</div>' : '');
    }
  }

  /* The corpus, fetched once. Resolves to the same object data.js would set. */
  var worldPromise = null;
  function loadWorld() {
    if (window.WORLD) return Promise.resolve(window.WORLD);
    if (!worldPromise) {
      var corpus = fetch('data.json').then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status + ' for data.json');
        return r.json();
      });
      /* The overlay is best-effort: if it fails, the page still opens in
         English rather than not at all. */
      var overlay = LANG === 'en' ? Promise.resolve(null) :
        fetch('i18n/' + LANG + '.json')
          .then(function (r) { return r.ok ? r.json() : null; })
          .catch(function () { return null; });
      worldPromise = Promise.all([corpus, overlay]).then(function (pair) {
        var d = applyOverlay(pair[0], pair[1]);
        window.WORLD = liftLaneColors(d);
        return d;
      });
    }
    return worldPromise;
  }

  /* Show a loading state inside `host`, fetch the corpus, hand it to `init`.
     On failure: a human message and a retry button — never a blank page. */
  function boot(host, init) {
    if (typeof host === 'string') host = document.querySelector(host);
    var C = window.WORLD_CORE;
    var wait = document.createElement('div');
    wait.className = 'data-wait';
    wait.setAttribute('role', 'status');
    wait.innerHTML =
      '<div class="dw-dots"><span class="dw-dot"></span><span class="dw-dot"></span><span class="dw-dot"></span></div>' +
      '<div class="dw-msg">Opening the textbooks — ' +
      (C ? C.counts.events.toLocaleString('en-US') + ' events from ' + C.counts.countries + ' countries' : 'the whole corpus') +
      ' on their way…</div>';
    if (host) host.appendChild(wait);
    return loadWorld()
      .then(function (D) { wait.remove(); return init(D); })
      .catch(function (err) {
        console.warn('One Earth: the corpus failed to load —', err);
        wait.className = 'data-err';
        wait.innerHTML =
          '<div class="de-title">The books did not arrive.</div>' +
          '<div>The corpus (data.json) could not be loaded — most likely a connection hiccup or an interrupted download.</div>' +
          '<button class="de-retry" type="button">try again</button>';
        var btn = wait.querySelector('.de-retry');
        if (btn) btn.addEventListener('click', function () { location.reload(); });
      });
  }

  return { chrome: chrome, loadWorld: loadWorld, boot: boot, esc: esc };
})();
