// Cut the viz corpus into translation batch files under i18n/work/batches/.
// Rerunnable: wipes and regenerates batches + manifest from viz/data.js.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = new URL('../..', import.meta.url).pathname;
const OUT = path.join(ROOT, 'i18n/work/batches');
const CHAR_BUDGET = 70_000; // per batch, keeps Sonnet output well under output limits

let src = fs.readFileSync(path.join(ROOT, 'viz/data.js'), 'utf8');
src = src.slice(src.indexOf('window.WORLD =') + 14).trim().replace(/;\s*$/, '');
const W = JSON.parse(src);

fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const manifest = [];
function writeBatch(name, payload) {
  const file = `${name}.json`;
  const json = JSON.stringify(payload, null, 1);
  fs.writeFileSync(path.join(OUT, file), json);
  manifest.push({ file, chars: json.length });
}

// --- events: id + reader-facing prose only ---
const items = W.events.map(e => {
  const quoteEn = e.quote?.translation_en?.trim() || null;
  return {
    id: e.id,
    title_en: e.title?.en || '',
    date_display: e.date?.display || '',
    location: e.location || [],
    actors: e.actors || [],
    summary: e.summary_as_taught || '',
    framing: e.framing_notes || '',
    quote_en: quoteEn,
    // only shipped when no English rendering exists; agent translates it if
    // it is English source text, returns null if it's a native-language original
    quote_text: quoteEn ? null : (e.quote?.text?.trim() || null),
  };
});
let buf = [], bufChars = 0, n = 0;
const flush = () => {
  if (!buf.length) return;
  writeBatch(`events-${String(n++).padStart(3, '0')}`, { kind: 'events', events: buf });
  buf = []; bufChars = 0;
};
for (const it of items) {
  const c = JSON.stringify(it).length;
  if (bufChars + c > CHAR_BUDGET) flush();
  buf.push(it); bufChars += c;
}
flush();

// --- stance analytic texts (mined.stance[id].a) ---
let sBuf = {}, sChars = 0, sn = 0;
const sFlush = () => {
  if (!Object.keys(sBuf).length) return;
  writeBatch(`stance-${String(sn++).padStart(3, '0')}`, { kind: 'stance', analyses: sBuf });
  sBuf = {}; sChars = 0;
};
for (const [id, st] of Object.entries(W.mined.stance)) {
  if (!st.a) continue;
  if (sChars + st.a.length > CHAR_BUDGET) sFlush();
  sBuf[id] = st.a; sChars += st.a.length;
}
sFlush();

// --- align keys: shared-event titles + editorial notes ---
writeBatch('align-000', {
  kind: 'align',
  keys: W.alignKeys.map(k => ({ key: k.key, title: k.title, note: k.note || '' })),
});

// --- vocab: everything small that the UI names ---
const themes = new Set(); W.events.forEach(e => (e.themes || []).forEach(t => themes.add(t)));
writeBatch('vocab-000', {
  kind: 'vocab',
  countries: Object.fromEntries(W.countries.map(c => [c.code, c.name])),
  subjects: [...new Set(W.events.map(e => e.subject))],
  themes: [...themes].sort(),
  values: Object.fromEntries(Object.entries(W.mined.values).map(([k, v]) => [k, v.def])),
});

fs.writeFileSync(path.join(OUT, '..', 'manifest.json'), JSON.stringify({ batches: manifest }, null, 1));
const total = manifest.reduce((a, b) => a + b.chars, 0);
console.log(`${manifest.length} batches, ${(total / 1e6).toFixed(2)}M chars total`);
console.log(manifest.slice(0, 3), '...');
