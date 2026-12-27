import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const script = join(import.meta.dirname, '..', 'drivers', 'report-check.mjs');
const check = (text) => {
  const f = join(mkdtempSync(join(tmpdir(), 'hippostack-rc-')), 'report.md');
  writeFileSync(f, text);
  return spawnSync('node', [script, f], { encoding: 'utf8' });
};
const good = `✔ Done: tasks can have due dates and there's a Due soon page
Lane: solo

WHAT CHANGED FOR THE USER
  You can give a task a due date. Late tasks say Overdue in red.

PROOF
  Recording: /x/.hippostack/evidence/20261209-1000-due/recording.webm   Screenshots: /x/.hippostack/evidence/20261209-1000-due/
  Everything you asked for: 6 of 6 done and proven

CHECK IT YOURSELF (about 2 min)
  1. Open a project and add a task with yesterday's date.
  2. Expect: it says Overdue in red.

NOT TESTED / RISKS
  Safari wasn't tried.

NEXT?
  Nothing / save / push / open a pull request / deploy.
  My pick: save, because it's ready. Which one?
`;

test('a plain report passes', () => {
  const r = check(good);
  assert.equal(r.status, 0, r.stdout);
});

test('jargon, raw dates, code and file names are sent back with line numbers', () => {
  const bad = good
    .replace("You can give a task a due date.", "I refactored the router and committed the fix to the main branch.")
    .replace("Late tasks say Overdue in red.", "Due dates are stored as 2026-12-11 in localStorage via `store.js`.");
  const r = check(bad);
  assert.equal(r.status, 1);
  for (const w of ['refactored', 'router', 'committed', 'branch', 'localStorage', '2026-12-11', '`store.js`']) {
    assert.match(r.stdout, new RegExp(w.replace(/[.`]/g, '\\$&')), `should flag ${w}`);
  }
  assert.match(r.stdout, /line \d+/);
});

test('missing sections are sent back', () => {
  const r = check('✔ Done: it works\n\nAll good.\n');
  assert.equal(r.status, 1);
  for (const s of ['WHAT CHANGED', 'CHECK IT YOURSELF', 'NOT TESTED', 'NEXT?', 'My pick']) assert.match(r.stdout, new RegExp(s.replace('?', '\\?')));
});

test('CHECK IT YOURSELF needs at least two numbered steps', () => {
  const r = check(good.replace("  1. Open a project and add a task with yesterday's date.\n  2. Expect: it says Overdue in red.\n", "  Try it out.\n"));
  assert.equal(r.status, 1);
  assert.match(r.stdout, /numbered steps/);
});
