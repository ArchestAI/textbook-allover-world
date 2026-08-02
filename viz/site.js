/* One Earth — shared chrome (nav, footer), the lazy corpus loader, and the
   language layer. Load order on every page:
     data-core.js → site.js → [i18n/ui-<lang>.js, injected below] → page script.
   The UI bundle is tiny and same-origin, injected with document.write so it
   blocks like any classic script: by the time a page's own script runs, every
   OneEarth.t() call already answers in the viewer's language — no flash of
   English, and English viewers load nothing extra. */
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
  try { document.documentElement.lang = LANG === 'zh' ? 'zh-Hans' : LANG; } catch (e) {}
  var LOCALE = { en: 'en-US', zh: 'zh-CN', ja: 'ja-JP', fr: 'fr-FR', es: 'es-ES' }[LANG];

  /* The UI bundle executes after this file, so OE_I18N is read lazily. */
  if (LANG !== 'en') {
    document.write('<script src="i18n/ui-' + LANG + '.js"><\/script>');
  }
  function I() { return window.OE_I18N || null; }

  /* t('English string', {n: '5'}) — the English text is the key and the
     fallback, so an unknown key (or a missing bundle) degrades to English. */
  function t(key, vars) {
    var u = I();
    var s = (u && u.ui && u.ui[key]) || key;
    if (vars) for (var k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
  }
  function nf(n) { return Number(n).toLocaleString(LOCALE); }
  function pick(map, slug, fallback) {
    var u = I();
    return (u && u[map] && u[map][slug]) || fallback;
  }
  function themeName(s) { return pick('themes', s, String(s).replace(/-/g, ' ')); }
  function subjectName(s) { return pick('subjects', s, String(s).replace(/-/g, ' ')); }
  function valueName(s) { return pick('values', s, s); }
  function kindName(s) { return pick('kinds', s, s); }
  function placeKindName(s) { return pick('placeKinds', s, s); }

  /* Years, in each language's own idiom (the corpus supplies translated
     display dates; this is for computed years — ticks, ranges, fallbacks). */
  function fmtYear(y) {
    var a = Math.abs(y);
    if (LANG === 'zh' || LANG === 'ja') {
      if (y <= -20000) {
        var w = a / 1e4;
        return nf(w >= 100 ? Math.round(w) : Math.round(w * 10) / 10) + '万年前';
      }
      if (y < 0) return (LANG === 'zh' ? '公元前' : '紀元前') + a;
      return '' + Math.round(y);
    }
    if (LANG === 'fr' || LANG === 'es') {
      var M = LANG === 'fr' ? [' M d’années', 'il y a '] : [' M de años', 'hace '];
      if (y <= -1000000)
        return M[1] + (a / 1e6).toFixed(a % 1e6 ? 1 : 0).replace(/\.0$/, '').replace('.', ',') + M[0];
      if (y <= -20000) return M[1] + nf(Math.round(a / 1000) * 1000) + (LANG === 'fr' ? ' ans' : ' años');
      if (y < 0) return nf(a) + (LANG === 'fr' ? ' av. J.-C.' : ' a. C.');
      return '' + Math.round(y);
    }
    if (y <= -1000000) return (a / 1e6).toFixed(a % 1e6 ? 1 : 0).replace(/\.0$/, '') + 'M yrs ago';
    if (y <= -20000) return Math.round(a / 1000) + 'k yrs ago';
    if (y < 0) return a.toLocaleString('en-US') + ' BCE';
    return '' + Math.round(y);
  }

  /* Patch the language over the first-paint core (lane names, the featured
     duet) — idempotent, run before anything renders from WORLD_CORE. Every
     word comes from the same pipeline translations the big overlay carries. */
  var uiApplied = false;
  function applyUI() {
    if (uiApplied) return;
    uiApplied = true;
    var u = I(), C = window.WORLD_CORE;
    if (!u || !C) return;
    if (u.countries && C.countries) {
      C.countries.forEach(function (c) { if (u.countries[c.code]) c.name = u.countries[c.code]; });
    }
    var F = (u.featured || {});
    (C.featured || []).forEach(function (f) {
      var k = (F.keys || {})[f.key];
      if (k) {
        if (k.lede) f.lede = k.lede;
        if (k.title) f.title = k.title;
        if (k.note) f.note = k.note;
      }
      [f.a, f.b].forEach(function (e) {
        var tr = (F.events || {})[e.id];
        if (!tr) return;
        if (tr.title && e.title) e.title.en = tr.title;
        if (tr.date && e.date) e.date.display = tr.date;
        if (tr.q && e.quote) e.quote.translation_en = tr.q;
      });
    });
  }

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
    applyUI();
    var nav = document.getElementById('sitenav');
    if (nav) {
      nav.innerHTML = '<div class="sn-in">' +
        '<a class="sn-brand" href="index.html">One <span class="accent">Earth</span></a>' +
        '<nav class="sn-links" aria-label="Site">' +
        PAGES.map(function (p) {
          var cur = p[1] === current ? ' aria-current="page"' : '';
          return '<a class="sn-link" href="' + p[0] + '"' + cur + '>' + esc(t(p[1])) + '</a>';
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
      foot.innerHTML = '<div class="sf-mark">' + esc(t('No one country · One earth')) + '</div>' +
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
    applyUI();
    if (typeof host === 'string') host = document.querySelector(host);
    var C = window.WORLD_CORE;
    var wait = document.createElement('div');
    wait.className = 'data-wait';
    wait.setAttribute('role', 'status');
    wait.innerHTML =
      '<div class="dw-dots"><span class="dw-dot"></span><span class="dw-dot"></span><span class="dw-dot"></span></div>' +
      '<div class="dw-msg">' +
      esc(C ? t('Opening the textbooks — {n} events from {c} countries on their way…',
                { n: nf(C.counts.events), c: nf(C.counts.countries) })
            : t('Opening the textbooks — the whole corpus on its way…')) +
      '</div>';
    if (host) host.appendChild(wait);
    return loadWorld()
      .then(function (D) { wait.remove(); return init(D); })
      .catch(function (err) {
        console.warn('One Earth: the corpus failed to load —', err);
        wait.className = 'data-err';
        wait.innerHTML =
          '<div class="de-title">' + esc(t('The books did not arrive.')) + '</div>' +
          '<div>' + esc(t('The corpus (data.json) could not be loaded — most likely a connection hiccup or an interrupted download.')) + '</div>' +
          '<button class="de-retry" type="button">' + esc(t('try again')) + '</button>';
        var btn = wait.querySelector('.de-retry');
        if (btn) btn.addEventListener('click', function () { location.reload(); });
      });
  }

  return {
    chrome: chrome, loadWorld: loadWorld, boot: boot, esc: esc,
    t: t, nf: nf, fmtYear: fmtYear, lang: LANG,
    themeName: themeName, subjectName: subjectName, valueName: valueName,
    kindName: kindName, placeKindName: placeKindName,
  };
})();
