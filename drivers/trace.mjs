#!/usr/bin/env node
// hippostack traceability: every brief item (B1.., E1.., X1..) must appear in the plan, have at least
// one test result whose id starts with it (e.g. "B2-persists-after-restart"), and pass.
// Solo jobs (no plan.md) need proof for B items only: an untested E or X item is 'reported', not open.
//   node trace.mjs <project> <job-id>
// Writes <evidence>/trace.json. Exit 0 when every item passes, 1 otherwise.
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [project, jobId] = process.argv.slice(2);
if (!project || !jobId) {
  console.error('usage: node trace.mjs <project> <job-id>');
  process.exit(2);
}
const ev = join(project, '.hippostack', 'evidence', jobId);
const read = (f) => (existsSync(join(ev, f)) ? readFileSync(join(ev, f), 'utf8') : '');

const items = [];
for (const line of read('brief.md').split('\n')) {
  const m = line.match(/^\s*([BEX]\d+)\b[\s.:)-]*(.*)$/);
  if (m && !items.some((i) => i.id === m[1])) items.push({ id: m[1], text: m[2].trim() });
}
// Solo jobs have no plan.md: every brief item counts as planned.
const hasPlan = existsSync(join(ev, 'plan.md'));
const planned = new Set(read('plan.md').match(/\b[BEX]\d+\b/g) ?? []);

// Every results.json under the job's evidence, except the safety net (old features).
function resultFiles(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).flatMap((name) => {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) return name === 'regression' ? [] : resultFiles(p);
    return name === 'results.json' ? [p] : [];
  });
}
const results = resultFiles(ev).flatMap((f) => JSON.parse(readFileSync(f, 'utf8')).results ?? []);

const traced = items.map(({ id, text }) => {
  const mine = results.filter((r) => new RegExp(`^${id}(?:-|$)`).test(r.ruleId));
  const status = hasPlan && !planned.has(id) ? 'not-planned'
    : mine.length === 0 ? (!hasPlan && !id.startsWith('B') ? 'reported' : 'not-tested')
    : mine.some((r) => !r.pass) ? 'fail'
    : 'pass';
  const failed = mine.filter((r) => !r.pass).map((r) => `${r.ruleId}: ${r.note ?? ''}`.trim());
  return { id, text, status, tests: mine.length, failed };
});

writeFileSync(join(ev, 'trace.json'), JSON.stringify({ items: traced }, null, 2));
for (const t of traced) console.log(`${t.id.padEnd(4)} ${t.status.padEnd(12)} ${t.text}`);
const open = traced.filter((t) => t.status !== 'pass' && t.status !== 'reported');
if (!items.length) console.log('no numbered items found in brief.md');
process.exit(items.length && open.length === 0 ? 0 : 1);
