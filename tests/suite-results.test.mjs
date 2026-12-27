import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const driver = join(import.meta.dirname, '..', 'drivers', 'suite-results.mjs');

function run(raw) {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-suite-'));
  const rawFile = join(dir, 'raw.json');
  writeFileSync(rawFile, JSON.stringify(raw));
  const out = join(dir, 'suite', 'results.json');
  const r = spawnSync(process.execPath, [driver, rawFile, out], { encoding: 'utf8' });
  return { r, out };
}

const vitest = {
  testResults: [
    { name: '/p/a.test.ts', assertionResults: [
      { fullName: 'palette B1 shows the last three that apply', title: 'B1 shows the last three that apply', status: 'passed', ancestorTitles: ['palette'] },
      { fullName: 'palette E2 follows a selection change while open', title: 'E2 follows a selection change while open', status: 'failed', failureMessages: ['expected 2 to be 3'], ancestorTitles: ['palette'] },
      { fullName: 'palette unrelated old test', title: 'unrelated old test', status: 'passed', ancestorTitles: ['palette'] },
      { fullName: 'palette E9 skipped', title: 'E9 skipped', status: 'skipped', ancestorTitles: ['palette'] },
    ] },
  ],
};

test('suite-results: item-named tests become results, others ignored', () => {
  const { r, out } = run(vitest);
  assert.equal(r.status, 1, r.stderr);
  const res = JSON.parse(readFileSync(out, 'utf8')).results;
  assert.deepEqual(res.map((x) => [x.ruleId, x.pass]), [
    ['B1-shows-the-last-three-that-apply', true],
    ['E2-follows-a-selection-change-while-open', false],
  ]);
  assert.match(res[1].note, /expected 2 to be 3/);
});

test('suite-results: item id found in a describe block name', () => {
  const { r, out } = run({ testResults: [{ assertionResults: [
    { fullName: 'X1 phone width fits', title: 'fits', status: 'passed', ancestorTitles: ['X1 phone width'] },
  ] }] });
  assert.equal(r.status, 0, r.stderr);
  assert.equal(JSON.parse(readFileSync(out, 'utf8')).results[0].ruleId, 'X1-phone-width-fits');
});

test('suite-results: no item-named tests is an error, nothing written', () => {
  const { r, out } = run({ testResults: [{ assertionResults: [{ fullName: 'x', title: 'x', status: 'passed', ancestorTitles: [] }] }] });
  assert.equal(r.status, 2);
  assert.ok(!existsSync(out));
});

test('suite-results: several ids in one name, and quoted ids from it.each', () => {
  const { r, out } = run({ testResults: [{ assertionResults: [
    { title: 'B13 E1 leaves the group', status: 'passed', ancestorTitles: [] },
    { title: "'E3' 'by keyboard'", status: 'passed', ancestorTitles: [] },
  ] }] });
  assert.equal(r.status, 0, r.stderr);
  assert.deepEqual(JSON.parse(readFileSync(out, 'utf8')).results.map((x) => x.ruleId),
    ['B13-leaves-the-group', 'E1-leaves-the-group', 'E3-by-keyboard']);
});

test('suite-results: a map file ties plain test names to items, so ids stay out of the project', () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-suite-'));
  const rawFile = join(dir, 'raw.json');
  const out = join(dir, 'suite', 'results.json');
  const map = join(dir, 'items.tsv');
  writeFileSync(rawFile, JSON.stringify({ testResults: [{ assertionResults: [
    { fullName: 'menu closes on Escape', title: 'closes on Escape', status: 'passed', ancestorTitles: ['menu'] },
    { fullName: 'menu keeps order for drafts', title: 'keeps order for drafts', status: 'failed', failureMessages: ['boom'], ancestorTitles: ['menu'] },
    { fullName: 'menu old test', title: 'old test', status: 'passed', ancestorTitles: ['menu'] },
  ] }] }));
  writeFileSync(map, 'B1 E2\tcloses on Escape\nE3\tkeeps order for\n');
  let r = spawnSync(process.execPath, [driver, rawFile, out, map], { encoding: 'utf8' });
  assert.equal(r.status, 1, r.stderr);
  assert.deepEqual(JSON.parse(readFileSync(out, 'utf8')).results.map((x) => [x.ruleId, x.pass]), [
    ['B1-menu-closes-on-escape', true], ['E2-menu-closes-on-escape', true], ['E3-menu-keeps-order-for-drafts', false],
  ]);
  // A map line that matches no test is a mistake, not silence.
  writeFileSync(map, 'B1\tcloses on Escape\nE9\tno such test\n');
  r = spawnSync(process.execPath, [driver, rawFile, out, map], { encoding: 'utf8' });
  assert.equal(r.status, 2);
  assert.match(r.stderr, /E9.*no such test/);
});
