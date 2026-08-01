// Flag translated entries containing 3-4 digit numbers absent from their English source entry.
// Catches cross-contamination/fabrication of dates. Usage: node fidelity-numbers.mjs <lang>
import fs from 'node:fs';
import path from 'node:path';

const ROOT = new URL('../..', import.meta.url).pathname;
const lang = process.argv[2];
const BATCHES = path.join(ROOT, 'i18n/work/batches');
const OUT = path.join(ROOT, 'i18n/out', lang);

// Arabic-Indic (٠-٩) and Persian (۰-۹) numerals → ASCII, so native-script source dates count
const deIndic = t => t.replace(/[٠-٩]/g, c => String.fromCharCode(c.charCodeAt(0) - 0x0660 + 48))
                      .replace(/[۰-۹]/g, c => String.fromCharCode(c.charCodeAt(0) - 0x06F0 + 48));
const srcNums = s => {
  const t = deIndic(JSON.stringify(s)).replace(/(\d),(\d)/g, '$1$2'); // 8,848 → 8848
  const set = new Set(t.match(/\d{3,4}/g) || []);
  // expand year ranges incl. slash + decade forms: 1861–65, 1996/97, 478/7, 1930s-40s
  for (const m of t.matchAll(/(\d{3,4})s?\s*[–—/-]\s*(\d{1,2})s?(?!\d)/g)) {
    const full = m[1].slice(0, m[1].length - m[2].length) + m[2];
    if (full !== m[1]) set.add(full);
    if (m[0].includes('s')) set.add(full.replace(/\d$/, '0')); // 40s → 1940
  }
  // long numbers chunk differently across scripts (160,395 vs 16万零395) — accept tail chunks
  for (const m of t.matchAll(/\d{5,}/g)) {
    for (const k of [3, 4]) { const tail = m[0].slice(-k).replace(/^0+/, ''); if (tail.length >= 3) set.add(tail); }
  }
  if (t.includes('9/11')) set.add('911');
  // translators may render source scale-words in digits (90 trillion → 90 000 milliards;
  // "9–12 thousand km" → "9 000 à 12 000 km") — whitelist the expanded digit strings
  const addDigits = ds => { for (const d of ds.match(/\d{3,4}/g) || []) set.add(d); };
  // a computed value's CJK chunking splits at 万-boundaries (4887000 → 488万7000) — accept tail chunks too
  const addNum = v => {
    addDigits(v);
    if (v.length >= 5) for (const k of [3, 4]) { const tail = v.slice(-k).replace(/^0+/, ''); if (tail.length >= 3) addDigits(tail); }
  };
  const SCALE = { thousand: 1e3, mil: 1e3, million: 1e6, billion: 1e9, trillion: 1e12 };
  for (const m of t.matchAll(/(\d+(?:\.\d+)?)(?:\s*[–—-]\s*(\d+(?:\.\d+)?))?[\s-]*(?:(thousand|million|billion|trillion|mil|bn|tn)\b|(هزار))/gi)) {
    const scale = m[3] ? { bn: 1e9, tn: 1e12, ...SCALE }[m[3].toLowerCase()] : 1e3; // هزار = Persian "thousand"
    for (const b of [m[1], m[2]]) if (b) addNum(String(Math.round(parseFloat(b) * scale)));
  }
  // fr/es decimal-comma typography fuses source decimals ("4.887 million" → "4,887") — whitelist the fused form
  for (const m of t.matchAll(/(\d+)\.(\d{3})(?!\d)/g)) addDigits(m[1] + m[2]);
  // spelled-out English numbers rendered as digits by translators ("three hundred years" → 300年,
  // "sixteen thousand" → 1万6000): parse word-number runs, whitelist values + their CJK-chunk tails
  const WORD = { one:1, two:2, three:3, four:4, five:5, six:6, seven:7, eight:8, nine:9, ten:10,
    eleven:11, twelve:12, thirteen:13, fourteen:14, fifteen:15, sixteen:16, seventeen:17, eighteen:18,
    nineteen:19, twenty:20, thirty:30, forty:40, fifty:50, sixty:60, seventy:70, eighty:80, ninety:90 };
  // duration words render as digits in every target language ("a century-old essay" → 100年前,
  // "over two millennia" → 2000年) — treat them as scales; ordinals likewise ("four hundredth" → 400)
  const WSCALE = { hundred:100, hundredth:100, thousand:1e3, thousandth:1e3, million:1e6, millionth:1e6,
    billion:1e9, trillion:1e12, century:100, centuries:100, centenary:100, centennial:100,
    millennium:1e3, millennia:1e3 };
  // "two and a half centuries" → 250年; "half a millennium" → 500
  for (const m of t.matchAll(/(?:(one|two|three|four|five|six|seven|eight|nine|a) and a )?half[- ]a?[- ]?(centur|millenni)/gi)) {
    const n = { one:1, two:2, three:3, four:4, five:5, six:6, seven:7, eight:8, nine:9, a:1 }[(m[1] || '').toLowerCase()] || 0;
    addNum(String((n + 0.5) * (m[2].toLowerCase().startsWith('c') ? 100 : 1000)));
  }
  let cur = 0, any = false;
  const flushWords = () => {
    if (any && cur >= 100) addNum(String(cur));
    cur = 0; any = false;
  };
  for (const w of t.toLowerCase().split(/[^a-z]+/)) {
    if (WORD[w] != null) { cur += WORD[w]; any = true; }
    else if (WSCALE[w]) { cur = (cur || 1) * WSCALE[w]; any = true; }
    else flushWords();
  }
  flushWords();
  return set;
};
// Target-language typography is not fabrication. Join thousands groups only when a
// separator precedes exactly 3 digits (fr/es space·NBSP·dot, en comma) — so French/Spanish
// decimal commas ("26,6 millions") are left split into sub-3-digit fragments, not fused
// into fake numbers. CJK unit conversions (26.6 million → 2660万 / 2億) are stripped.
const outNums = s => {
  let t = JSON.stringify(s);
  const SEP = /(\d)[,.\u00A0\u202F\u2009 ](\d{3})(?!\d)/g;
  for (let prev = ''; prev !== t; ) { prev = t; t = t.replace(SEP, '$1$2'); }
  t = t.replace(/\d+(?:[.,]\d+)?[万亿億兆]/g, '');
  return new Set(t.match(/\d{3,4}/g) || []);
};
const flags = [];

for (const f of fs.readdirSync(BATCHES).filter(f => f.endsWith('.json'))) {
  let src, out;
  try {
    src = JSON.parse(fs.readFileSync(path.join(BATCHES, f), 'utf8'));
    out = JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8'));
  } catch { continue; }
  const pairs = [];
  if (src.events) src.events.forEach((e, i) => pairs.push([e.id, e, out.events?.[i]]));
  else if (src.analyses) Object.keys(src.analyses).forEach(k => pairs.push([k, src.analyses[k], out.analyses?.[k]]));
  else if (src.keys) src.keys.forEach((e, i) => pairs.push([e.key, e, out.keys?.[i]]));
  for (const [id, s, o] of pairs) {
    if (!o) continue;
    const extra = [...outNums(o)].filter(n => !srcNums(s).has(n));
    if (extra.length) flags.push(`${f} :: ${id} :: extra numbers [${extra.join(',')}]`);
  }
}
console.log(flags.length ? flags.join('\n') : 'CLEAN — no fabricated numbers found');
console.log(`(${flags.length} flagged entries)`);
