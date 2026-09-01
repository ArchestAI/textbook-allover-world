/* One Earth — Browse Mode (a sideways phone) and Navigate Mode (a desktop).
   Loaded by index.html after site.js; wakes when the timeline hands over its
   world (window.OE_TL, set at the end of initTimeline) and the visitor presses
   the mode button — or arrives with #mode=browse, or chose the mode last time.

   Layout: countries fixed at the left · a sparse strip of event nodes in the
   centre that swipes/drags/scrolls through time · the axis at the bottom with
   the current year and the major periods (viz/periods.json, each visitor can
   hide some) · a half-screen reading panel at the right — the timeline's own
   #detail element, moved in here, with the same moment's other tellings
   grouped by thread and country.

   Density: "All events" (the default on a desktop) draws every event in the window —
   dots step into rows where they crowd and shrink where they crowd hard, the
   timeline's tiers at browse scale; "Highlights" keeps only each lane's most
   emphasised events, spaced apart. Zoom (pinch, Ctrl/⌘ + scroll, + −, the
   two buttons) narrows or widens the window of band space on screen. */
(function () {
  'use strict';
  var OE = window.OneEarth;
  if (!OE) return;
  var T = OE.t, nf = OE.nf, esc = OE.esc, fmtYear = OE.fmtYear;
  var COARSE = false;
  try { COARSE = matchMedia('(pointer: coarse)').matches || ('ontouchstart' in window && innerWidth < 950); } catch (e) {}
  var MODE_KEY = 'oe-tl-mode', OFF_KEY = 'oe-periods-off', DENS_KEY = 'oe-br-density';
  var ZOOM_MAX = 64;   // × the fitted window: about three years across a desktop screen in the modern band
  var NS = 'http://www.w3.org/2000/svg';

  var TL = null;              // the timeline's bridge
  var root = null, els = {};  // the overlay and its parts
  var active = false;
  var S = { cc: null, u0: 0, base: 0.12, zoom: 1, win: 0.12, sel: null, lanes: [], nodes: [], sw: 0, sh: 0, periods: null, off: {}, all: true };
  // desktops open on every event; a sideways phone, where the lanes are 20px
  // tall, opens on the highlights — either way the visitor's last choice wins
  try { var dens = localStorage.getItem(DENS_KEY); S.all = dens ? dens === 'all' : !COARSE; } catch (e) { S.all = !COARSE; }
  try { JSON.parse(localStorage.getItem(OFF_KEY) || '[]').forEach(function (id) { S.off[id] = true; }); } catch (e) {}

  function lsSet(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ---------- the mode button, on the page from the start ---------- */
  var modeBtn = document.createElement('button');
  modeBtn.type = 'button';
  modeBtn.className = 'tl-mode';
  modeBtn.textContent = COARSE ? T('Browse mode') : T('Navigate mode');
  modeBtn.disabled = true;
  var head = document.querySelector('.tl-head');
  if (head) head.appendChild(modeBtn);
  modeBtn.addEventListener('click', function () { enter(true); });

  /* ---------- time ---------- */
  function xOf(year) { return (TL.uOf(year) - S.u0) / S.win * S.sw; }
  function yearAt(px) { return TL.yearOf(S.u0 + px / S.sw * S.win); }
  function setU0(u, now) {
    S.u0 = clamp(u, 0, 1 - S.win);
    if (now) layout(); else scheduleLayout();
  }
  var raf = null;
  function scheduleLayout() { if (raf) return; raf = requestAnimationFrame(function () { raf = null; layout(); }); }
  function centreOn(year, animate) {
    var target = clamp(TL.uOf(year) - S.win / 2, 0, 1 - S.win);
    if (!animate) { setU0(target, true); return; }
    var from = S.u0, t0 = performance.now(), D = 380;
    (function step(now) {
      var t = Math.min(1, (now - t0) / D), k = 1 - Math.pow(1 - t, 3);
      setU0(from + (target - from) * k, true);
      if (t < 1) requestAnimationFrame(step);
    })(t0);
  }
  /* zoom: the window is the fitted one (S.base, from the stage width) over
     S.zoom; the year under px stays put, so a pinch or a wheel zooms into
     what it points at. zoom ≥ base keeps the window within all of history. */
  function setZoom(z, px, now) {
    var zoom = clamp(z, S.base, ZOOM_MAX), anchor = px == null ? S.sw / 2 : px;
    var uAt = S.u0 + anchor / S.sw * S.win;
    S.zoom = zoom; S.win = S.base / zoom;
    setU0(uAt - anchor / S.sw * S.win, now);
    syncZoomButtons();
  }
  function syncZoomButtons() {
    if (!els.zoomIn) return;
    els.zoomIn.disabled = S.zoom >= ZOOM_MAX - 1e-9;
    els.zoomOut.disabled = S.zoom <= S.base + 1e-9;
  }

  /* ---------- lanes: every event, or the highlights ---------- */
  var byLane = null;   // code -> events sorted by date.start
  function indexLanes() {
    byLane = {};
    TL.countries.forEach(function (c) { byLane[c.code] = []; });
    TL.events.forEach(function (e) { if (byLane[e.country]) byLane[e.country].push(e); });
    Object.keys(byLane).forEach(function (k) { byLane[k].sort(function (a, b) { return a.date.start - b.date.start; }); });
  }
  function lowerBound(arr, year) {
    var lo = 0, hi = arr.length;
    while (lo < hi) { var m = (lo + hi) >> 1; if (arr[m].date.start < year) lo = m + 1; else hi = m; }
    return lo;
  }
  /* every event in the window, a dot's width past each edge included */
  function laneEvents(code) {
    var arr = byLane[code], a = yearAt(-12), b = yearAt(S.sw + 12);
    var lo = lowerBound(arr, a), hi = lowerBound(arr, b + 1e-6), out = [];
    for (var i = lo; i < hi; i++) out.push({ e: arr[i], x: xOf(arr[i].date.start) });
    return out;
  }
  /* Highlights: the most emphasised events that keep a minimum distance apart */
  function pickSparse(cand, y, single) {
    cand.sort(function (p, q) { return (q.e.emphasis || 3) - (p.e.emphasis || 3) || p.x - q.x; });
    var gap = single ? 64 : 30, cap = single ? 60 : 14, picked = [];
    /* two passes: first with a wide spacing so the picks spread across the
       window (a crowded lane would otherwise spend its cap on the earliest
       of its equally emphasised events), then the ordinary spacing fills up */
    [Math.max(gap, S.sw / cap), gap].forEach(function (g) {
      for (var j = 0; j < cand.length && picked.length < cap; j++) {
        var c = cand[j], ok = picked.indexOf(c) < 0;
        for (var k = 0; ok && k < picked.length; k++) if (Math.abs(picked[k].x - c.x) < g) ok = false;
        if (ok) picked.push(c);
      }
    });
    picked.sort(function (p, q) { return p.x - q.x; });
    var rowH = S.sh / S.lanes.length;
    var base = single ? 6 : Math.min(4.5, rowH / 9), per = single ? 1.9 : Math.min(1.3, rowH / 30);
    picked.forEach(function (p) { p.y = y; p.r = base + (p.e.emphasis || 3) * per; });
    return picked;
  }
  /* All events: nothing is dropped. Where dots would overlap they step into
     rows above and below the lane line (0, +1, −1, +2, −2 …) and a crowded
     lane draws them smaller; when even the rows are full they overlap the
     row with the most room rather than vanish — zooming in spreads them. */
  function stackAll(cand, y, single) {
    cand.sort(function (p, q) { return p.x - q.x || (q.e.emphasis || 3) - (p.e.emphasis || 3); });
    var rowH = S.sh / S.lanes.length;
    var step = single ? 14 : clamp(rowH / 6, 5, 10);   // row pitch; the largest dot is half of it, so rows touch, never overlap
    var base = single ? 3 : step * 0.22, per = single ? 0.8 : step * 0.056;
    var per100 = cand.length / Math.max(1, S.sw / 100), scale = per100 > 12 ? 0.65 : per100 > 6 ? 0.85 : 1;
    var rmax = (base + 5 * per) * scale;
    var side = Math.max(0, Math.floor((rowH / 2 - rmax) / step)), order = [0];
    for (var k = 1; k <= side; k++) order.push(k, -k);
    /* dates are year-precise, so a lane's same-year events share one x and
       no zoom could part them; once a year is wider than a few dots, fan
       them out side by side inside that year's span instead */
    var slotW = 2 * rmax + 2;
    for (var g = 0; g < cand.length;) {
      var h = g + 1, start = cand[g].e.date.start;
      while (h < cand.length && cand[h].e.date.start === start) h++;
      var fit = Math.floor((xOf(start + 1) - xOf(start)) / slotW);
      if (h - g > 1 && fit > 1) for (var m = g; m < h; m++) cand[m].x = xOf(start) + ((m - g) % fit) * slotW;
      g = h;
    }
    var ends = {};                                   // row -> right edge of its last dot
    cand.forEach(function (p) {
      p.r = (base + (p.e.emphasis || 3) * per) * scale;
      var row = null, spare = order[0];
      for (var i = 0; i < order.length; i++) {
        var ri = order[i];
        if (ends[ri] === undefined || p.x - p.r > ends[ri] + 1) { row = ri; break; }
        if (ends[ri] < ends[spare]) spare = ri;
      }
      if (row === null) row = spare;
      ends[row] = p.x + p.r;
      p.y = y + row * step;
    });
    return cand;
  }
  function pickLane(code, y, single) {
    var cand = laneEvents(code);
    return S.all ? stackAll(cand, y, single) : pickSparse(cand, y, single);
  }
  function setDensity(all, quiet) {
    S.all = !!all;
    if (!quiet) lsSet(DENS_KEY, S.all ? 'all' : 'highlights');   // only a visitor's own choice is remembered
    Array.prototype.forEach.call(els.dens || [], function (b) { b.classList.toggle('on', (b.getAttribute('data-dens') === 'all') === S.all); });
    if (!quiet) layout();
  }

  function layout() {
    if (!active || !TL) return;
    var svg = els.stageSvg;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    svg.setAttribute('viewBox', '0 0 ' + S.sw + ' ' + S.sh);
    var single = !!S.cc;
    S.lanes = single ? [S.cc] : TL.countries.map(function (c) { return c.code; });
    var rowH = S.sh / S.lanes.length, lanesPicked = [];
    S.nodes = [];
    S.lanes.forEach(function (code, i) {
      var y = rowH * (i + 0.5), c = TL.cinfo[code];
      el('line', { x1: 0, y1: y, x2: S.sw, y2: y, class: 'br-lane', stroke: c.color, 'stroke-opacity': single ? .35 : .5 }, svg);
      var picked = pickLane(code, y, single);
      picked.forEach(function (p) {
        var lit = p.e.subject === 'literature';
        var dot = el('circle', {
          cx: p.x, cy: p.y, r: p.r, class: 'br-node' + (p.e.id === S.sel ? ' sel' : ''), 'data-id': p.e.id,
          fill: lit ? 'var(--bg)' : c.color, stroke: c.color, 'stroke-width': lit ? 2 : 0,
        }, svg);
        if (p.e.id === S.sel) dot.setAttribute('stroke', 'var(--ink)');
        p.el = dot;
        S.nodes.push(p);
      });
      lanesPicked.push(picked);
    });
    if (single || rowH >= 44) labelAll(lanesPicked, svg, single);
    if (!S.nodes.length) {
      var t = el('text', { x: S.sw / 2, y: S.sh / 2, 'text-anchor': 'middle', class: 'br-empty' }, svg);
      t.textContent = T('Nothing taught in these years — keep going.');
    }
    layoutAxis();
    updateHash();
  }
  /* labels: the most emphasised events first, each below or above its dot,
     never over another label or another lane's dots */
  function labelAll(lanesPicked, svg, single) {
    var cands = [], LH = 13;
    lanesPicked.forEach(function (picked) {
      var budget = single ? picked.length : 3;
      picked.slice().sort(function (p, q) { return (q.e.emphasis || 3) - (p.e.emphasis || 3); }).slice(0, budget).forEach(function (p) { cands.push(p); });
    });
    cands.sort(function (p, q) { return (q.e.emphasis || 3) - (p.e.emphasis || 3) || p.x - q.x; });
    var rects = [];
    cands.forEach(function (p) {
      var text = p.e.title.en || p.e.id, max = single ? 34 : 22;
      if (text.length > max) text = text.slice(0, max - 1) + '…';
      var w = text.length * 6.4, L = p.x - w / 2, R = p.x + w / 2;
      if (L < 2 || R > S.sw - 2) return;
      var baseline = null;
      [1, -1].some(function (side) {
        var y = p.y + side * (p.r + (single ? 15 : 11)) + (side > 0 ? 4 : 0), top = y - LH + 2, bot = y + 3;
        if (top < 0 || bot > S.sh) return false;
        var clash = rects.some(function (r) { return !(R < r.L || L > r.R || bot < r.top || top > r.bot); }) ||
          S.nodes.some(function (n) { return n !== p && n.x + n.r > L && n.x - n.r < R && n.y + n.r > top && n.y - n.r < bot; });
        if (clash) return false;
        rects.push({ L: L, R: R, top: top, bot: bot });
        baseline = y;
        return true;
      });
      if (baseline === null) return;
      var t = el('text', { x: p.x, y: baseline, 'text-anchor': 'middle', class: 'br-label' + (p.e.id === S.sel ? ' sel' : '') }, svg);
      t.textContent = text;
    });
  }

  /* ---------- the axis: ticks, periods, the cursor ---------- */
  var STEPS = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 250000, 500000, 1000000, 2000000, 5000000];
  /* ticks every ~80px of axis, each rounded to a step that suits the years
     under it — the band scale compresses deep time, so counting by years
     alone would stack a dozen labels on the first inch */
  function ticks() {
    var out = [], gap = Math.max(76, S.sw / 9), a = yearAt(0), b = yearAt(S.sw), last = null;
    for (var x = 0; x <= S.sw + 1; x += gap) {
      var lo = yearAt(Math.max(0, x - gap / 2)), hi = yearAt(Math.min(S.sw, x + gap / 2));
      var span = Math.max(1, hi - lo), step = STEPS[STEPS.length - 1];
      for (var i = 0; i < STEPS.length; i++) if (STEPS[i] >= span / 2) { step = STEPS[i]; break; }
      var y = Math.round(yearAt(Math.min(S.sw, x)) / step) * step;
      if (y < a || y > b || y === last) continue;
      out.push(y); last = y;
    }
    return out;
  }
  function periodList() {
    if (!S.periods) return [];
    var list = (S.cc ? S.periods[S.cc] : S.periods.global) || [];
    return list.filter(function (p) { return !S.off[p.id]; });
  }
  function periodName(p) { return (p.name && (p.name[OE.lang] || p.name.en)) || p.id; }
  function layoutAxis() {
    var svg = els.axisSvg, h = els.axis.clientHeight || 50, w = S.sw;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    svg.setAttribute('viewBox', '0 0 ' + w + ' ' + h);
    var a = yearAt(0), b = yearAt(w), bandH = 15, baseY = bandH + 3;
    periodList().forEach(function (p, i) {
      var to = p.to == null ? Infinity : p.to;
      if (p.from > b || to < a) return;
      var x1 = clamp(xOf(p.from), 0, w), x2 = clamp(to === Infinity ? w : xOf(to), 0, w);
      if (x2 - x1 < 2) return;
      var r = el('rect', { x: x1, y: 0, width: x2 - x1, height: bandH, class: 'br-period' + (i % 2 ? ' alt' : '') }, svg);
      r.addEventListener('click', function () { jumpToPeriod(p); });
      var name = periodName(p), fit = Math.floor((x2 - x1 - 8) / 6.3);
      if (fit >= 3) {
        if (name.length > fit) name = name.slice(0, Math.max(2, fit - 1)) + '…';
        var t = el('text', { x: x1 + 5, y: 11, class: 'br-period-label' }, svg);
        t.textContent = name;
      }
    });
    el('line', { x1: 0, y1: baseY, x2: w, y2: baseY, class: 'br-tick' }, svg);
    var cx = w / 2, cy = Math.round(yearAt(cx)), lastX = -1e9;
    ticks().forEach(function (v) {
      var x = xOf(v);
      if (x < 0 || x > w) return;
      el('line', { x1: x, y1: baseY, x2: x, y2: baseY + 6, class: 'br-tick' }, svg);
      if (x - lastX < 56 || Math.abs(x - cx) < 60) return;   // room for the label, and for the centre year
      lastX = x;
      var t = el('text', { x: x, y: h - 6, 'text-anchor': x < 30 ? 'start' : x > w - 30 ? 'end' : 'middle', class: 'br-tick-label' }, svg);
      t.textContent = fmtYear(v);
    });
    el('path', { d: 'M ' + (cx - 5) + ' ' + (baseY + 1) + ' L ' + (cx + 5) + ' ' + (baseY + 1) + ' L ' + cx + ' ' + (baseY + 8) + ' Z', class: 'br-cursor' }, svg);
    var lbl = el('text', { x: cx, y: h - 6, 'text-anchor': 'middle', class: 'br-cursor-label' }, svg);
    lbl.textContent = fmtYear(cy);
  }
  function jumpToPeriod(p) {
    var from = p.from, to = p.to == null ? TL.FULL[1] : p.to;
    var ua = TL.uOf(from), ub = TL.uOf(to);
    if (ub - ua <= S.win) centreOn((from + to) / 2, true);
    else { var target = ua, u0 = S.u0, t0 = performance.now(); (function step(now) { var t = Math.min(1, (now - t0) / 380), k = 1 - Math.pow(1 - t, 3); setU0(u0 + (target - u0) * k, true); if (t < 1) requestAnimationFrame(step); })(t0); }
  }
  function loadPeriods() {
    if (S.periods) { layoutAxis(); return; }
    fetch('periods.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
      S.periods = d || { global: [] };
      if (active) layoutAxis();
    }).catch(function () { S.periods = { global: [] }; });
  }

  /* ---------- the periods sheet ---------- */
  function openSheet() {
    var list = (S.periods && (S.cc ? S.periods[S.cc] : S.periods.global)) || [];
    var scope = S.cc ? TL.cinfo[S.cc].name : T('All countries');
    els.sheet.innerHTML = '<div class="br-card" role="dialog" aria-label="' + esc(T('Periods on the axis')) + '"><h2>' + esc(T('Periods on the axis')) + '</h2>' +
      '<div class="br-scope">' + esc(scope) + ' · ' + esc(T('untick a period to hide it on this browser')) + '</div>' +
      '<div class="br-list">' + (list.length ? list.map(function (p) {
        return '<label><input type="checkbox" data-pid="' + esc(p.id) + '"' + (S.off[p.id] ? '' : ' checked') + '><span>' + esc(periodName(p)) + '</span><small>' +
          esc(fmtYear(p.from) + ' – ' + (p.to == null ? T('now') : fmtYear(p.to))) + '</small></label>';
      }).join('') : '<p class="br-scope">' + esc(T('No periods are listed for this scope yet.')) + '</p>') + '</div>' +
      '<div class="br-row"><button type="button" class="br-btn" data-act="reset">' + esc(T('Show all')) + '</button><button type="button" class="br-btn on" data-act="close">' + esc(T('Done')) + '</button></div></div>';
    els.sheet.hidden = false;
  }
  function saveOff() { lsSet(OFF_KEY, JSON.stringify(Object.keys(S.off))); }

  /* ---------- the reading panel ---------- */
  var detailHome = null, detailNext = null;
  function detailEl() { return TL.detailEl; }
  function moveDetailIn() {
    var d = detailEl();
    if (d.parentNode === els.panel) return;
    detailHome = d.parentNode; detailNext = d.nextSibling;
    els.panel.appendChild(d);
  }
  function moveDetailBack() {
    var d = detailEl();
    if (detailHome && d.parentNode === els.panel) detailHome.insertBefore(d, detailNext);
  }
  function openNode(id, fromPanel) {
    var e = TL.byId[id];
    if (!e) return;
    S.sel = id;
    if (S.cc && e.country !== S.cc) setCountry(e.country, true);
    root.classList.add('panel-open');
    els.panel.hidden = false;
    resize();                              // the stage narrowed
    OE.prefetch(e.country);
    TL.openDetail(id, false);
    els.panel.scrollTop = 0;
    var x = xOf(e.date.start);
    if (fromPanel || x < 0 || x > S.sw) centreOn(e.date.start, true); else layout();
  }
  function closePanel() {
    S.sel = null;
    root.classList.remove('panel-open');
    els.panel.hidden = true;
    resize();
  }
  /* the detail panel's "same moment in other books": grouped by thread, then
     by country in lane order (index.html calls this instead of its flat grid) */
  window.OE_TL_LINKS = function (e) {
    if (!active) return null;
    var keys = TL.keysOf(e), html = '';
    keys.forEach(function (key) {
      var info = null;
      for (var i = 0; i < TL.alignKeys.length; i++) if (TL.alignKeys[i].key === key) { info = TL.alignKeys[i]; break; }
      var members = TL.membersOfKey(key).filter(function (o) { return o.id !== e.id; });
      if (!members.length) return;
      var byC = {};
      members.forEach(function (o) { (byC[o.country] = byC[o.country] || []).push(o); });
      html += '<section class="br-thread"><h3>' + esc(info && info.kind === 'spirit' ? T('The same spirit in other books') : T('The same moment in other books')) + '</h3>' +
        '<div class="br-thread-title">' + esc(info ? info.title : key) + '</div>' + (info && info.note ? '<p class="align-note">' + info.note + '</p>' : '') +
        '<ul class="br-links">' + TL.countries.filter(function (c) { return byC[c.code]; }).map(function (c) {
          return '<li><div class="br-link-c" style="color:' + c.color + '">' + esc(c.name) + '</div>' + byC[c.code].map(function (o) {
            return '<button type="button" class="align-card br-link" data-id="' + esc(o.id) + '" style="border-left-color:' + c.color + '">' +
              '<span class="ac-title">' + o.title.en + '</span><span class="ac-date">' + esc(o.date.display || fmtYear(o.date.start)) + '</span></button>';
          }).join('') + '</li>';
        }).join('') + '</ul>' +
        '<a class="epi-link" href="tellings.html#k=' + encodeURIComponent(key) + '">' + esc(T('read all {n} tellings side by side →', { n: nf(members.length + 1) })) + '</a></section>';
    });
    return html ? '<div class="d-align br-align">' + html + '</div>' : '';
  };
  window.OE_TL_OPENED = function (id) {   // index.html tells us what the panel shows now
    if (!active || id === S.sel) return;
    openNode(id, true);
  };

  /* ---------- countries ---------- */
  function setCountry(code, keepSel) {
    S.cc = code || null;
    if (!keepSel) S.sel = null;
    els.countries.classList.toggle('filtered', !!S.cc);
    Array.prototype.forEach.call(els.countries.querySelectorAll('button'), function (b) {
      b.classList.toggle('on', b.getAttribute('data-cc') === (S.cc || ''));
    });
    els.allBtn.classList.toggle('on', !S.cc);
    if (S.cc) OE.prefetch(S.cc);
    layout();
  }

  /* ---------- geometry ---------- */
  function resize() {
    if (!active) return;
    S.sw = Math.max(120, els.stage.clientWidth);
    S.sh = Math.max(80, els.stage.clientHeight);
    S.base = clamp(S.sw / 4200, 0.07, 0.3);
    setZoom(S.zoom, S.sw / 2, true);
  }

  /* ---------- input: swipe, drag, wheel, keys ---------- */
  var drag = null, pts = {}, pinch = null;   // pts: fingers on the stage; two of them pinch
  function stagePt(ev) { var r = els.stage.getBoundingClientRect(); return { x: ev.clientX - r.left, y: ev.clientY - r.top }; }
  function pinchGeom() {
    var ids = Object.keys(pts), a = pts[ids[0]], b = pts[ids[1]];
    return { d: Math.max(1, Math.hypot(a.x - b.x, a.y - b.y)), mx: (a.x + b.x) / 2 };
  }
  function onDown(ev) {
    if (ev.button != null && ev.button !== 0) return;
    if (ev.isPrimary) pts = {};                // a new gesture: forget any finger whose release was never seen
    pts[ev.pointerId] = stagePt(ev);
    try { els.stage.setPointerCapture(ev.pointerId); } catch (e) {}
    els.stage.classList.add('dragging');
    if (Object.keys(pts).length >= 2) {        // a second finger: the drag becomes a pinch
      var g = pinchGeom();
      drag = null;
      pinch = { d0: g.d, win0: S.win, uMid: S.u0 + g.mx / S.sw * S.win };
      return;
    }
    drag = { id: ev.pointerId, x0: ev.clientX, y0: ev.clientY, u0: S.u0, t0: performance.now(), moved: 0, vx: 0, lastX: ev.clientX, lastT: performance.now() };
  }
  function onMove(ev) {
    if (pts[ev.pointerId]) pts[ev.pointerId] = stagePt(ev);
    if (pinch) {
      if (Object.keys(pts).length < 2) return;
      var g = pinchGeom(), win = clamp(pinch.win0 * pinch.d0 / g.d, S.base / ZOOM_MAX, 1);
      S.zoom = S.base / win; S.win = win;
      setU0(pinch.uMid - g.mx / S.sw * win);   // the midpoint keeps its year, and pans with the fingers
      syncZoomButtons();
      return;
    }
    if (!drag || ev.pointerId !== drag.id) { if (!drag) hoverTip(ev); return; }
    var dx = ev.clientX - drag.x0, now = performance.now();
    drag.moved = Math.max(drag.moved, Math.abs(dx), Math.abs(ev.clientY - drag.y0));
    if (now - drag.lastT > 0) drag.vx = (ev.clientX - drag.lastX) / (now - drag.lastT);
    drag.lastX = ev.clientX; drag.lastT = now;
    setU0(drag.u0 - dx / S.sw * S.win);
  }
  function endPointer(ev) {
    delete pts[ev.pointerId];
    if (pinch && Object.keys(pts).length < 2) pinch = null;
    if (!Object.keys(pts).length) els.stage.classList.remove('dragging');
  }
  function onUp(ev) {
    endPointer(ev);
    if (!drag || ev.pointerId !== drag.id) return;
    var d = drag; drag = null;
    if (d.moved < 7 && performance.now() - d.t0 < 600) {
      var r = els.stage.getBoundingClientRect(), px = ev.clientX - r.left, py = ev.clientY - r.top, best = null, bd = 1e9;
      S.nodes.forEach(function (n) { var dd = Math.hypot(n.x - px, n.y - py); if (dd < bd) { bd = dd; best = n; } });
      if (best && bd <= Math.max(18, best.r + 10)) openNode(best.e.id, false);
      return;
    }
    var v = d.vx;   // momentum
    if (Math.abs(v) > 0.08) {
      (function step() {
        v *= 0.93;
        if (Math.abs(v) < 0.02 || drag) return;
        setU0(S.u0 - v * 16 / S.sw * S.win, true);
        requestAnimationFrame(step);
      })();
    }
  }
  function hoverTip(ev) {
    if (COARSE) return;
    var r = els.stage.getBoundingClientRect(), px = ev.clientX - r.left, py = ev.clientY - r.top, best = null, bd = 1e9;
    S.nodes.forEach(function (n) { var dd = Math.hypot(n.x - px, n.y - py); if (dd < bd) { bd = dd; best = n; } });
    if (best && bd <= best.r + 6) {
      els.tip.innerHTML = '<div class="tt-date">' + esc(best.e.date.display || fmtYear(best.e.date.start)) + '</div>' + best.e.title.en;
      els.tip.style.display = 'block';
      els.tip.style.left = Math.min(px + 14, S.sw - 270) + 'px';
      els.tip.style.top = Math.min(py + 14, S.sh - 60) + 'px';
    } else els.tip.style.display = 'none';
  }
  function wheelPx(v, mode) { return mode === 1 ? v * 16 : mode === 2 ? v * 100 : v; }   // lines / pages → pixels
  function onWheel(ev) {
    ev.preventDefault();
    if (ev.ctrlKey || ev.metaKey) {            // a trackpad pinch arrives as Ctrl + wheel
      var dy = clamp(wheelPx(ev.deltaY, ev.deltaMode), -40, 40);
      setZoom(S.zoom * Math.exp(-dy * 0.01), stagePt(ev).x);
      return;
    }
    var d = Math.abs(ev.deltaX) > Math.abs(ev.deltaY) ? ev.deltaX : ev.deltaY;
    setU0(S.u0 + wheelPx(d, ev.deltaMode) / S.sw * S.win * 0.9);
  }
  function onKey(ev) {
    if (!active) return;
    if (ev.target && /input|textarea|select/i.test(ev.target.tagName)) return;
    if (ev.key === 'Escape') { ev.preventDefault(); if (!els.sheet.hidden) els.sheet.hidden = true; else if (!els.panel.hidden) closePanel(); else exit(); }
    else if (ev.key === 'ArrowLeft' || ev.key === 'ArrowRight') { ev.preventDefault(); var dir = ev.key === 'ArrowLeft' ? -1 : 1, from = S.u0, target = clamp(from + dir * S.win / 2, 0, 1 - S.win), t0 = performance.now(); (function step(now) { var t = Math.min(1, (now - t0) / 300), k = 1 - Math.pow(1 - t, 3); setU0(from + (target - from) * k, true); if (t < 1) requestAnimationFrame(step); })(t0); }
    else if (ev.key === '+' || ev.key === '=') { ev.preventDefault(); setZoom(S.zoom * 1.5, null, true); }
    else if (ev.key === '-' || ev.key === '_') { ev.preventDefault(); setZoom(S.zoom / 1.5, null, true); }
    else if (ev.key === 'Home') { ev.preventDefault(); setU0(0, true); }
    else if (ev.key === 'End') { ev.preventDefault(); setU0(1, true); }
  }

  /* ---------- hash ---------- */
  var hashLock = false;
  function updateHash() {
    if (!active || hashLock) return;
    var parts = ['mode=browse'];
    if (S.cc) parts.push('bc=' + S.cc);
    if (S.sel) parts.push('e=' + encodeURIComponent(S.sel));
    history.replaceState(null, '', location.href.split('#')[0] + '#' + parts.join('&'));
  }

  /* ---------- build, enter, exit ---------- */
  function build() {
    if (root) return;
    root = document.createElement('div');
    root.className = 'br-root';
    root.hidden = true;
    root.setAttribute('role', 'region');
    root.setAttribute('aria-label', modeBtn.textContent);
    root.innerHTML =
      '<div class="br-top"><span class="br-mode"></span>' +
        '<button type="button" class="br-btn br-all on" data-cc="">' + esc(T('All countries')) + '</button>' +
        '<span class="br-seg" role="group"><button type="button" class="br-btn br-dens" data-dens="all">' + esc(T('All events')) + '</button>' +
          '<button type="button" class="br-btn br-dens" data-dens="hi">' + esc(T('Highlights')) + '</button></span>' +
        '<span class="br-hint">' + esc(COARSE ? T('swipe to move through time · tap a dot to read') : T('drag, scroll or press ← → to move through time · click a dot to read') + ' · ' + T('pinch or Ctrl + scroll to zoom')) + '</span>' +
        '<span class="br-zoom"><button type="button" class="br-btn br-zoom-out" aria-label="' + esc(T('Zoom out')) + '" title="' + esc(T('Zoom out')) + ' (−)">−</button>' +
          '<button type="button" class="br-btn br-zoom-in" aria-label="' + esc(T('Zoom in')) + '" title="' + esc(T('Zoom in')) + ' (+)">+</button></span>' +
        '<button type="button" class="br-btn br-periods">' + esc(T('Periods…')) + '</button>' +
        '<button type="button" class="br-btn br-exit">' + esc(T('← the full timeline')) + '</button></div>' +
      '<nav class="br-countries" aria-label="' + esc(T('Countries')) + '"></nav>' +
      '<div class="br-stage"><svg aria-hidden="true"></svg><div class="br-tip"></div></div>' +
      '<div class="br-axis"><svg aria-hidden="true"></svg></div>' +
      '<aside class="br-panel" hidden><button type="button" class="br-btn br-panel-x" aria-label="' + esc(T('close')) + '">×</button></aside>' +
      '<div class="br-sheet" hidden></div>' +
      '<div class="br-rotate"><div><span class="br-phone" aria-hidden="true">▭</span><p>' + esc(T('Turn your phone sideways to browse the timeline.')) + '</p>' +
        '<button type="button" class="br-btn br-exit">' + esc(T('← the full timeline')) + '</button></div></div>';
    document.body.appendChild(root);
    els.top = root.querySelector('.br-top');
    els.mode = root.querySelector('.br-mode');
    els.allBtn = root.querySelector('.br-all');
    els.countries = root.querySelector('.br-countries');
    els.stage = root.querySelector('.br-stage');
    els.stageSvg = els.stage.querySelector('svg');
    els.tip = root.querySelector('.br-tip');
    els.axis = root.querySelector('.br-axis');
    els.axisSvg = els.axis.querySelector('svg');
    els.panel = root.querySelector('.br-panel');
    els.sheet = root.querySelector('.br-sheet');
    els.mode.textContent = modeBtn.textContent;
    els.countries.innerHTML = TL.countries.map(function (c) {
      return '<button type="button" data-cc="' + c.code + '" style="--c:' + c.color + '"><i></i><span><b>' + esc(c.name) + '</b><br><small>' + esc(c.name_local || '') + '</small></span></button>';
    }).join('');
    els.countries.addEventListener('click', function (ev) {
      var b = ev.target.closest('button[data-cc]'); if (!b) return;
      var code = b.getAttribute('data-cc');
      setCountry(S.cc === code ? null : code);
    });
    els.allBtn.addEventListener('click', function () { setCountry(null); });
    els.dens = root.querySelectorAll('.br-dens');
    Array.prototype.forEach.call(els.dens, function (b) { b.addEventListener('click', function () { setDensity(b.getAttribute('data-dens') === 'all'); }); });
    setDensity(S.all, true);
    els.zoomIn = root.querySelector('.br-zoom-in'); els.zoomOut = root.querySelector('.br-zoom-out');
    els.zoomIn.addEventListener('click', function () { setZoom(S.zoom * 1.5, null, true); });
    els.zoomOut.addEventListener('click', function () { setZoom(S.zoom / 1.5, null, true); });
    root.querySelector('.br-periods').addEventListener('click', openSheet);
    Array.prototype.forEach.call(root.querySelectorAll('.br-exit'), function (b) { b.addEventListener('click', exit); });
    root.querySelector('.br-panel-x').addEventListener('click', closePanel);
    els.sheet.addEventListener('click', function (ev) {
      var act = ev.target.closest('[data-act]');
      if (act) {
        if (act.getAttribute('data-act') === 'reset') { S.off = {}; saveOff(); openSheet(); layoutAxis(); }
        else els.sheet.hidden = true;
        return;
      }
      if (ev.target === els.sheet) els.sheet.hidden = true;
    });
    els.sheet.addEventListener('change', function (ev) {
      var cb = ev.target.closest('input[data-pid]'); if (!cb) return;
      if (cb.checked) delete S.off[cb.getAttribute('data-pid')]; else S.off[cb.getAttribute('data-pid')] = true;
      saveOff(); layoutAxis();
    });
    els.stage.addEventListener('pointerdown', onDown);
    els.stage.addEventListener('pointermove', onMove);
    els.stage.addEventListener('pointerup', onUp);
    els.stage.addEventListener('pointercancel', function (ev) { endPointer(ev); drag = null; pinch = null; });
    els.stage.addEventListener('pointerleave', function () { els.tip.style.display = 'none'; });
    els.stage.addEventListener('wheel', onWheel, { passive: false });
    document.addEventListener('keydown', onKey);
    window.addEventListener('resize', function () { if (active) resize(); });
  }

  function enter(fromGesture) {
    if (!TL) return;
    build();
    active = true;
    root.hidden = false;
    document.body.classList.add('br-lock');
    moveDetailIn();
    lsSet(MODE_KEY, 'browse');
    // start where the timeline was looking — or on the event it had open
    var params = new URLSearchParams(decodeURIComponent(location.hash.slice(1)));
    var want = params.get('e') || detailEl().getAttribute('data-id');
    var bc = params.get('bc');
    S.sel = null;
    resize();
    if (bc && TL.cinfo[bc]) setCountry(bc, true);
    if (want && TL.byId[want]) { centreOn(TL.byId[want].date.start, false); openNode(want, false); }
    else {   // where the timeline was looking — its centre in band space, not in years
      var dom = TL.getDom();
      centreOn(TL.yearOf((TL.uOf(dom[0]) + TL.uOf(dom[1])) / 2), false);
    }
    loadPeriods();
    if (fromGesture && COARSE) {
      var doc = document.documentElement;
      var p = doc.requestFullscreen ? doc.requestFullscreen({ navigationUI: 'hide' }) : Promise.reject();
      p.then(function () { return screen.orientation && screen.orientation.lock ? screen.orientation.lock('landscape') : null; }).catch(function () {});
    }
  }
  function exit() {
    if (!active) return;
    active = false;
    root.hidden = true;
    document.body.classList.remove('br-lock');
    els.panel.hidden = true; root.classList.remove('panel-open');
    moveDetailBack();
    lsSet(MODE_KEY, null);
    try { if (screen.orientation && screen.orientation.unlock) screen.orientation.unlock(); } catch (e) {}
    if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(function () {});
    history.replaceState(null, '', location.href.split('#')[0] + (S.sel ? '#e=' + encodeURIComponent(S.sel) : ''));
    var tl = document.getElementById('timeline');
    if (tl) tl.scrollIntoView({ block: 'start' });
  }

  /* ---------- wake when the timeline is ready ---------- */
  function ready() {
    TL = window.OE_TL;
    if (!TL) return;
    indexLanes();
    modeBtn.disabled = false;
    var wanted = false;
    try {
      wanted = new URLSearchParams(decodeURIComponent(location.hash.slice(1))).get('mode') === 'browse' || localStorage.getItem(MODE_KEY) === 'browse';
    } catch (e) {}
    if (wanted) enter(false);
  }
  if (window.OE_TL) ready(); else document.addEventListener('oe-timeline-ready', ready);

  window.OE_BROWSE = { enter: enter, exit: exit, active: function () { return active; } };
})();
