/* One Earth — the administrator layer.
   Loaded by site.js only for a signed-in administrator, or when a page is
   opened with ?admin=1 (which shows the sign-in). Everything here is curation
   of what the site shows, kept in a local draft until the administrator
   exports hidden.js and commits it — the site is static, so publishing is a
   commit, and the repository is the real access control.

   What an administrator can do, on the pages that show records:
     · click an event dot / a thread chip (timeline), a thread card or a
       telling (tellings page) → a small menu:
         hide this event only · hide this event and its linked nodes
         (every telling in the same thread) · hide the thread only (its
         tellings stay) · hide the thread and all its tellings · unhide
     · the open event panel carries the same choices, and each linked node
       card its own "hide node"
     · "show hidden": keep hidden records on screen, marked, so they can be
       unhidden in place; "hidden items" lists them all with the draft diff
       (the account page shows the same list in its own panel: OE_ADMIN)
     · export / copy hidden.js, discard the draft, sign out. */
(function () {
  'use strict';
  if (window.OE_ADMIN_LOADED) return;
  window.OE_ADMIN_LOADED = true;
  var OE = window.OneEarth;
  if (!OE || !OE.storageKeys) return;
  var CFG = window.OE_ADMIN_CONFIG || {};
  var K = OE.storageKeys;
  var esc = OE.esc;

  function lsGet(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function lsDel(k) { try { localStorage.removeItem(k); } catch (e) {} }

  /* Two ways in: the static password gate (admin-config.js), or an
     administrator account on the accounts server. With an account, the
     hide list is published straight to the server instead of exported. */
  var ACCOUNT = lsGet(K.session) === 'account';

  /* ---------- SHA-256 (pure JS: crypto.subtle is absent on plain http) ---------- */
  function sha256(str) {
    var bytes = unescape(encodeURIComponent(str));
    function rr(v, n) { return (v >>> n) | (v << (32 - n)); }
    var maxWord = Math.pow(2, 32), i, j, result = '';
    var words = [], bitLen = bytes.length * 8;
    var hash = [], k = [], primeCounter = 0, isComposite = {};
    for (var cand = 2; primeCounter < 64; cand++) {
      if (!isComposite[cand]) {
        for (i = 0; i < 313; i += cand) isComposite[i] = cand;
        hash[primeCounter] = (Math.pow(cand, .5) * maxWord) | 0;
        k[primeCounter++] = (Math.pow(cand, 1 / 3) * maxWord) | 0;
      }
    }
    bytes += '\x80';
    while (bytes.length % 64 - 56) bytes += '\x00';
    for (i = 0; i < bytes.length; i++) {
      j = bytes.charCodeAt(i);
      words[i >> 2] |= j << ((3 - i) % 4) * 8;
    }
    words[words.length] = ((bitLen / maxWord) | 0);
    words[words.length] = bitLen;
    for (j = 0; j < words.length;) {
      var w = words.slice(j, j += 16), oldHash = hash;
      hash = hash.slice(0, 8);
      for (i = 0; i < 64; i++) {
        var w15 = w[i - 15], w2 = w[i - 2];
        var a = hash[0], e = hash[4];
        var t1 = hash[7] + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25)) + ((e & hash[5]) ^ ((~e) & hash[6])) + k[i] +
          (w[i] = (i < 16) ? w[i] : (w[i - 16] + (rr(w15, 7) ^ rr(w15, 18) ^ (w15 >>> 3)) + w[i - 7] + (rr(w2, 17) ^ rr(w2, 19) ^ (w2 >>> 10))) | 0);
        var t2 = (rr(a, 2) ^ rr(a, 13) ^ rr(a, 22)) + ((a & hash[1]) ^ (a & hash[2]) ^ (hash[1] & hash[2]));
        hash = [(t1 + t2) | 0].concat(hash);
        hash[4] = (hash[4] + t1) | 0;
      }
      for (i = 0; i < 8; i++) hash[i] = (hash[i] + oldHash[i]) | 0;
    }
    for (i = 0; i < 8; i++) for (j = 3; j + 1; j--) {
      var b = (hash[i] >> (j * 8)) & 255;
      result += ((b < 16) ? '0' : '') + b.toString(16);
    }
    return result;
  }
  function passwordHash(pw) { return sha256((CFG.salt || '') + ':' + pw); }

  /* ---------- styles ---------- */
  var style = document.createElement('style');
  style.textContent = [
    '.oe-adm-bar{position:fixed;left:0;right:0;bottom:0;z-index:9000;display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;',
    ' padding:7px 14px;background:#1f1a14;border-top:1px solid #6b5630;color:#e9e2d4;font:13px/1.4 var(--serif,serif);box-shadow:0 -6px 24px rgba(0,0,0,.45)}',
    '.oe-adm-bar .oe-adm-tag{color:#c9a86a;letter-spacing:.2em;text-transform:uppercase;font-size:11px}',
    '.oe-adm-bar .oe-adm-info{color:#9b9183}',
    '.oe-adm-bar .oe-adm-info b{color:#e9e2d4;font-weight:400}',
    '.oe-adm-bar .oe-adm-draft{color:#e0b36b}',
    '.oe-adm-bar .oe-adm-tools{margin-left:auto;display:flex;flex-wrap:wrap;gap:6px}',
    '.oe-adm-btn{cursor:pointer;background:transparent;color:#e9e2d4;border:1px solid #6b5630;border-radius:999px;padding:4px 11px;font:12.5px var(--serif,serif)}',
    '.oe-adm-btn:hover{border-color:#c9a86a;color:#c9a86a}',
    '.oe-adm-btn.on{background:#c9a86a;color:#171512;border-color:#c9a86a}',
    '.oe-adm-btn.danger:hover{border-color:#b05f52;color:#b05f52}',
    'body.oe-adm-on{padding-bottom:64px}',
    '.oe-adm-menu{position:fixed;z-index:9100;min-width:250px;max-width:360px;background:#1a1816;border:1px solid #6b5630;border-radius:8px;',
    ' box-shadow:0 10px 34px rgba(0,0,0,.6);padding:6px;font:13.5px/1.4 var(--serif,serif);color:#e9e2d4}',
    '.oe-adm-menu .oe-adm-head{padding:6px 10px 8px;color:#9b9183;font-size:12px;border-bottom:1px solid #2c2925;margin-bottom:4px}',
    '.oe-adm-menu .oe-adm-head b{display:block;color:#e9e2d4;font-weight:400;font-size:13.5px}',
    '.oe-adm-menu button{display:block;width:100%;text-align:left;background:none;border:0;color:#e9e2d4;padding:7px 10px;border-radius:5px;cursor:pointer;font:13.5px var(--serif,serif)}',
    '.oe-adm-menu button:hover{background:#2c2925;color:#c9a86a}',
    '.oe-adm-menu button.hide{color:#e0b36b}',
    '.oe-adm-menu button.unhide{color:#8fbf8a}',
    '.oe-adm-menu button small{display:block;color:#7d7466;font-size:11.5px}',
    '.oe-adm-tools-inline{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0 14px;padding:8px 10px;border:1px dashed #6b5630;border-radius:8px;font-size:12px;color:#9b9183}',
    '.oe-adm-tools-inline .oe-adm-tag{color:#c9a86a;letter-spacing:.18em;text-transform:uppercase;font-size:10.5px;margin-right:4px}',
    '.oe-adm-tools-inline .oe-adm-btn{padding:3px 10px;font-size:12px}',
    '.oe-adm-tools-inline .oe-adm-btn.hide{color:#e0b36b}',
    '.oe-adm-tools-inline .oe-adm-btn.unhide{color:#8fbf8a}',
    '.oe-adm-corner{position:absolute;top:8px;right:8px;z-index:5;cursor:pointer;background:#1f1a14;color:#e0b36b;border:1px solid #6b5630;border-radius:999px;',
    ' padding:1px 9px;font:11.5px var(--serif,serif);line-height:1.6}',
    '.oe-adm-corner:hover{border-color:#c9a86a;color:#c9a86a}',
    '.oe-adm-corner.unhide{color:#8fbf8a}',
    '.oe-adm-host{position:relative}',
    '[data-oe-hidden]{opacity:.38!important}',
    'a[data-oe-hidden],article[data-oe-hidden],.align-card[data-oe-hidden],.thread-content[data-oe-hidden]{outline:1px dashed #b05f52;outline-offset:3px}',
    'circle[data-oe-hidden]{stroke:#b05f52!important;stroke-width:2!important;stroke-dasharray:2 2;opacity:.55!important}',
    'text[data-oe-hidden]{fill:#b05f52!important;text-decoration:line-through}',
    'button.chip[data-oe-hidden]{text-decoration:line-through;border-style:dashed}',
    '.oe-adm-modal{position:fixed;inset:0;z-index:9200;background:rgba(10,9,8,.72);display:flex;align-items:center;justify-content:center;padding:20px}',
    '.oe-adm-dialog{width:min(560px,100%);max-height:90vh;overflow:auto;background:#1a1816;border:1px solid #6b5630;border-radius:10px;padding:24px 26px;color:#e9e2d4;font:14px/1.55 var(--serif,serif)}',
    '.oe-adm-dialog h2{font-weight:400;font-size:20px;margin:0 0 4px}',
    '.oe-adm-dialog p{color:#9b9183;margin:0 0 14px}',
    '.oe-adm-dialog input[type=password]{width:100%;padding:9px 11px;background:#121110;border:1px solid #6b5630;border-radius:6px;color:#e9e2d4;font:15px var(--serif,serif);margin-bottom:12px}',
    '.oe-adm-dialog .oe-adm-err{color:#b05f52;margin:0 0 10px;min-height:1.4em}',
    '.oe-adm-dialog .oe-adm-row{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}',
    '.oe-adm-list h3{font-weight:400;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:#c9a86a;margin:16px 0 6px}',
    '.oe-adm-list ul{list-style:none;padding:0;margin:0}',
    '.oe-adm-list li{display:flex;gap:10px;align-items:baseline;padding:6px 0;border-bottom:1px solid #2c2925}',
    '.oe-adm-list li span{flex:1}',
    '.oe-adm-list li small{color:#7d7466;display:block;font-size:12px}',
    '.oe-adm-list li i{font-style:normal;font-size:11px;padding:1px 7px;border-radius:999px;border:1px solid #2c2925;color:#9b9183}',
    '.oe-adm-list li i.add{color:#e0b36b;border-color:#6b5630}',
    '.oe-adm-list li i.del{color:#8fbf8a;border-color:#3d5a3a}',
    '.oe-adm-dialog textarea{width:100%;min-height:160px;background:#121110;color:#e9e2d4;border:1px solid #6b5630;border-radius:6px;padding:8px;font:12px/1.4 ui-monospace,Menlo,monospace}',
  ].join('\n');
  document.head.appendChild(style);

  function onReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn);
    else fn();
  }

  /* ---------- sign-in ---------- */
  if (!OE.isAdmin()) {
    onReady(function () {
      var modal = document.createElement('div');
      modal.className = 'oe-adm-modal';
      modal.innerHTML = '<form class="oe-adm-dialog" role="dialog" aria-label="Administrator sign-in">' +
        '<h2>Administrator sign-in</h2>' +
        '<p>Hide or restore events, linked nodes, and threads. Changes stay in a local draft on this browser until you export <code>hidden.js</code> and commit it.</p>' +
        '<p class="oe-adm-account-hint" hidden>Administrator accounts sign in on the <a href="account.html">account page</a> instead — the admin tools switch on by themselves.</p>' +
        (CFG.passwordHash ? '' : '<p class="oe-adm-err">No administrator password is set — run <code>python3 viz/tools/set_admin_password.py</code> first.</p>') +
        '<input type="text" name="username" value="administrator" autocomplete="username" hidden aria-hidden="true" tabindex="-1">' +
        '<input type="password" name="pw" autocomplete="current-password" placeholder="Password" aria-label="Password" autofocus>' +
        '<div class="oe-adm-err" aria-live="polite"></div>' +
        '<div class="oe-adm-row"><button type="button" class="oe-adm-btn" data-act="cancel">Cancel</button>' +
        '<button type="submit" class="oe-adm-btn on">Sign in</button></div></form>';
      document.body.appendChild(modal);
      var form = modal.querySelector('form'), err = modal.querySelector('.oe-adm-err'), input = modal.querySelector('input');
      function leave() {
        modal.remove();
        var u = new URL(location.href);
        if (u.searchParams.has('admin')) { u.searchParams.delete('admin'); history.replaceState(null, '', u.href); }
      }
      modal.querySelector('[data-act="cancel"]').addEventListener('click', leave);
      form.addEventListener('submit', function (ev) {
        ev.preventDefault();
        if (!CFG.passwordHash) { err.textContent = 'No password configured.'; return; }
        if (passwordHash(input.value) !== CFG.passwordHash) {
          err.textContent = 'That password is not right.';
          input.select();
          return;
        }
        lsSet(K.session, CFG.passwordHash);
        var u = new URL(location.href);
        u.searchParams.delete('admin');
        location.replace(u.href);
      });
      setTimeout(function () { input.focus(); }, 50);
      OE.me().then(function (m) {
        var hint = modal.querySelector('.oe-adm-account-hint');
        if (m && hint) hint.hidden = false;
      });
    });
    return;
  }

  /* ---------- signed in: the working list ---------- */
  var H = OE.hidden();   // effective state: draft if any, else published
  var list = { events: H.events.slice(), threads: H.threads.slice() };
  var reveal = H.reveal;
  if (!H.draft) {        // loaded after first paint (account sign-in): pick the draft up directly
    try {
      var early = JSON.parse(lsGet(K.draft) || 'null');
      if (early) list = { events: (early.events || []).slice(), threads: (early.threads || []).slice() };
    } catch (e) {}
  }

  function uniq(a) { var seen = {}; return a.filter(function (x) { if (seen[x]) return false; seen[x] = true; return true; }); }
  function sameSet(a, b) {
    if (a.length !== b.length) return false;
    var s = {}; a.forEach(function (x) { s[x] = true; });
    return b.every(function (x) { return s[x]; });
  }
  function isDraft() {
    return !sameSet(list.events, H.published.events) || !sameSet(list.threads, H.published.threads);
  }
  function eventHidden(id) { return list.events.indexOf(id) >= 0; }
  function threadHidden(key) { return list.threads.indexOf(key) >= 0; }

  /* A draft equal to the published list is no draft: once the export is
     committed and the page reloads, the "unpublished" note goes away. */
  if (H.draft && !isDraft()) lsDel(K.draft);

  /* The unfiltered corpus index site.js leaves for us (ids, titles, quote
     flags, thread keys) — present once the corpus has loaded on this page. */
  function raw() { return window.OE_RAW || null; }
  function rawEvent(id) { var r = raw(); return r ? r.byId[id] : null; }
  function rawThread(key) { var r = raw(); return r ? r.byKey[key] : null; }
  function membersOf(key) { var r = raw(); return r ? r.events.filter(function (e) { return e.keys.indexOf(key) >= 0; }) : []; }
  function linkedNodes(id) {
    var e = rawEvent(id); if (!e) return [];
    var out = [], seen = {};
    e.keys.forEach(function (k) {
      membersOf(k).forEach(function (o) { if (o.id !== id && !seen[o.id]) { seen[o.id] = true; out.push(o); } });
    });
    return out;
  }
  function eventLabel(id) {
    var e = rawEvent(id);
    return e ? (e.country + ' · ' + e.title) : id;
  }
  function threadLabel(key) {
    var k = rawThread(key);
    return k ? k.title : key;
  }

  function counts() {
    var r = raw();
    if (!r) return H.counts || { events: list.events.length, quotes: 0, threads: list.threads.length };
    var ev = {}; list.events.forEach(function (id) { ev[id] = true; });
    var th = {}; list.threads.forEach(function (k) { th[k] = true; });
    var hiddenEvents = r.events.filter(function (e) { return ev[e.id]; });
    var members = {};
    r.events.forEach(function (e) { if (!ev[e.id]) e.keys.forEach(function (k) { if (!th[k]) members[k] = (members[k] || 0) + 1; }); });
    var threadsGone = r.keys.filter(function (k) { return th[k.key] || !members[k.key]; }).length;
    var threadsEmptyBefore = r.keys.filter(function (k) { return !r.events.some(function (e) { return e.keys.indexOf(k.key) >= 0; }); }).length;
    return {
      events: hiddenEvents.length,
      quotes: hiddenEvents.filter(function (e) { return e.q; }).length,
      threads: Math.max(0, threadsGone - threadsEmptyBefore),
    };
  }

  function draftDiff() {
    var pub = H.published;
    return {
      added: list.events.filter(function (x) { return pub.events.indexOf(x) < 0; }).length +
             list.threads.filter(function (x) { return pub.threads.indexOf(x) < 0; }).length,
      removed: pub.events.filter(function (x) { return list.events.indexOf(x) < 0; }).length +
               pub.threads.filter(function (x) { return list.threads.indexOf(x) < 0; }).length,
    };
  }
  function diffLabel() {
    var d = draftDiff();
    return (d.added ? '+' + d.added : '') + (d.added && d.removed ? ' / ' : '') + (d.removed ? '−' + d.removed : '');
  }

  function payload() {
    return {
      version: 1,
      updated: new Date().toISOString(),
      counts: counts(),
      events: uniq(list.events).sort(),
      threads: uniq(list.threads).sort(),
    };
  }
  function fileText() {
    return '// One Earth — the published hide list. Every page loads this before it paints.\n' +
      '// Edited from the admin panel (sign in with ?admin=1, hide, then Export) —\n' +
      '// commit the exported file here to publish the change for every visitor.\n' +
      'window.OE_HIDDEN = ' + JSON.stringify(payload(), null, 2) + ';\n';
  }

  function saveAndReload(hashExtra) {
    list.events = uniq(list.events); list.threads = uniq(list.threads);
    if (isDraft()) lsSet(K.draft, JSON.stringify(payload()));
    else lsDel(K.draft);
    reload(hashExtra);
  }
  function reload(hashExtra) {
    var base = location.href.split('#')[0];
    var hash = location.hash.replace(/^#/, '');
    if (hashExtra) {
      var parts = hash ? hash.split('&').filter(function (p) { return p.indexOf(hashExtra.split('=')[0] + '=') !== 0; }) : [];
      parts.push(hashExtra);
      hash = parts.join('&');
    }
    location.replace(base + (hash ? '#' + hash : ''));
    location.reload();
  }

  /* ---------- actions ---------- */
  function hideEvent(id, extra) { if (!eventHidden(id)) list.events.push(id); saveAndReload(extra); }
  function hideEventAndNodes(id, extra) {
    [id].concat(linkedNodes(id).map(function (o) { return o.id; })).forEach(function (x) { if (!eventHidden(x)) list.events.push(x); });
    saveAndReload(extra);
  }
  function unhideEvent(id, extra) { list.events = list.events.filter(function (x) { return x !== id; }); saveAndReload(extra); }
  function hideThread(key, extra) { if (!threadHidden(key)) list.threads.push(key); saveAndReload(extra); }
  function hideThreadAndTellings(key, extra) {
    if (!threadHidden(key)) list.threads.push(key);
    membersOf(key).forEach(function (o) { if (!eventHidden(o.id)) list.events.push(o.id); });
    saveAndReload(extra);
  }
  function unhideThread(key, extra) { list.threads = list.threads.filter(function (x) { return x !== key; }); saveAndReload(extra); }

  /* The choices for one record. `extra` is a hash fragment to keep after the
     reload (e.g. the open event panel). */
  function itemsForEvent(id, extra) {
    var items = [];
    if (eventHidden(id)) {
      items.push({ cls: 'unhide', label: 'Unhide this event', run: function () { unhideEvent(id, extra); } });
      return items;
    }
    items.push({ cls: 'hide', label: 'Hide this event only', run: function () { hideEvent(id, extra); } });
    var nodes = linkedNodes(id).filter(function (o) { return !eventHidden(o.id); });
    if (nodes.length) {
      items.push({
        cls: 'hide', label: 'Hide this event and its ' + nodes.length + ' linked node' + (nodes.length === 1 ? '' : 's'),
        note: 'every telling of the same thread' + (nodes.length <= 3 ? ': ' + nodes.map(function (o) { return o.country; }).join(', ') : ''),
        run: function () { hideEventAndNodes(id, extra); },
      });
    }
    var e = rawEvent(id);
    (e ? e.keys : []).forEach(function (k) {
      if (threadHidden(k)) return;
      items.push({
        cls: 'hide', label: 'Hide the thread “' + threadLabel(k) + '” only',
        note: 'unlinks its ' + membersOf(k).length + ' tellings; they stay on the site',
        run: function () { hideThread(k, extra); },
      });
    });
    return items;
  }
  function itemsForThread(key, extra) {
    var items = [];
    if (threadHidden(key)) {
      items.push({ cls: 'unhide', label: 'Unhide this thread', run: function () { unhideThread(key, extra); } });
      return items;
    }
    var m = membersOf(key), live = m.filter(function (o) { return !eventHidden(o.id); });
    items.push({ cls: 'hide', label: 'Hide this thread only', note: 'its ' + m.length + ' tellings stay, unlinked', run: function () { hideThread(key, extra); } });
    items.push({ cls: 'hide', label: 'Hide this thread and all its ' + live.length + ' telling' + (live.length === 1 ? '' : 's'), run: function () { hideThreadAndTellings(key, extra); } });
    return items;
  }

  /* ---------- the popover menu ---------- */
  var menu = null;
  function closeMenu() { if (menu) { menu.remove(); menu = null; } }
  function openMenu(x, y, head, items, first) {
    closeMenu();
    menu = document.createElement('div');
    menu.className = 'oe-adm-menu';
    menu.setAttribute('role', 'menu');
    var html = '<div class="oe-adm-head">' + esc(head.kicker) + '<b>' + esc(head.title) + '</b></div>';
    var all = (first ? [first] : []).concat(items);
    all.forEach(function (it, i) {
      html += '<button type="button" role="menuitem" class="' + (it.cls || '') + '" data-i="' + i + '">' + esc(it.label) +
        (it.note ? '<small>' + esc(it.note) + '</small>' : '') + '</button>';
    });
    menu.innerHTML = html;
    document.body.appendChild(menu);
    var r = menu.getBoundingClientRect();
    menu.style.left = Math.max(8, Math.min(x, window.innerWidth - r.width - 8)) + 'px';
    menu.style.top = Math.max(8, Math.min(y, window.innerHeight - r.height - 8)) + 'px';
    menu.addEventListener('click', function (ev) {
      var b = ev.target.closest('button[data-i]');
      if (!b) return;
      ev.preventDefault(); ev.stopPropagation();
      var it = all[+b.getAttribute('data-i')];
      closeMenu();
      it.run();
    });
    var f = menu.querySelector("button"); if (f) f.focus({ preventScroll: true });
  }
  document.addEventListener('mousedown', function (ev) { if (menu && !menu.contains(ev.target)) closeMenu(); }, true);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closeMenu(); });
  window.addEventListener('scroll', closeMenu, { passive: true });

  /* ---------- the bar ---------- */
  var bar = null;
  function renderBar() {
    if (!bar) {
      bar = document.createElement('div');
      bar.className = 'oe-adm-bar';
      bar.setAttribute('role', 'region');
      bar.setAttribute('aria-label', 'Administrator tools');
      document.body.appendChild(bar);
      document.body.classList.add('oe-adm-on');
    }
    var draft = isDraft();
    bar.innerHTML = '<span class="oe-adm-tag">Admin</span>' +
      '<span class="oe-adm-info"><b>' + list.events.length + '</b> event' + (list.events.length === 1 ? '' : 's') + ' hidden · ' +
      '<b>' + list.threads.length + '</b> thread' + (list.threads.length === 1 ? '' : 's') + ' hidden' +
      (draft ? ' · <span class="oe-adm-draft">draft: ' + diffLabel() +
        (ACCOUNT ? ' unpublished — publish when ready' : ' unpublished — export hidden.js and commit it') + '</span>' : ' · published') + '</span>' +
      '<span class="oe-adm-tools">' +
      '<button type="button" class="oe-adm-btn' + (reveal ? ' on' : '') + '" data-act="reveal" aria-pressed="' + reveal + '">Show hidden</button>' +
      '<button type="button" class="oe-adm-btn" data-act="list">Hidden items…</button>' +
      (ACCOUNT ? '<button type="button" class="oe-adm-btn' + (draft ? ' on' : '') + '" data-act="publish">Publish to site</button>' : '') +
      '<button type="button" class="oe-adm-btn" data-act="export">Export hidden.js</button>' +
      '<button type="button" class="oe-adm-btn" data-act="copy">Copy</button>' +
      (draft ? '<button type="button" class="oe-adm-btn danger" data-act="discard">Discard draft</button>' : '') +
      '<button type="button" class="oe-adm-btn" data-act="signout">Sign out</button>' +
      '</span>';
    /* the bar wraps onto two rows on narrow screens: keep the page's last lines above it */
    document.body.style.paddingBottom = Math.max(64, bar.offsetHeight + 8) + 'px';
  }
  function barAction(act, btn) {
    if (act === 'reveal') {
      if (reveal) lsDel(K.reveal); else lsSet(K.reveal, '1');
      reload();
    } else if (act === 'list') {
      openList();
    } else if (act === 'export') {
      var blob = new Blob([fileText()], { type: 'text/javascript' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'hidden.js';
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
      flash(btn, 'Saved — put it at viz/hidden.js and commit');
    } else if (act === 'copy') {
      var text = fileText();
      var done = function () { flash(btn, 'Copied'); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () { openText(text); });
      else openText(text);
    } else if (act === 'discard') {
      if (confirm('Discard the unpublished draft and return to the published hide list?')) { lsDel(K.draft); reload(); }
    } else if (act === 'publish') {
      btn.disabled = true;
      btn.textContent = 'Publishing…';
      OE.api('api/admin/hidden', payload(), 'PUT').then(function () {
        lsDel(K.draft);
        reload();
      }, function (err) {
        btn.disabled = false;
        btn.textContent = 'Publish to site';
        alert('Publishing failed: ' + err.message);
      });
    } else if (act === 'signout') {
      lsDel(K.session); lsDel(K.reveal);
      if (ACCOUNT) OE.api('api/logout', {}).then(function () { reload(); }, function () { reload(); });
      else reload();
    }
  }
  function flash(btn, msg) {
    var was = btn.textContent;
    btn.textContent = msg;
    setTimeout(function () { btn.textContent = was; }, 2400);
  }

  /* ---------- dialogs: the hidden-items list, the raw text fallback ---------- */
  function dialog(html) {
    var modal = document.createElement('div');
    modal.className = 'oe-adm-modal';
    modal.innerHTML = '<div class="oe-adm-dialog" role="dialog">' + html + '</div>';
    document.body.appendChild(modal);
    modal.addEventListener('click', function (ev) { if (ev.target === modal || ev.target.closest('[data-act="close"]')) modal.remove(); });
    return modal;
  }
  function openText(text) {
    dialog('<h2>hidden.js</h2><p>Copy this into <code>viz/hidden.js</code> and commit it.</p>' +
      '<textarea readonly>' + esc(text) + '</textarea>' +
      '<div class="oe-adm-row" style="margin-top:12px"><button type="button" class="oe-adm-btn" data-act="close">Close</button></div>')
      .querySelector('textarea').select();
  }
  function listHTML() {
    var pub = H.published;
    function tag(kind, id) {
      var inPub = (kind === 'e' ? pub.events : pub.threads).indexOf(id) >= 0;
      return inPub ? '<i>published</i>' : '<i class="add">draft +</i>';
    }
    var html = (raw() ? '' : '<p>Open the timeline or tellings page for titles — the corpus is not loaded here.</p>') + '<div class="oe-adm-list">';
    html += '<h3>Threads · ' + list.threads.length + '</h3><ul>' + (list.threads.length ? list.threads.map(function (k) {
      return '<li><span>' + esc(threadLabel(k)) + '<small>' + esc(k) + '</small></span>' + tag('t', k) +
        '<button type="button" class="oe-adm-btn" data-unhide-thread="' + esc(k) + '">Unhide</button></li>';
    }).join('') : '<li><span>none</span></li>') + '</ul>';
    html += '<h3>Events · ' + list.events.length + '</h3><ul>' + (list.events.length ? list.events.map(function (id) {
      return '<li><span>' + esc(eventLabel(id)) + '<small>' + esc(id) + '</small></span>' + tag('e', id) +
        '<button type="button" class="oe-adm-btn" data-unhide-event="' + esc(id) + '">Unhide</button></li>';
    }).join('') : '<li><span>none</span></li>') + '</ul>';
    var gone = pub.events.filter(function (x) { return list.events.indexOf(x) < 0; }).map(function (id) { return ['e', id]; })
      .concat(pub.threads.filter(function (x) { return list.threads.indexOf(x) < 0; }).map(function (k) { return ['t', k]; }));
    if (gone.length) {
      html += '<h3>Restored in this draft · ' + gone.length + '</h3><ul>' + gone.map(function (g) {
        return '<li><span>' + esc(g[0] === 'e' ? eventLabel(g[1]) : threadLabel(g[1])) + '<small>' + esc(g[1]) + '</small></span><i class="del">draft −</i>' +
          '<button type="button" class="oe-adm-btn" data-rehide-' + (g[0] === 'e' ? 'event' : 'thread') + '="' + esc(g[1]) + '">Hide again</button></li>';
      }).join('') + '</ul>';
    }
    return html + '</div>';
  }
  function bindList(root) {
    root.addEventListener('click', function (ev) {
      var b = ev.target.closest('button[data-unhide-event],button[data-unhide-thread],button[data-rehide-event],button[data-rehide-thread]');
      if (!b) return;
      if (b.hasAttribute('data-unhide-event')) unhideEvent(b.getAttribute('data-unhide-event'));
      else if (b.hasAttribute('data-unhide-thread')) unhideThread(b.getAttribute('data-unhide-thread'));
      else if (b.hasAttribute('data-rehide-event')) hideEvent(b.getAttribute('data-rehide-event'));
      else hideThread(b.getAttribute('data-rehide-thread'));
    });
  }
  function openList() {
    bindList(dialog('<h2>Hidden items</h2>' + listHTML() +
      '<div class="oe-adm-row" style="margin-top:16px"><button type="button" class="oe-adm-btn" data-act="close">Close</button></div>'));
  }
  /* The account page renders the same list, with Publish and Discard, in its
     own panel (it loads the corpus skeleton first so the entries have titles). */
  window.OE_ADMIN = {
    listHTML: listHTML, bindList: bindList, isDraft: isDraft, diffLabel: diffLabel,
    publish: function (btn) { barAction('publish', btn); },
    discard: function () { barAction('discard'); },
  };

  /* ---------- page hooks: marks, corner buttons, inline toolbars ---------- */
  var passThrough = false;
  function reclick(el) {
    passThrough = true;
    try { el.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, view: window })); }
    finally { passThrough = false; }
  }
  function detailExtra() {
    var d = document.getElementById('detail');
    var id = d && d.getAttribute('data-id');
    return id ? 'e=' + encodeURIComponent(id) : null;
  }

  /* Timeline: an event dot or a thread chip — the menu first, the page's own
     click (open the panel, light the thread) behind an explicit item. */
  document.addEventListener('click', function (ev) {
    if (passThrough) return;
    var t = ev.target;
    if (!t || !t.closest) return;
    var dot = t.closest('circle.ev-dot[data-id]');
    if (dot) {
      ev.preventDefault(); ev.stopPropagation();
      var id = dot.getAttribute('data-id');
      openMenu(ev.clientX + 6, ev.clientY + 6, { kicker: 'event', title: eventLabel(id) }, itemsForEvent(id, 'e=' + encodeURIComponent(id)),
        { label: 'Open this event', run: function () { reclick(dot); } });
      return;
    }
    var chip = t.closest('button.chip[data-key]');
    if (chip) {
      ev.preventDefault(); ev.stopPropagation();
      var key = chip.getAttribute('data-key');
      openMenu(ev.clientX + 6, ev.clientY + 6, { kicker: 'thread', title: threadLabel(key) }, itemsForThread(key),
        { label: chip.classList.contains('active') ? 'Clear this thread on the timeline' : 'Light this thread on the timeline', run: function () { reclick(chip); } });
      return;
    }
    var corner = t.closest('.oe-adm-corner');
    if (corner) {
      ev.preventDefault(); ev.stopPropagation();
      var host = corner.parentNode;
      var extra = detailExtra();
      if (host.hasAttribute('data-id')) {
        var eid = host.getAttribute('data-id');
        openMenu(ev.clientX + 6, ev.clientY + 6, { kicker: host.classList.contains('align-card') ? 'linked node' : 'telling', title: eventLabel(eid) }, itemsForEvent(eid, extra));
      } else if (host.hasAttribute('data-key')) {
        var k = host.getAttribute('data-key');
        openMenu(ev.clientX + 6, ev.clientY + 6, { kicker: 'thread', title: threadLabel(k) }, itemsForThread(k, extra));
      }
      return;
    }
    var inline = t.closest('.oe-adm-tools-inline button[data-i]');
    if (inline) {
      ev.preventDefault(); ev.stopPropagation();
      var box = inline.closest('.oe-adm-tools-inline');
      var items = box.__items || [];
      var it = items[+inline.getAttribute('data-i')];
      if (it) it.run();
      return;
    }
    var barBtn = t.closest('.oe-adm-bar button[data-act]');
    if (barBtn) { ev.preventDefault(); barAction(barBtn.getAttribute('data-act'), barBtn); }
  }, true);

  function addCorner(host, label, hidden) {
    if (host.querySelector(':scope > .oe-adm-corner')) return;
    host.classList.add('oe-adm-host');
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'oe-adm-corner' + (hidden ? ' unhide' : '');
    b.textContent = hidden ? '↺ unhide' : '⊘ ' + label;
    host.appendChild(b);
  }
  function inlineTools(host, where, kicker, items) {
    var box = host.querySelector(':scope > .oe-adm-tools-inline');
    if (box) return;
    box = document.createElement('div');
    box.className = 'oe-adm-tools-inline';
    box.__items = items;
    box.innerHTML = '<span class="oe-adm-tag">Admin · ' + esc(kicker) + '</span>' + items.map(function (it, i) {
      return '<button type="button" class="oe-adm-btn ' + (it.cls || '') + '" data-i="' + i + '" title="' + esc(it.note || '') + '">' + esc(it.label) + '</button>';
    }).join('');
    if (where && where.parentNode === host) host.insertBefore(box, where.nextSibling);
    else host.insertBefore(box, host.firstChild);
  }

  function refresh() {
    /* marks (only meaningful while "show hidden" keeps hidden records on the page) */
    if (reveal) {
      var sel = 'circle.ev-dot[data-id], text.ev-label[data-for], .align-card[data-id], article.telling[data-id], button.chip[data-key], a.card[data-key], .thread-content[data-key]';
      Array.prototype.forEach.call(document.querySelectorAll(sel), function (el) {
        var id = el.getAttribute('data-id') || el.getAttribute('data-for');
        var key = el.getAttribute('data-key');
        var on = (id && eventHidden(id)) || (key && threadHidden(key));
        if (on) el.setAttribute('data-oe-hidden', '1'); else el.removeAttribute('data-oe-hidden');
      });
    }
    /* the open event panel (timeline) */
    var detail = document.getElementById('detail');
    if (detail && detail.classList.contains('open') && detail.getAttribute('data-id')) {
      var id = detail.getAttribute('data-id');
      inlineTools(detail, detail.querySelector('.d-rule'), 'this event', itemsForEvent(id, 'e=' + encodeURIComponent(id)));
      Array.prototype.forEach.call(detail.querySelectorAll('.align-card[data-id]'), function (card) {
        addCorner(card, 'hide node', eventHidden(card.getAttribute('data-id')));
      });
    }
    /* tellings: thread cards, the thread view, each telling */
    Array.prototype.forEach.call(document.querySelectorAll('a.card[data-key]'), function (card) {
      addCorner(card, 'hide', threadHidden(card.getAttribute('data-key')));
    });
    var thread = document.querySelector('.thread-content[data-key]');
    if (thread) {
      var key = thread.getAttribute('data-key');
      inlineTools(thread, thread.querySelector('h1.thread'), 'this thread', itemsForThread(key));
      Array.prototype.forEach.call(thread.querySelectorAll('article.telling[data-id]'), function (art) {
        addCorner(art, 'hide this telling', eventHidden(art.getAttribute('data-id')));
      });
    }
  }

  function start() {
    renderBar();
    refresh();
    var pending = false;
    new MutationObserver(function () {
      if (pending) return;
      pending = true;
      requestAnimationFrame(function () { pending = false; refresh(); });
    }).observe(document.body, { childList: true, subtree: true });
  }
  onReady(function () {
    if (!ACCOUNT) return start();
    /* an account is only trusted once the server confirms it this page load */
    OE.me().then(function (m) {
      if (m && m.features && m.features.admin) return start();
      lsDel(K.session);
    });
  });
})();
