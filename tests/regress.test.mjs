import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const root = join(import.meta.dirname, '..');
const regress = join(root, 'drivers', 'regress.mjs');
const harness = join(root, 'drivers', 'harness.mjs');

// A journey that needs no browser: records results through Evidence into HIPPOSTACK_EVIDENCE_DIR.
const journey = (pass) => `
import { Evidence } from ${JSON.stringify(harness)};
const ev = new Evidence(process.env.HIPPOSTACK_EVIDENCE_DIR ?? '/nonexistent');
ev.record('thing-works', ${pass}, 'from journey');
await ev.save();
`;

function project() {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-proj-'));
  mkdirSync(join(dir, '.hippostack', 'journeys'), { recursive: true });
  return dir;
}

test('reruns every past journey into the current job, reports failures, exits 1', () => {
  const dir = project();
  writeFileSync(join(dir, '.hippostack', 'journeys', '20261201-1000-a.mjs'), journey(true));
  writeFileSync(join(dir, '.hippostack', 'journeys', '20261202-1000-b.mjs'), journey(false));
  writeFileSync(join(dir, '.hippostack', 'journeys', '20261208-2000-now.mjs'), journey(true));

  const r = spawnSync('node', [regress, dir, '20261208-2000-now'], { encoding: 'utf8' });
  assert.equal(r.status, 1, r.stderr);

  const out = join(dir, '.hippostack', 'evidence', '20261208-2000-now', 'regression');
  const data = JSON.parse(readFileSync(join(out, 'regression.json'), 'utf8'));
  assert.deepEqual(data.summary, { journeys: 2, passed: 1, failed: 1, errored: 0, flaky: 0 });
  assert.deepEqual(
    data.journeys.map((j) => [j.name, j.status]),
    [['20261201-1000-a', 'pass'], ['20261202-1000-b', 'fail']],
  );
  assert.ok(existsSync(join(out, '20261201-1000-a', 'results.json')), 'per-journey evidence kept');
});

test('a journey that crashes counts as errored, not passed', () => {
  const dir = project();
  writeFileSync(join(dir, '.hippostack', 'journeys', '20261201-1000-x.mjs'), 'throw new Error("boom");');
  const r = spawnSync('node', [regress, dir, '20261208-2000-now'], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  const data = JSON.parse(readFileSync(
    join(dir, '.hippostack', 'evidence', '20261208-2000-now', 'regression', 'regression.json'), 'utf8'));
  assert.equal(data.summary.errored, 1);
  assert.match(data.journeys[0].note, /boom/);
});

test('no past journeys: exits 0 with zero counts', () => {
  const dir = project();
  const r = spawnSync('node', [regress, dir, '20261208-2000-now'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
});

test('a journey that fails then passes on retry is marked flaky, not passed', () => {
  const dir = project();
  const flag = join(dir, 'ran-once');
  writeFileSync(join(dir, '.hippostack', 'journeys', '20261201-1000-flaky.mjs'), `
import { existsSync, writeFileSync } from 'node:fs';
import { Evidence } from ${JSON.stringify(harness)};
const first = !existsSync(${JSON.stringify(flag)});
writeFileSync(${JSON.stringify(flag)}, '');
const ev = new Evidence(process.env.HIPPOSTACK_EVIDENCE_DIR);
ev.record('thing-works', !first, first ? 'failed first time' : 'passed on retry');
await ev.save();
`);
  const r = spawnSync('node', [regress, dir, '20261208-2000-now'], { encoding: 'utf8' });
  const data = JSON.parse(readFileSync(
    join(dir, '.hippostack', 'evidence', '20261208-2000-now', 'regression', 'regression.json'), 'utf8'));
  assert.equal(data.journeys[0].status, 'flaky');
  assert.equal(data.summary.flaky, 1);
  assert.equal(r.status, 1, 'flaky still needs attention');
});

test('--skip leaves out feature journeys the current job already ran', () => {
  const dir = project();
  writeFileSync(join(dir, '.hippostack', 'journeys', 'settings.mjs'), journey(false));
  writeFileSync(join(dir, '.hippostack', 'journeys', 'notes.mjs'), journey(true));
  writeFileSync(join(dir, '.hippostack', 'journeys', 'theme-menu.mjs'), journey(true));
  const r = spawnSync('node', [regress, dir, '20261208-2000-now', '--skip', 'settings,theme-menu'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const data = JSON.parse(readFileSync(
    join(dir, '.hippostack', 'evidence', '20261208-2000-now', 'regression', 'regression.json'), 'utf8'));
  assert.deepEqual(data.journeys.map((j) => j.name), ['notes']);
});
