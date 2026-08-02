// Merge per-batch translation files into one viz-ready overlay per language.
// Usage: node i18n/tools/merge.mjs zh fr ...   (langs with complete out/<lang>/)
// Output: i18n/dist/<lang>.json — overlay keyed by event id, plus stance/align/vocab.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = new URL('../..', import.meta.url).pathname;
const BATCHES = path.join(ROOT, 'i18n/work/batches');
const DIST = path.join(ROOT, 'i18n/dist');
fs.mkdirSync(DIST, { recursive: true });

const sourceFiles = fs.readdirSync(BATCHES).filter(f => f.endsWith('.json'));

for (const lang of process.argv.slice(2)) {
  const dir = path.join(ROOT, 'i18n/out', lang);
  const overlay = { lang, events: {}, stance: {}, align: {}, vocab: null };
  let missing = [];
  for (const f of sourceFiles) {
    const p = path.join(dir, f);
    if (!fs.existsSync(p)) { missing.push(f); continue; }
    const o = JSON.parse(fs.readFileSync(p, 'utf8'));
    if (o.kind === 'events') {
      // Short field names — the schema viz/site.js applyOverlay() consumes.
      // q: the translated rendering of the quote — from quote_en when the
      // original was foreign-language, from quote_text when it was English.
      for (const e of o.events) {
        const t = {};
        if (e.title_en) t.title = e.title_en;
        if (e.date_display) t.date = e.date_display;
        if (e.location && e.location.length) t.loc = e.location;
        if (e.actors && e.actors.length) t.act = e.actors;
        if (e.summary) t.sum = e.summary;
        if (e.framing) t.fra = e.framing;
        const q = e.quote_en || e.quote_text;
        if (q) t.q = q;
        overlay.events[e.id] = t;
      }
    } else if (o.kind === 'stance') {
      Object.assign(overlay.stance, o.analyses);
    } else if (o.kind === 'align') {
      for (const k of o.keys) overlay.align[k.key] = { title: k.title, note: k.note };
    } else if (o.kind === 'vocab') {
      overlay.vocab = { countries: o.countries, subjects: o.subjects, themes: o.themes, values: o.values };
    }
  }
  if (missing.length) {
    console.error(`${lang}: INCOMPLETE — missing ${missing.length}: ${missing.join(', ')}`);
    process.exitCode = 1;
    continue;
  }
  const out = path.join(DIST, `${lang}.json`);
  fs.writeFileSync(out, JSON.stringify(overlay));
  JSON.parse(fs.readFileSync(out, 'utf8'));
  const events = Object.keys(overlay.events).length;
  console.log(`${lang}: ${events} events, ${Object.keys(overlay.stance).length} stance, ` +
    `${Object.keys(overlay.align).length} align, vocab ${overlay.vocab ? 'ok' : 'MISSING'} → ` +
    `${(fs.statSync(out).size / 1e6).toFixed(2)} MB`);
}
