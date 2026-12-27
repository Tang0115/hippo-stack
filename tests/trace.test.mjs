import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const root = join(import.meta.dirname, '..');
const trace = join(root, 'drivers', 'trace.mjs');
const handback = join(root, 'drivers', 'handback.mjs');
const JOB = '20261208-2100-dark';

function job({ plan, results }) {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-trace-'));
  const ev = join(dir, '.hippostack', 'evidence', JOB);
  mkdirSync(join(ev, 'settings'), { recursive: true });
  writeFileSync(join(ev, 'brief.md'), `GOAL: dark mode
BUILD
B1 Dark mode toggle in Settings
B2 Choice remembered after restart
EDGE CASES
E1 Menu already open when toggling
EXTRAS
X1 Follow system setting by default (extra)
`);
  writeFileSync(join(ev, 'plan.md'), plan);
  writeFileSync(join(ev, 'settings', 'results.json'), JSON.stringify({ summary: {}, results }));
  return { dir, ev };
}

test('trace: every item planned, tested and passing -> exit 0, table written', () => {
  const { dir, ev } = job({
    plan: 'STEPS\n1. toggle (B1, X1)\n2. persist (B2)\nTEST PLAN\nB1 B2 E1 X1 covered',
    results: [
      { ruleId: 'B1-toggle-shows', pass: true },
      { ruleId: 'B2-persists-after-restart', pass: true },
      { ruleId: 'E1-menu-open-toggle', pass: true },
      { ruleId: 'X1-follows-system', pass: true },
      { ruleId: 'click-outside-closes', pass: true },
    ],
  });
  const r = spawnSync('node', [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const t = JSON.parse(readFileSync(join(ev, 'trace.json'), 'utf8'));
  assert.deepEqual(t.items.map((i) => [i.id, i.status]), [['B1', 'pass'], ['B2', 'pass'], ['E1', 'pass'], ['X1', 'pass']]);
});

test('trace: item missing from plan, item with no test, failing item -> exit 1 with reasons', () => {
  const { dir, ev } = job({
    plan: 'STEPS\n1. toggle (B1)\nTEST PLAN\nB1 E1',
    results: [
      { ruleId: 'B1-toggle-shows', pass: true },
      { ruleId: 'E1-menu-open-toggle', pass: false, note: 'stacked' },
    ],
  });
  const r = spawnSync('node', [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  const t = JSON.parse(readFileSync(join(ev, 'trace.json'), 'utf8'));
  const by = Object.fromEntries(t.items.map((i) => [i.id, i.status]));
  assert.deepEqual(by, { B1: 'pass', B2: 'not-planned', E1: 'fail', X1: 'not-planned' });
  assert.match(r.stdout, /B2/);
});

test('trace: planned but never tested', () => {
  const { dir } = job({ plan: 'B1 B2 E1 X1', results: [{ ruleId: 'B1-x', pass: true }] });
  const r = spawnSync('node', [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stdout, /B2.*not-tested/);
});

test('trace: solo job (no plan) needs proof for B items only; a failing E test still blocks', () => {
  const { dir, ev } = job({ plan: '', results: [{ ruleId: 'B1-x', pass: true }, { ruleId: 'B2-y', pass: true }] });
  rmSync(join(ev, 'plan.md'));
  let r = spawnSync('node', [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stdout);
  const by = Object.fromEntries(JSON.parse(readFileSync(join(ev, 'trace.json'), 'utf8')).items.map((i) => [i.id, i.status]));
  assert.deepEqual(by, { B1: 'pass', B2: 'pass', E1: 'reported', X1: 'reported' });
  writeFileSync(join(ev, 'settings', 'results.json'), JSON.stringify({ results: [{ ruleId: 'B1-x', pass: true }, { ruleId: 'E1-z', pass: false }] }));
  r = spawnSync('node', [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 1);
  assert.match(r.stdout, /B2\s+not-tested/);
  assert.match(r.stdout, /E1\s+fail/);
});

const check = (text) => spawnSync('node', [handback], { input: text, encoding: 'utf8' });

test('handback: DONE with proof and items is accepted', () => {
  const r = check(`STATUS: DONE
ITEMS: B1 ✔ B2 ✔
PROOF:
$ npm test
12 passing
CHANGED: src/settings.ts
QUESTION:
GOT IN MY WAY: none`);
  assert.equal(r.status, 0, r.stdout);
});

test('handback: DONE without proof is rejected with the reason', () => {
  const r = check('STATUS: DONE\nITEMS: B1 ✔\nPROOF:\nCHANGED: a.ts\nGOT IN MY WAY: none');
  assert.equal(r.status, 1);
  assert.match(r.stdout, /PROOF/);
});

test('handback: missing STATUS or unknown status is rejected', () => {
  assert.equal(check('I finished everything, all good!').status, 1);
  assert.equal(check('STATUS: MOSTLY\nPROOF: x').status, 1);
});

test('handback: NEEDS DECISION must carry a question with a pick', () => {
  assert.equal(check('STATUS: NEEDS DECISION\nITEMS: B1 ✖\nPROOF: n/a\nQUESTION:').status, 1);
  assert.equal(check('STATUS: NEEDS DECISION\nITEMS: B1 ✖\nPROOF: n/a\nQUESTION: store theme in localStorage or a cookie? My pick: localStorage, because no server needs it.').status, 0);
});

test('handback: DONE with a failed item is rejected', () => {
  const r = check('STATUS: DONE\nITEMS: B1 ✔ E1 ✖ (stacks)\nPROOF:\n$ npm test\nok\nCHANGED: a.ts');
  assert.equal(r.status, 1);
  assert.match(r.stdout, /E1/);
});

test('handback: FINDINGS line for results not tied to an item is accepted', () => {
  const r = check('STATUS: DONE\nITEMS: B1 ✔\nPROOF:\n$ node j.mjs\n12 passed\nCHANGED: a.ts\nFINDINGS: look-tiny-target x3 (pre-existing); messy-menu-open ok\nGOT IN MY WAY: none');
  assert.equal(r.status, 0, r.stdout);
});

test('handback: over 300 words is sent back (long logs belong in a file)', () => {
  const log = Array.from({ length: 320 }, (_, i) => `line${i}`).join(' ');
  const r = check(`STATUS: DONE\nITEMS: B1 ✔\nPROOF:\n${log}\nCHANGED: a.ts`);
  assert.equal(r.status, 1);
  assert.match(r.stdout, /300 words/);
});

test('trace: solo job without plan.md counts every brief item as planned', () => {
  const { dir, ev } = job({ plan: '', results: [
    { ruleId: 'B1-toggle', pass: true }, { ruleId: 'B2-restart', pass: true },
    { ruleId: 'E1-menu-open', pass: true }, { ruleId: 'X1-system', pass: true },
  ] });
  rmSync(join(ev, 'plan.md'));
  const r = spawnSync(process.execPath, [trace, dir, JOB], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stdout);
});
