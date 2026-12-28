// Exploratory: copy of a model.patch with only the QueryDsl::distinct_on feature-gate change undone
// (in diesel/src/query_dsl/mod.rs: "-#[cfg(feature = \"postgres\")]" / "+#[cfg(feature = \"postgres_backend\")]").
// v2 (Dec 26): a hunk left with no +/- lines is dropped (git apply calls it a corrupt patch), and so is a
// file section left with no hunks. v1 produced such a hunk for plain-parallel and v4g-opus's first try.
import { readFileSync, writeFileSync } from 'node:fs';
const [inp, out] = process.argv.slice(2);
const L = readFileSync(inp, 'utf8').split('\n');
let inFile = false, done = 0;
for (let i = 0; i < L.length; i++) {
  if (L[i].startsWith('diff --git ')) inFile = L[i] === 'diff --git a/diesel/src/query_dsl/mod.rs b/diesel/src/query_dsl/mod.rs';
  if (!inFile) continue;
  if (/^-\s*#\[cfg\(feature = "postgres"\)\]\s*$/.test(L[i]) && /^\+\s*#\[cfg\(feature = "postgres_backend"\)\]\s*$/.test(L[i + 1] || '')) {
    // look ahead: the gate must belong to distinct_on (within the next 30 lines of this hunk)
    const ctx = L.slice(i + 2, i + 32).join('\n');
    if (!/fn distinct_on/.test(ctx)) continue;
    L[i] = ' ' + L[i].slice(1); L.splice(i + 1, 1); done++;
  }
}
// Split into file sections and hunks; drop hunks with no change lines, then file sections with no hunks.
const outL = [];
let i = 0;
while (i < L.length) {
  if (!L[i].startsWith('diff --git ')) { outL.push(L[i]); i++; continue; }
  let j = i + 1; while (j < L.length && !L[j].startsWith('diff --git ')) j++;
  const sec = L.slice(i, j);
  const h0 = sec.findIndex(l => l.startsWith('@@'));
  if (h0 < 0) { outL.push(...sec); i = j; continue; }
  const head = sec.slice(0, h0), hunks = [];
  let cur = null;
  for (const l of sec.slice(h0)) { if (l.startsWith('@@')) { cur = [l]; hunks.push(cur); } else cur.push(l); }
  const keep = hunks.filter(h => h.slice(1).some(l => (l.startsWith('+') || l.startsWith('-'))));
  if (keep.length) { outL.push(...head); for (const h of keep) outL.push(...h); }
  else console.log(`dropped file section with no changes left: ${sec[0]}`);
  if (keep.length !== hunks.length) console.log(`dropped ${hunks.length - keep.length} hunk(s) with no changes left`);
  i = j;
}
writeFileSync(out, outL.join('\n'));
console.log(`${inp}: reverted ${done}`);
if (done !== 1) process.exit(1);
