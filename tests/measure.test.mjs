import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const driver = join(import.meta.dirname, '..', 'drivers', 'measure.mjs');
const node = process.execPath;

function run(args, out) {
  const r = spawnSync(node, [driver, ...args, '--out', out, '--runs', '3', '--warmup', '0', '--', ...args.cmd], { encoding: 'utf8' });
  const file = (() => { try { return JSON.parse(readFileSync(out, 'utf8')); } catch { return null; } })();
  return { r, file };
}
const tmp = () => join(mkdtempSync(join(tmpdir(), 'hippostack-measure-')), 'perf', 'results.json');
const printing = (n) => Object.assign([], { cmd: [node, '-e', `console.log("heap ${n} MB")`] });

test('measure: number printed by the command under the target passes, with median/min/max', () => {
  const out = tmp();
  const args = Object.assign(['--id', 'B1-memory-under-50mb', '--under', '50', '--unit', 'MB', '--from-output'], printing(42));
  const { r, file } = run(args, out);
  assert.equal(r.status, 0, r.stderr + r.stdout);
  const [res] = file.results;
  assert.equal(res.ruleId, 'B1-memory-under-50mb');
  assert.equal(res.pass, true);
  assert.deepEqual([res.median, res.min, res.max, res.runs], [42, 42, 42, 3]);
  assert.match(res.note, /median 42 MB/);
});

test('measure: over the target fails, and other ids in the same file are kept', () => {
  const out = tmp();
  run(Object.assign(['--id', 'B1-a', '--under', '50', '--from-output'], printing(42)), out);
  const { r, file } = run(Object.assign(['--id', 'B2-b', '--under', '10', '--from-output'], printing(42)), out);
  assert.equal(r.status, 1);
  assert.deepEqual(file.results.map((x) => [x.ruleId, x.pass]), [['B1-a', true], ['B2-b', false]]);
});

test('measure: wall time by default; a failing command fails the item', () => {
  const out = tmp();
  const ok = run(Object.assign(['--id', 'B1-fast', '--under', '60000'], { cmd: [node, '-e', ''] }), out);
  assert.equal(ok.r.status, 0, ok.r.stderr);
  assert.ok(ok.file.results[0].median > 0);
  const bad = run(Object.assign(['--id', 'B1-fast', '--under', '60000'], { cmd: [node, '-e', 'process.exit(3)'] }), out);
  assert.equal(bad.r.status, 1);
  assert.equal(bad.file.results.length, 1);
  assert.match(bad.file.results[0].note, /exit 3/);
});

test('measure: --compare says whether the change beat the noise', () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-measure-'));
  const before = join(dir, 'before.json');
  writeFileSync(before, JSON.stringify({ results: [{ ruleId: 'B1-x', median: 100, min: 90, max: 110 }] }));
  const a = run(Object.assign(['--id', 'B1-x', '--under', '200', '--from-output', '--compare', before], printing(40)), join(dir, 'a.json'));
  assert.equal(a.file.results[0].vsBefore, 'better');
  const b = run(Object.assign(['--id', 'B1-x', '--under', '200', '--from-output', '--compare', before], printing(95)), join(dir, 'b.json'));
  assert.equal(b.file.results[0].vsBefore, 'no measurable difference');
});

test('measure: id must start with a brief item id', () => {
  const { r } = run(Object.assign(['--id', 'page-fast', '--under', '5'], printing(1)), tmp());
  assert.equal(r.status, 2);
});
