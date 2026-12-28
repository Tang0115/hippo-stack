// Exploratory: copy of a model.patch with only the QueryDsl::distinct_on feature-gate change undone
// (in diesel/src/query_dsl/mod.rs: "-#[cfg(feature = \"postgres\")]" / "+#[cfg(feature = \"postgres_backend\")]").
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
writeFileSync(out, L.join('\n'));
console.log(`${inp}: reverted ${done}`);
if (done !== 1) process.exit(1);
