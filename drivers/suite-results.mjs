#!/usr/bin/env node
// Turn the project's own test run into hippostack proof. Reads a Vitest or Jest JSON report
// (`--reporter=json --outputFile=raw.json` / `--json --outputFile=raw.json`) and writes a
// results.json that trace.mjs reads: every test whose name (or describe block) starts with a
// brief item id (B1, E2, X1...) becomes one result, ruleId "<id>-<rest of the name>". A name
// that starts with several ids ("B13 E1 ...") gives one result per id; quotes around ids are fine.
// Better: leave ids out of the project's test names and pass a map file, one line per test or group
// of tests: "<ids><TAB><part of the test's full name>", e.g. "B1 E2<TAB>closes on Escape".
//   node suite-results.mjs <raw.json> <evidence>/suite/results.json [<evidence>/items.tsv]
// Exit 0 all pass, 1 some failed, 2 no item tests found or a map line matches none (nothing written).
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';

const [rawFile, out, mapFile] = process.argv.slice(2);
if (!rawFile || !out) {
  console.error('usage: node suite-results.mjs <raw.json> <out results.json> [<items.tsv>]');
  process.exit(2);
}
const raw = JSON.parse(readFileSync(rawFile, 'utf8'));
const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 80);
const ID = /(?:^|\s)['"`]?((?:[BEX]\d+\b['"`]?[\s,+&/]*)+)[\s.:)-]*/;

const map = !mapFile ? [] : readFileSync(mapFile, 'utf8').split('\n').filter((l) => l.trim()).map((l) => {
  const [ids, ...name] = l.split('\t');
  return { ids: ids.match(/[BEX]\d+/g) ?? [], name: name.join('\t').trim(), hits: 0 };
});
if (map.some((m) => !m.ids.length || !m.name)) {
  console.error('bad map line: each line is "<ids><TAB><part of the test name>"');
  process.exit(2);
}

const results = [];
for (const file of raw.testResults ?? []) {
  for (const a of file.assertionResults ?? []) {
    if (a.status !== 'passed' && a.status !== 'failed') continue;
    const names = [...(a.ancestorTitles ?? []), a.title ?? ''];
    const note = a.status === 'failed' ? { note: String(a.failureMessages?.[0] ?? '').split('\n')[0].slice(0, 300) } : {};
    const add = (id, rest) => results.push({ ruleId: `${id}-${slug(rest)}`, pass: a.status === 'passed', ...note, source: 'suite' });
    const full = names.join(' ');
    const mapped = map.filter((m) => full.includes(m.name));
    for (const m of mapped) m.hits += 1;
    if (mapped.length) {
      for (const id of new Set(mapped.flatMap((m) => m.ids))) add(id, full);
      continue;
    }
    const at = names.findIndex((n) => ID.test(n));
    if (at < 0) continue;
    const m = names[at].match(ID);
    const rest = [names[at].slice(m.index + m[0].length), ...names.slice(at + 1)].join(' ');
    for (const id of new Set(m[1].match(/[BEX]\d+/g))) add(id, rest);
  }
}
const unmatched = map.filter((m) => !m.hits);
if (unmatched.length) {
  console.error(`no test matches: ${unmatched.map((m) => `${m.ids.join(' ')} "${m.name}"`).join('; ')}`);
  process.exit(2);
}
if (!results.length) {
  console.error('no tests named with a brief item id (B1, E2, X1...); map tests to items in items.tsv, or start each name with its id');
  process.exit(2);
}
mkdirSync(dirname(out), { recursive: true });
writeFileSync(out, JSON.stringify({ summary: { source: 'suite', total: results.length }, results }, null, 2));
const failed = results.filter((r) => !r.pass);
console.log(`${results.length} item tests, ${failed.length} failing${failed.length ? ': ' + failed.map((r) => r.ruleId).join(', ') : ''}`);
process.exit(failed.length ? 1 : 0);
