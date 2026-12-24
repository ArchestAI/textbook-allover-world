/* One Earth — shared chrome (nav, footer), the lazy corpus loader, and the
   language layer. Load order on every page:
     data-core.js → site.js → [i18n/ui-<lang>.js, injected below] → page script.
   The UI bundle is tiny and same-origin, injected with document.write so it
   blocks like any classic script: by the time a page's own script runs, every
   OneEarth.t() call already answers in the viewer's language — no flash of
   English, and English viewers load nothing extra. */
window.OneEarth = (function () {
  'use strict';

  var REPO = 'https://github.com/BertieJim/textbook-allover-world';
  var STATIC_PAGES = location.hostname.endsWith('.github.io');
  var licenses = '<a href="' + REPO + '/blob/main/LICENSE">MIT</a> · ' +
    '<a href="' + REPO + '/blob/main/LICENSE-DATA.md">CC BY 4.0</a>';
  var PAGES = [
    ['index.html', 'timeline'],
    ['tellings.html', 'tellings'],
    ['values.html', 'values'],
    ['figures.html', 'figures'],
    ['atlas.html', 'atlas'],
    ['quiz.html', 'quiz'],
    ['galaxy/', 'galaxy'],
    ['about.html', 'about'],
    STATIC_PAGES ? [REPO, 'GitHub'] : ['support.html', 'support'],
  ];

  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  /* Language: ?lang= wins and is remembered; localStorage carries it across
     pages (nav links have no query string). Unknown codes fall back to en. */
  /* code → the language's own name, as the picker lists it (the list will grow) */
  var LANGS = [['en', 'English'], ['zh', '中文'], ['ja', '日本語'], ['fr', 'Français'], ['es', 'Español']];
  function normalizeLang(raw) {
    var code = String(raw || '').toLowerCase().replace(/_/g, '-').split('-')[0];
    return LANGS.some(function (p) { return p[0] === code; }) ? code : null;
  }
  var LANG = (function () {
    var q = null, saved = null;
    try { q = normalizeLang(new URLSearchParams(location.search).get('lang')); } catch (e) {}
    if (q) { try { localStorage.setItem('oe-lang', q); } catch (e) {} return q; }
    try { saved = normalizeLang(localStorage.getItem('oe-lang')); } catch (e) {}
    if (saved) return saved;
    var system = [];
    try { system = (navigator.languages && navigator.languages.length) ? navigator.languages : [navigator.language]; } catch (e) {}
    for (var i = 0; i < system.length; i++) {
      var detected = normalizeLang(system[i]);
      if (detected) return detected;
    }
    return 'en';
  })();
  try { document.documentElement.lang = LANG === 'zh' ? 'zh-Hans' : LANG; } catch (e) {}
  licenses += ' · ' + ({
    zh: '教材引文版权归原出版方所有', ja: '引用文の著作権は各出版社に帰属します',
    fr: 'Les citations restent la propriété des éditeurs', es: 'Las citas pertenecen a sus editoriales'
  }[LANG] || 'Textbook excerpts © their publishers');
  var LOCALE = { en: 'en-US', zh: 'zh-CN', ja: 'ja-JP', fr: 'fr-FR', es: 'es-ES' }[LANG];

  /* ---------- theme ----------
     Parchment — the light palette at the end of site.css, on whenever <html>
     carries no data-theme — is the default. 'dark' switches that guard off
     and shows the original palette underneath; any other name loads
     viz/themes/<name>.css on top of the dark palette (Gallery, Porcelain).
     The choice is remembered in this browser (the Appearance setting on the
     account page, or ?theme=<name>); ?theme= (empty) or ?theme=parchment
     returns to the default. */
  var DEFAULT_THEME = 'parchment';
  function cleanTheme(v) {
    v = String(v || '').replace(/[^a-z0-9-]/gi, '').slice(0, 40);
    return (!v || v === DEFAULT_THEME) ? null : v;
  }
  function rememberTheme(name) {
    try { if (name) localStorage.setItem('oe-theme', name); else localStorage.removeItem('oe-theme'); } catch (e) {}
  }
  function stampTheme(name) {
    try {
      if (name) document.documentElement.setAttribute('data-theme', name);
      else document.documentElement.removeAttribute('data-theme');
    } catch (e) {}
  }
  var THEME = (function () {
    var q = null, saved = null;
    try { q = new URLSearchParams(location.search).get('theme'); } catch (e) {}
    if (q !== null) { q = cleanTheme(q); rememberTheme(q); return q; }
    try { saved = cleanTheme(localStorage.getItem('oe-theme')); } catch (e) {}
    return saved;
  })();
  if (THEME) {
    stampTheme(THEME);
    if (THEME !== 'dark') document.write('<link rel="stylesheet" href="themes/' + THEME + '.css">');
  }
  /* setTheme(null | 'dark' | '<file theme>'): remember and apply. The default
     and dark switch in place; a stylesheet theme needs its file, so the page
     reloads once when one is entered or left. */
  function setTheme(raw) {
    var name = cleanTheme(raw);
    rememberTheme(name);
    var file = function (n) { return !!n && n !== 'dark'; };
    if (file(THEME) || file(name)) { THEME = name; location.reload(); return; }
    THEME = name;
    stampTheme(name);
  }
  function getTheme() { return THEME; }

  /* The UI bundle executes after this file, so OE_I18N is read lazily. */
  if (LANG !== 'en') {
    document.write('<script src="i18n/ui-' + LANG + '.js"><\/script>');
  }
  function I() { return window.OE_I18N || null; }

  /* ---------- curation: the published hide list and the admin layer ----------
     hidden.js is a few bytes and loads synchronously, like data-core.js, so
     even the first paint (counts, the featured duet) respects it. The admin
     layer loads only for a signed-in administrator, or when a page is opened
     with ?admin=1 to reach the sign-in. Hiding is curation, not secrecy: the
     corpus stays public in data.json; hidden records are simply not shown. */
  document.write('<script src="hidden.js"><\/script>');
  var ADMIN_WANTED = false;
  try {
    ADMIN_WANTED = !!localStorage.getItem('oe-admin-session') ||
      new URLSearchParams(location.search).has('admin');
  } catch (e) {}
  if (ADMIN_WANTED) document.write('<script src="admin-config.js"><\/script><script src="admin.js"><\/script>');

  var DRAFT_KEY = 'oe-admin-draft', REVEAL_KEY = 'oe-admin-reveal', SESSION_KEY = 'oe-admin-session';
  function isAdmin() {
    if (!ADMIN_WANTED) return false;
    var s = null;
    try { s = localStorage.getItem(SESSION_KEY); } catch (e) {}
    if (!s) return false;
    if (s === 'account') return true;   // an administrator account; admin.js re-checks with the server
    var cfg = window.OE_ADMIN_CONFIG;
    return !!(cfg && cfg.passwordHash && s === cfg.passwordHash);
  }

  /* ---------- accounts (server/oneearth_server.py, when it is deployed) ----------
     api('api/login', {…}) posts JSON with the CSRF header and resolves to the
     parsed reply, or rejects with an Error carrying .status and the server's
     message. me() resolves to {user, features} — or null when no accounts
     server answers (a plain static deployment), in which case pages simply
     leave the account features out. */
  function api(path, body, method) {
    var opts = { method: method || (body ? 'POST' : 'GET'), credentials: 'same-origin',
                 headers: { 'Accept': 'application/json', 'X-One-Earth': '1' } };
    if (body) { opts.headers['Content-Type'] = 'application/json'; opts.body = JSON.stringify(body); }
    return fetch(path, opts).then(function (r) {
      return r.text().then(function (txt) {
        var data = null;
        try { data = txt ? JSON.parse(txt) : null; } catch (e) {}
        if (!r.ok) {
          var err = new Error((data && data.error) || t('The server did not answer ({n}).', { n: r.status }));
          err.status = r.status;
          throw err;
        }
        return data;
      });
    });
  }
  var mePromise = null;
  function me(force) {
    if (STATIC_PAGES) return Promise.resolve(null);
    if (mePromise && !force) return mePromise;
    mePromise = fetch('api/me', { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
      .then(function (r) {
        if (!r.ok || (r.headers.get('Content-Type') || '').indexOf('json') < 0) return null;
        return r.json();
      })
      .catch(function () { return null; });
    return mePromise;
  }
  function keysOf(e) {
    return e.alignment ? [e.alignment.global_key].concat(e.alignment.also || []).filter(Boolean) : [];
  }
  function cleanList(a) {
    return Array.isArray(a) ? a.filter(function (x) { return typeof x === 'string' && x; }) : [];
  }
  /* What to hide right now: the published list for everyone; for a signed-in
     administrator, their local draft (unpublished edits) if one exists, and
     nothing at all while "show hidden" is on — the items stay visible, marked. */
  var hiddenCache = null;
  function hiddenState() {
    if (hiddenCache) return hiddenCache;
    var pub = window.OE_HIDDEN || {};
    var st = {
      events: cleanList(pub.events), threads: cleanList(pub.threads),
      counts: pub.counts || null,
      published: { events: cleanList(pub.events), threads: cleanList(pub.threads) },
      draft: false, reveal: false, admin: isAdmin(),
    };
    if (st.admin) {
      try {
        var raw = localStorage.getItem(DRAFT_KEY);
        if (raw) {
          var d = JSON.parse(raw);
          st.events = cleanList(d.events); st.threads = cleanList(d.threads);
          st.counts = d.counts || null; st.draft = true;
        }
        st.reveal = localStorage.getItem(REVEAL_KEY) === '1';
      } catch (e) {}
    }
    st.eventSet = {}; st.events.forEach(function (id) { st.eventSet[id] = true; });
    st.threadSet = {}; st.threads.forEach(function (k) { st.threadSet[k] = true; });
    st.active = !st.reveal && (st.events.length > 0 || st.threads.length > 0);
    hiddenCache = st;
    return st;
  }

  /* First-paint core: drop featured pairs that touch a hidden record and
     correct the headline counts (the export records how many events, quotes
     and threads its list removes, so the numbers stay exact). */
  var coreHiddenApplied = false;
  function applyHiddenCore() {
    if (coreHiddenApplied) return;
    coreHiddenApplied = true;
    var C = window.WORLD_CORE, H = hiddenState();
    if (!C || !H.active) return;
    C.featured = (C.featured || []).filter(function (f) {
      return !H.eventSet[f.a.id] && !H.eventSet[f.b.id] && !H.threadSet[f.key];
    });
    var n = H.counts || {};
    if (C.counts) {
      C.counts.events = Math.max(0, C.counts.events - (n.events != null ? n.events : H.events.length));
      C.counts.quotes = Math.max(0, C.counts.quotes - (n.quotes || 0));
      C.counts.threads = Math.max(0, C.counts.threads - (n.threads != null ? n.threads : H.threads.length));
    }
  }

  /* The corpus: remove hidden events everywhere they are referenced, unlink
     hidden threads (their tellings stay), and drop threads left empty. */
  function applyHiddenWorld(d) {
    if (!d || d.__hiddenApplied) return d;
    d.__hiddenApplied = true;
    var H = hiddenState();
    if (H.admin) {
      /* the administrator's menus need titles and links for records the
         filter below removes — a light index of the corpus as it arrived */
      var raw = { events: [], keys: [], byId: {}, byKey: {} };
      (d.events || []).forEach(function (e) {
        var r = { id: e.id, country: e.country, title: (e.title && e.title.en) || e.id,
                  q: !!(e.q || (e.quote && e.quote.text)), keys: keysOf(e) };
        raw.events.push(r); raw.byId[e.id] = r;
      });
      (d.alignKeys || []).forEach(function (k) {
        var r = { key: k.key, title: k.title || k.key, kind: k.kind };
        raw.keys.push(r); raw.byKey[k.key] = r;
      });
      window.OE_RAW = raw;
    }
    if (!H.active) return d;
    var ev = H.eventSet, th = H.threadSet;
    d.events = (d.events || []).filter(function (e) { return !ev[e.id]; });
    if (H.threads.length) {
      d.events.forEach(function (e) {
        var a = e.alignment;
        if (!a) return;
        var also = (a.also || []).filter(function (k) { return !th[k]; });
        var gk = a.global_key && !th[a.global_key] ? a.global_key : (also.shift() || null);
        if (!gk) e.alignment = null;
        else { a.global_key = gk; a.also = also; }
      });
    }
    var members = {};
    d.events.forEach(function (e) { keysOf(e).forEach(function (k) { members[k] = (members[k] || 0) + 1; }); });
    d.alignKeys = (d.alignKeys || []).filter(function (k) { return !th[k.key] && members[k.key]; });
    var m = d.mined || {};
    ['figures', 'places', 'stance'].forEach(function (kind) {
      if (m[kind]) m[kind] = hideLayer(kind, m[kind], H);
    });
    return d;
  }
  /* A mined layer with the hidden events taken out of it. */
  function hideLayer(kind, data, H) {
    if (!H.active || !data) return data;
    var ev = H.eventSet;
    if (kind === 'stance') {
      H.events.forEach(function (id) { delete data[id]; });
      return data;
    }
    if (!Array.isArray(data)) return data;
    return data.filter(function (item) {
      var map = item.events || {}, removed = 0;
      Object.keys(map).forEach(function (cc) {
        var kept = map[cc].filter(function (id) { return !ev[id]; });
        removed += map[cc].length - kept.length;
        if (kept.length) map[cc] = kept; else delete map[cc];
      });
      item.lanes = Object.keys(map).length;
      if (typeof item.mentions === 'number') item.mentions = Math.max(0, item.mentions - removed);
      return item.lanes > 0;
    });
  }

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
    applyHiddenCore();
    liftLaneColors(window.WORLD_CORE);   // the theme stylesheet has loaded by now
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
  function applyEventOverlay(e, t) {
    if (!t) return;
    if (t.title && e.title) e.title.en = t.title;
    if (t.date && e.date) e.date.display = t.date;
    if (t.loc) e.location = t.loc;
    if (t.act) e.actors = t.act;
    if (t.sum) e.summary_as_taught = t.sum;
    if (t.fra) e.framing_notes = t.fra;
    if (t.q) { if (!e.quote) e.quote = {}; e.quote.translation_en = t.q; }
  }
  /* stance overlays come as {id: 'advocates line'} (whole-corpus overlay) or
     {id: {a, q, s}} (the chunked one, which also carries exemplar lines) */
  function applyStanceOverlay(stance, st) {
    if (!stance || !st) return stance;
    Object.keys(st).forEach(function (k) {
      var entry = stance[k], t = st[k];
      if (!entry) return;
      if (typeof t === 'string') { entry.a = t; return; }
      if (t.a) entry.a = t.a;
      if (t.q) entry.q = t.q;
      if (t.s) entry.s = t.s;
    });
    return stance;
  }
  function applyOverlay(d, ov) {
    if (!ov) return d;
    var ev = ov.events || {};
    (d.events || []).forEach(function (e) { applyEventOverlay(e, ev[e.id]); });
    if (d.mined && d.mined.stance) applyStanceOverlay(d.mined.stance, ov.stance);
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
     to every countries[] the pages see, so all six pages stay consistent.
     A theme may set --lane-<CC> on :root instead (a light surface needs its
     own lifts); applyUI() re-reads them once the theme stylesheet is in. */
  var LANE_COLOR_LIFT = { US: '#5b7ca3', RU: '#a34e60' };
  function laneColor(code, current) {
    var v = '';
    try { v = getComputedStyle(document.documentElement).getPropertyValue('--lane-' + code).trim(); } catch (e) {}
    return v || LANE_COLOR_LIFT[code] || current;
  }
  function liftLaneColors(d) {
    if (d && d.countries) d.countries.forEach(function (c) { c.color = laneColor(c.code, c.color); });
    return d;
  }
  liftLaneColors(window.WORLD_CORE);
  liftLaneColors(window.WORLD);

  /* ---------- the language picker ----------
     One <select> wherever the language can be changed (the nav, the welcome
     guide): closed, it shows only the current language, however many the
     site carries. A choice is remembered and reloads the page with ?lang=
     so every layer re-reads it. */
  function langPicker(wrapCls, selCls, label) {
    return '<span class="' + wrapCls + '"><select class="' + selCls + '" aria-label="' + esc(label) + '">' +
      LANGS.map(function (p) {
        return '<option value="' + p[0] + '"' + (p[0] === LANG ? ' selected' : '') + '>' + esc(p[1]) + '</option>';
      }).join('') + '</select></span>';
  }
  function switchLang(raw, reopenGuide) {
    var code = normalizeLang(raw);
    if (!code || code === LANG) return;
    try {
      localStorage.setItem('oe-lang', code);
      if (reopenGuide) sessionStorage.setItem('oe-guide-reopen', '1');
    } catch (e) {}
    var u = new URL(location.href);
    u.searchParams.set('lang', code);
    location.href = u.href;
  }

  /* Load the tour and its screenshots only when requested. */
  var guideRoot = null;
  var guideStep = 0;
  var guideReturnFocus = null;

  function guideLegend(items) {
    return '<ol class="guide-legend">' + items.map(function (item, i) {
      return '<li><span class="gl-num">' + (i + 1) + '</span><div><b>' +
        esc(t(item[0])) + '</b><p>' + esc(t(item[1])) + '</p></div></li>';
    }).join('') + '</ol>';
  }

  function guideShot(src, alt, markers) {
    return '<figure class="guide-shot"><img src="' + src + '" alt="' + esc(t(alt)) + '">' +
      markers.map(function (m, i) {
        return '<span class="guide-marker" style="left:' + m[0] + '%;top:' + m[1] + '%" aria-hidden="true">' +
          (i + 1) + '</span>';
      }).join('') + '</figure>';
  }

  function guideSteps() {
    var C = window.WORLD_CORE;
    var countLine = C ? t('{e} verified events · {q} textbook quotations · {c} countries · {t} shared threads', {
      e: nf(C.counts.events), q: nf(C.counts.quotes), c: nf(C.counts.countries), t: nf(C.counts.threads)
    }) : '';
    return [
      '<section class="guide-page guide-welcome" data-guide-title="' + esc(t('Welcome to One Earth')) + '">' +
        '<div class="guide-kicker">' + esc(t('Before you begin')) + '</div>' +
        '<h2>' + esc(t('No one country. One earth.')) + '</h2>' +
        '<p class="guide-lead">' + esc(t('One Earth places the ways national textbooks teach the same past side by side. It does not decide which nation is right; it lets each book speak, then makes the differences — and the shared human values — visible.')) + '</p>' +
        (countLine ? '<div class="guide-counts">' + esc(countLine) + '</div>' : '') +
        '<div class="guide-intro-grid">' +
          '<article><h3>' + esc(t('Where the material comes from')) + '</h3><ul>' +
            '<li>' + esc(t('Real secondary-school history and literature textbooks, official curricula, and national teaching materials.')) + '</li>' +
            '<li>' + esc(t('Events, short textbook quotations, translations, source editions, page locators, and links are recorded together.')) + '</li>' +
            '<li>' + esc(t('Published records are checked against their cited source; derived views such as values, figures, and places are labeled as analysis.')) + '</li>' +
          '</ul></article>' +
          '<aside class="guide-notice"><div class="gn-label">' + esc(t('Reference only')) + '</div><p>' +
            esc(t('This site is an invitation to compare, not an academic authority. For scholarly research, independently verify every fact, quotation, translation, locator, and interpretation against the cited edition and primary or scholarly sources.')) +
          '</p><p class="guide-license">' + licenses + '</p></aside>' +
        '</div>' +
        '<div class="guide-values"><h3>' + esc(t('What we hold in common')) + '</h3><div class="gv-grid">' +
          '<p><i></i>' + esc(t("Differences are data. No country's telling is silently corrected.")) + '</p>' +
          '<p><i></i>' + esc(t('Shared humanity matters. Across borders, books return to courage, sacrifice, mercy, knowledge, dignity, and the cost of power.')) + '</p>' +
          '<p><i></i>' + esc(t('Sources remain visible. Short quotations and citations keep every interpretation answerable to a book.')) + '</p>' +
        '</div></div>' +
      '</section>',

      '<section class="guide-page" data-guide-title="' + esc(t('Begin with two voices')) + '">' +
        '<div class="guide-kicker">01 · ' + esc(t('Begin with two voices')) + '</div>' +
        '<h2>' + esc(t('Read the words before the comparison')) + '</h2>' +
        '<p class="guide-lead guide-compact">' + esc(t('The home page opens with one historical moment seen from different classrooms. Read the words before reading our interpretation.')) + '</p>' +
        guideShot('tour/home-overview.jpeg', 'The One Earth home page with a paired textbook comparison', [[13, 4], [50, 18], [50, 40], [50, 88]]) +
        guideLegend([
          ['Site navigation', "Move among the timeline, shared tellings, values, figures, atlas, quiz, and this project's method."],
          ['The corpus at a glance', 'Counts show the scale of the verified collection.'],
          ['Paired textbook voices', 'Two books are placed beside one another without declaring a winner.'],
          ['Context, not a verdict', 'The note names the contrast and points to every aligned telling.'],
        ]) +
      '</section>',

      '<section class="guide-page" data-guide-title="' + esc(t('Travel the world timeline')) + '">' +
        '<div class="guide-kicker">02 · ' + esc(t('Travel the world timeline')) + '</div>' +
        '<h2>' + esc(t('Every curriculum keeps its own lane')) + '</h2>' +
        '<p class="guide-lead guide-compact">' + esc(t('Each country has a lane. Dots are taught events; lines connect the same moment or spirit across different books.')) + '</p>' +
        guideShot('tour/world-timeline.jpeg', 'The world timeline with country lanes, event dots, and shared threads', [[51, 6], [7, 42], [47, 54], [57, 38]]) +
        guideLegend([
          ['Era controls', 'Jump to a period or return to all time.'],
          ['Country lanes', 'Read each curriculum as its own sequence.'],
          ['Event dots', 'Size reflects textbook emphasis; filled and open circles distinguish history and literature.'],
          ['Shared threads', 'Faint lines reveal the same event or human lesson appearing elsewhere.'],
        ]) +
      '</section>',

      '<section class="guide-page" data-guide-title="' + esc(t('Read one event, many tellings')) + '">' +
        '<div class="guide-kicker">03 · ' + esc(t('Read one event, many tellings')) + '</div>' +
        '<h2>' + esc(t('Stay with each book long enough to hear it')) + '</h2>' +
        '<p class="guide-lead guide-compact">' + esc(t('Open a shared thread to compare full textbook voices country by country.')) + '</p>' +
        guideShot('tour/tellings-detail.jpeg', 'A detailed telling with original quotation, translation, summary, and source notes', [[23, 16], [23, 46], [51, 66], [32, 94]]) +
        guideLegend([
          ['Original words', "Short quotations preserve the textbook's own language."],
          ['Translation and locator', 'Translations support comparison; page or section locators lead back to the source.'],
          ['Summary as taught', "The summary follows the chapter's framing rather than rewriting it as neutral truth."],
          ['Framing and source', 'Notes describe emphasis and omission; citations make the reading checkable.'],
        ]) +
      '</section>',

      '<section class="guide-page" data-guide-title="' + esc(t('Keep exploring')) + '">' +
        '<div class="guide-kicker">04 · ' + esc(t('Keep exploring')) + '</div>' +
        '<h2>' + esc(t('The same collection, four other questions')) + '</h2>' +
        '<p class="guide-lead guide-compact">' + esc(t('The same corpus can be read through moral language, people, place, and your own response.')) + '</p>' +
        '<div class="guide-feature-grid">' +
          '<a href="values.html" data-guide="close"><img src="tour/values.jpeg" alt="' + esc(t('Values view screenshot')) + '"><span><b>' + esc(t('Values')) + '</b>' + esc(t("See what each telling admires or condemns — only where the textbook's language supports it.")) + '</span></a>' +
          '<a href="atlas.html" data-guide="close"><img src="tour/atlas.jpeg" alt="' + esc(t('Atlas view screenshot')) + '"><span><b>' + esc(t('Atlas')) + '</b>' + esc(t('Watch the world emerge from the places the curricula choose to teach.')) + '</span></a>' +
          '<a href="quiz.html" data-guide="close"><img src="tour/quiz.jpeg" alt="' + esc(t('Quiz view screenshot')) + '"><span><b>' + esc(t('Quiz')) + '</b>' + esc(t("Choose the lines that move you, then see which classroom's emphases your taste most resembles.")) + '</span></a>' +
        '</div>' +
        '<div class="guide-figures-note"><b>' + esc(t('Figures')) + '</b><span>' + esc(t('Follow the same person, people, or institution across different scripts and national mirrors.')) + '</span></div>' +
        '<div class="guide-final-links"><a class="guide-about-link" data-guide="close" href="about.html">' + esc(t('Read about the project')) + ' →</a>' +
        '<a class="guide-support-link" data-guide="close" href="' + (STATIC_PAGES ? REPO : 'support.html') + '">' + (STATIC_PAGES ? 'GitHub' : esc(t('Support this work'))) + ' →</a></div>' +
      '</section>',
    ];
  }

  function setGuideStep(n) {
    if (!guideRoot) return;
    var pages = guideRoot.querySelectorAll('.guide-page');
    guideStep = Math.max(0, Math.min(n, pages.length - 1));
    for (var i = 0; i < pages.length; i++) {
      pages[i].hidden = i !== guideStep;
      pages[i].setAttribute('aria-hidden', String(i !== guideStep));
    }
    var prev = guideRoot.querySelector('[data-guide="prev"]');
    var next = guideRoot.querySelector('[data-guide="next"]');
    var status = guideRoot.querySelector('.guide-status');
    var dialog = guideRoot.querySelector('.guide-dialog');
    var pageScroller = guideRoot.querySelector('.guide-pages');
    if (prev) prev.hidden = guideStep === 0;
    if (next) next.textContent = t(guideStep === pages.length - 1 ? 'Begin exploring' : (guideStep === 0 ? 'See how it works' : 'Next'));
    if (status) status.innerHTML = '<span>' + esc(t('Step {n} of {total}', { n: nf(guideStep + 1), total: nf(pages.length) })) + '</span><i>' +
      Array.prototype.map.call(pages, function (_, i) { return '<b class="' + (i === guideStep ? 'on' : '') + '"></b>'; }).join('') + '</i>';
    if (dialog) {
      dialog.setAttribute('aria-label', pages[guideStep].getAttribute('data-guide-title') || t('Welcome to One Earth'));
      dialog.scrollTop = 0;
    }
    if (pageScroller) pageScroller.scrollTop = 0;
  }

  function closeGuide() {
    if (!guideRoot || guideRoot.hidden) return;
    guideRoot.hidden = true;
    document.body.classList.remove('guide-lock');
    if (guideReturnFocus && guideReturnFocus.focus) guideReturnFocus.focus();
  }

  function openGuide(step) {
    if (!guideRoot) initGuide();
    if (!guideRoot) return;
    guideReturnFocus = document.activeElement;
    guideRoot.hidden = false;
    document.body.classList.add('guide-lock');
    setGuideStep(typeof step === 'number' ? step : 0);
    var close = guideRoot.querySelector('.guide-close');
    if (close) close.focus();
  }

  function initGuide() {
    if (guideRoot) return;
    guideRoot = document.createElement('div');
    guideRoot.className = 'guide-overlay';
    guideRoot.hidden = true;
    guideRoot.innerHTML = '<div class="guide-dialog" role="dialog" aria-modal="true" tabindex="-1">' +
      '<header class="guide-head"><div class="guide-wordmark">One <span>Earth</span> · ' + esc(t('Welcome')) + '</div>' +
      '<div class="guide-head-tools">' + langPicker('guide-langs', 'guide-lang', t('Introduction language')) +
      '<button class="guide-close" type="button" data-guide="close" aria-label="' + esc(t('Close introduction')) + '">×</button></div></header>' +
      '<div class="guide-pages">' + guideSteps().join('') + '</div>' +
      '<footer class="guide-foot"><button class="guide-skip" type="button" data-guide="close">' + esc(t('Skip introduction')) + '</button>' +
      '<div class="guide-status" aria-live="polite"></div><div class="guide-actions">' +
      '<button type="button" data-guide="prev">' + esc(t('Previous')) + '</button>' +
      '<button class="guide-next" type="button" data-guide="next"></button></div></footer></div>';
    document.body.appendChild(guideRoot);
    guideRoot.addEventListener('change', function (ev) {
      var sel = ev.target.closest ? ev.target.closest('.guide-lang') : null;
      if (sel) switchLang(sel.value, true);
    });
    guideRoot.addEventListener('click', function (ev) {
      var b = ev.target.closest ? ev.target.closest('[data-guide]') : null;
      if (!b) return;
      var action = b.getAttribute('data-guide');
      if (action === 'close') closeGuide();
      else if (action === 'prev') setGuideStep(guideStep - 1);
      else if (action === 'next') {
        var total = guideRoot.querySelectorAll('.guide-page').length;
        if (guideStep >= total - 1) closeGuide(); else setGuideStep(guideStep + 1);
      }
    });
    guideRoot.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape') { ev.preventDefault(); closeGuide(); return; }
      if (ev.key !== 'Tab') return;
      var focusable = Array.prototype.filter.call(
        guideRoot.querySelectorAll('a[href], button:not([hidden]):not([disabled]), select, [tabindex]:not([tabindex="-1"])'),
        function (el) { return el.offsetParent !== null; }
      );
      if (!focusable.length) return;
      var first = focusable[0], last = focusable[focusable.length - 1];
      if (ev.shiftKey && document.activeElement === first) { ev.preventDefault(); last.focus(); }
      else if (!ev.shiftKey && document.activeElement === last) { ev.preventDefault(); first.focus(); }
    });
    setGuideStep(0);
  }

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
        langPicker('sn-langs', 'sn-lang', t('Language')) +
        '<a class="sn-account" href="account.html"' + (current === 'account' ? ' aria-current="page"' : ' hidden') + '>' +
        esc(t('account')) + '</a></div>';
      var links = nav.querySelector('.sn-links');
      var active = links.querySelector('[aria-current]');
      if (active && links.scrollWidth > links.clientWidth) {
        links.scrollLeft = active.offsetLeft - links.offsetLeft - (links.clientWidth - active.offsetWidth) / 2;
      }
      me().then(function (m) {
        var link = nav.querySelector('.sn-account');
        if (!link) return;
        if (m) link.hidden = false;   // a plain static copy has no accounts: the link stays out of the nav
        if (m && m.user) {
          link.textContent = m.user.name || t('account');
          link.classList.add('signed-in');
          link.title = m.user.email;
        } else if (m) {
          link.textContent = t('sign in');
        }
        /* an administrator account switches the admin layer on for this
           browser; it goes off again as soon as the server stops agreeing */
        var s = null;
        try { s = localStorage.getItem(SESSION_KEY); } catch (e) {}
        if (m && m.features && m.features.admin) {
          if (!s) {
            /* the key was missing on this load (a fresh browser, cleared
               storage): remember the account and start the page over, so
               the hide list, the corpus index and admin.js load in the
               administrator's order — never without storage, which the
               draft needs anyway */
            var ok = false;
            try { localStorage.setItem(SESSION_KEY, 'account'); ok = localStorage.getItem(SESSION_KEY) === 'account'; } catch (e) {}
            if (ok) location.reload();
          }
        } else if (s === 'account') {
          try { localStorage.removeItem(SESSION_KEY); } catch (e) {}
        }
      });
      nav.addEventListener('change', function (ev) {
        var sel = ev.target.closest ? ev.target.closest('.sn-lang') : null;
        if (sel) switchLang(sel.value, false);
      });
    }
    var foot = document.getElementById('sitefoot');
    if (foot) {
      foot.innerHTML = '<div class="sf-mark">' + esc(t('No one country · One earth')) + '</div>' +
        (footLine ? '<div class="sf-line">' + footLine + '</div>' : '') +
        '<div class="sf-notice">' + '<a href="' + REPO + '">GitHub</a> · ' + licenses + '</div>' +
        '<nav class="sf-links" aria-label="' + esc(t('Project links')) + '">' +
        '<a href="about.html">' + esc(t('about')) + '</a><span aria-hidden="true">·</span>' +
        (STATIC_PAGES ? '' : '<a href="support.html">' + esc(t('support')) + '</a><span aria-hidden="true">·</span>' +
        '<a href="sponsors.html">' + esc(t('sponsors')) + '</a><span aria-hidden="true">·</span>') +
        '<a href="account.html#appearance">' + esc(t('settings')) + '</a><span aria-hidden="true">·</span>' +
        '<a href="privacy.html">' + esc(t('privacy')) + '</a></nav>';
    }
    try {
      if (sessionStorage.getItem('oe-guide-reopen') === '1') {
        sessionStorage.removeItem('oe-guide-reopen');
        openGuide(0);
      }
    } catch (e) {}
  }

  /* ---------- the corpus, in tiers (viz/tools/build_chunks.py) ----------
       data/skeleton.json       lanes, threads, one slim record per event — every page
       data/detail/<cc>.json    the prose, per country — when an event is opened
       data/mined/<layer>.json  figures / places / stance — only their pages
       data/quiz.json           the quotation pool — the quiz
     …each with its language overlay beside it under i18n/<lang>/. Files are
     fetched with the build hash so they can be cached as immutable. Without
     the chunks (an older build) the loader falls back to the whole data.json.
     Overlays are best-effort: if one fails, the page opens in English rather
     than not at all. */
  var BUILD = (window.WORLD_CORE && window.WORLD_CORE.build) || '';
  var V = BUILD ? '?v=' + BUILD : '';
  function getJSON(path, optional) {
    var p = fetch(path + V).then(function (r) {
      if (r.ok) return r.json();
      if (optional) return null;
      throw new Error('HTTP ' + r.status + ' for ' + path);
    });
    return optional ? p.catch(function () { return null; }) : p;
  }
  function overlayFor(name) {
    return LANG === 'en' ? Promise.resolve(null) : getJSON('i18n/' + LANG + '/' + name, true);
  }
  function loadLegacy() {
    var corpus = fetch('data.json').then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status + ' for data.json');
      return r.json();
    });
    var overlay = LANG === 'en' ? Promise.resolve(null) :
      fetch('i18n/' + LANG + '.json')
        .then(function (r) { return r.ok ? r.json() : null; })
        .catch(function () { return null; });
    return Promise.all([corpus, overlay]).then(function (pair) {
      var d = applyOverlay(pair[0], pair[1]);
      (d.events || []).forEach(function (e) { e.loaded = true; });
      return d;
    });
  }
  var worldPromise = null;
  function loadWorld() {
    if (window.WORLD) return Promise.resolve(applyHiddenWorld(window.WORLD));
    if (!worldPromise) {
      worldPromise = Promise.all([getJSON('data/skeleton.json', true), overlayFor('skeleton.json')]).then(function (pair) {
        if (!pair[0]) return loadLegacy();
        pair[0].chunked = true;
        return applyOverlay(pair[0], pair[1]);
      }).then(function (d) {
        window.WORLD = liftLaneColors(applyHiddenWorld(d));
        return window.WORLD;
      });
    }
    return worldPromise;
  }

  /* detail(events | country codes) resolves once every listed event carries
     its prose (summary, quote, framing, source…) — merged into the very same
     objects the page already holds, so nothing needs re-wiring. A failed
     chunk is forgotten so the next open retries it. */
  function mergeDetails(events, pair) {
    var det = pair[0], ov = pair[1] || {};
    events.forEach(function (e) {
      var x = det[e.id];
      if (!x) return;
      Object.keys(x).forEach(function (k) {
        if (k === 'title' || k === 'date') e[k] = Object.assign({}, e[k], x[k]);
        else e[k] = x[k];
      });
      applyEventOverlay(e, ov[e.id]);
      e.loaded = true;
    });
  }

  // Hosted copies can fetch a thread without loading multiple entire countries.
  var threadLoads = new Map();
  function threadDetail(key, members) {
    if (!window.OE_THREAD_BUNDLES) return detail(members);
    if (!threadLoads.has(key)) {
      var name = 'threads/' + encodeURIComponent(key) + '.json';
      var promise = Promise.all([getJSON('data/' + name), overlayFor(name)])
        .then(function (pair) {
          if (!members.every(function (e) { return pair[0][e.id]; })) return detail(members);
          mergeDetails(members, pair);
          return members;
        }, function () { return detail(members); });
      threadLoads.set(key, promise);
      promise.catch(function () { threadLoads.delete(key); });
    }
    return threadLoads.get(key);
  }

  var countryLoads = {};
  function loadCountry(cc) {
    if (!countryLoads[cc]) {
      countryLoads[cc] = loadWorld().then(function (W) {
        if (!W.chunked) return W;
        return Promise.all([getJSON('data/detail/' + cc + '.json'), overlayFor('detail/' + cc + '.json')]).then(function (pair) {
          mergeDetails(W.events.filter(function (e) { return e.country === cc; }), pair);
          return W;
        });
      });
      countryLoads[cc].catch(function () { delete countryLoads[cc]; });
    }
    return countryLoads[cc];
  }
  function detail(list) {
    if (!Array.isArray(list)) list = [list];
    var seen = {}, codes = [];
    list.forEach(function (x) {
      var cc = typeof x === 'string' ? x : (x && x.country);
      if (cc && !seen[cc]) { seen[cc] = true; codes.push(cc); }
    });
    return Promise.all(codes.map(loadCountry)).then(function () { return list; });
  }
  function prefetch(cc) { if (cc) loadCountry(cc).catch(function () {}); }

  /* layer('figures' | 'places' | 'stance') — a mined layer, loaded on demand
     with its overlay and the hide list applied; cached on WORLD.mined. */
  var layerLoads = {};
  function layer(name) {
    if (!layerLoads[name]) {
      layerLoads[name] = loadWorld().then(function (W) {
        W.mined = W.mined || {};
        if (W.mined[name] || !W.chunked) return W.mined[name] || (name === 'stance' ? {} : []);
        var ovp = name === 'stance' ? overlayFor('stance.json') : Promise.resolve(null);
        return Promise.all([getJSON('data/mined/' + name + '.json'), ovp]).then(function (pair) {
          var data = pair[0];
          if (name === 'stance') applyStanceOverlay(data, pair[1]);
          W.mined[name] = hideLayer(name, data, hiddenState());
          return W.mined[name];
        });
      });
      layerLoads[name].catch(function () { delete layerLoads[name]; });
    }
    return layerLoads[name];
  }

  /* quizPool() — the quotation lines the quiz samples from, in the viewer's
     language, hidden events left out. */
  function quoteLine(e) {
    var q = e.quote || {};
    var txt = q.translation_en || '';
    if (!txt && q.text) {
      var ascii = 0;
      for (var i = 0; i < q.text.length; i++) if (q.text.charCodeAt(i) < 128) ascii++;
      if (ascii / q.text.length > 0.9) txt = q.text;
    }
    return txt;
  }
  var quizPromise = null;
  function quizPool() {
    if (quizPromise) return quizPromise;
    // Download the questions alongside the timeline data on the quiz page.
    var chunks = Promise.all([getJSON('data/quiz.json'), overlayFor('quiz.json')]);
    chunks.catch(function () {}); // Older single-file builds never consume these.
    quizPromise = loadWorld().then(function (W) {
      var H = hiddenState();
      if (!W.chunked) {
        return W.events.map(function (e) {
          var txt = quoteLine(e);
          if (!txt || txt.length < 40 || txt.length > 240 || !(e.themes || []).length) return null;
          return { id: e.id, country: e.country, text: txt, themes: e.themes, title: e.title.en, src: (e.source || {}).title || '' };
        }).filter(Boolean);
      }
      return chunks.then(function (pair) {
        var pool = pair[0] || [], ov = pair[1] || {};
        pool.forEach(function (p) { if (ov[p.id]) p.text = ov[p.id]; });
        return pool.filter(function (p) { return !(H.active && H.eventSet[p.id]); });
      });
    });
    quizPromise.catch(function () { quizPromise = null; });   // a failed fetch is forgotten, so a retry refetches
    return quizPromise;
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
      .then(function (D) { return init(D); })
      .then(function () { wait.remove(); })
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
    detail: detail, threadDetail: threadDetail, prefetch: prefetch, layer: layer, quizPool: quizPool,
    t: t, nf: nf, fmtYear: fmtYear, lang: LANG, locale: LOCALE,
    getTheme: getTheme, setTheme: setTheme,
    openGuide: openGuide, licenses: licenses, repo: REPO, staticPages: STATIC_PAGES,
    hidden: hiddenState, isAdmin: isAdmin, keysOf: keysOf, api: api, me: me,
    storageKeys: { draft: DRAFT_KEY, reveal: REVEAL_KEY, session: SESSION_KEY },
    themeName: themeName, subjectName: subjectName, valueName: valueName,
    kindName: kindName, placeKindName: placeKindName,
  };
})();
