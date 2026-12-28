import { readFileSync, writeFileSync } from 'node:fs';
const D = '/root/swebp/rb-explore';
const a = JSON.parse(readFileSync('/root/swebp/rb-bench56/arms.json', 'utf8'));
const out = {};
const src = { 'plain': 'plain', 'v4g': 'tstack-v4g', 'v4go': 'tstack-v4g-opus' };
for (const [p, s] of Object.entries(src)) for (let i = 1; i <= 5; i++)
  out[`${p}-x${i}`] = { ...a[s], home: a[s].home || s, note: `exploratory repeat ${i}/5 of ${s} on dsl-2.1.0 (Dec 26, separate from the benchmark): same config as ${s}` };
writeFileSync(`${D}/arms.json`, JSON.stringify(out, null, 2));
let s = readFileSync(`${D}/bin/run-all.mjs`, 'utf8');
const A = "const AGENTS = Number(arg('--agents', 3)), GRADERS = Number(arg('--graders', 1));\n";
const B = "    if (Date.now() < pausedUntil) { await new Promise(r => setTimeout(r, 30e3)); continue; }\n";
if (!s.includes(A) || !s.includes(B)) { console.log('anchor missing'); process.exit(1); }
s = s.replace(A, A + "const CAPF = process.env.AGENTS_CAP_FILE;\nconst capNow = () => { if (!CAPF) return AGENTS; try { const n = parseInt(readFileSync(CAPF, 'utf8'), 10); return n > 0 ? Math.min(n, AGENTS) : AGENTS; } catch { return AGENTS; } };\n");
s = s.replace(B, B + "    if (running >= capNow()) { await new Promise(r => setTimeout(r, 30e3)); continue; }\n");
writeFileSync(`${D}/bin/run-all.mjs`, s);
console.log(Object.keys(out).join(' '));
