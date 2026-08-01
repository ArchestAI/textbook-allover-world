// Validate translated batch files for a language: exists + parses + entry counts match source.
// Usage: node i18n/tools/validate.mjs <lang>   → prints "OK <n>/<total>" and lists bad files.
// Exit 0 when all valid, 1 otherwise.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = new URL('../..', import.meta.url).pathname;
const lang = process.argv[2];
if (!lang) { console.error('usage: validate.mjs <lang>'); process.exit(2); }

const BATCHES = path.join(ROOT, 'i18n/work/batches');
const OUT = path.join(ROOT, 'i18n/out', lang);

const count = o =>
  o.events ? o.events.length :
  o.analyses ? Object.keys(o.analyses).length :
  o.keys ? o.keys.length :
  (o.themes || o.countries) ? Object.keys(o.themes || {}).length + Object.keys(o.countries || {}).length +
    (o.subjects || []).length + Object.keys(o.values || {}).length :
  -1;

const files = fs.readdirSync(BATCHES).filter(f => f.endsWith('.json'));
const bad = [];
for (const f of files) {
  try {
    const src = JSON.parse(fs.readFileSync(path.join(BATCHES, f), 'utf8'));
    const out = JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8'));
    if (count(src) !== count(out)) { bad.push(`${f} (count ${count(out)} != ${count(src)})`); continue; }
  } catch (e) { bad.push(`${f} (${e.code || 'PARSE'})`); }
}
console.log(`${lang}: ${files.length - bad.length}/${files.length} valid`);
if (bad.length) { console.log('BAD: ' + bad.join(', ')); process.exit(1); }
