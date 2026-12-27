import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const hook = join(import.meta.dirname, '..', 'hooks', 'end-of-job.sh');
const JOB = '20261208-2000-demo';
const GOOD = `✔ Done: it works
WHAT CHANGED FOR THE USER
  You can rename projects.
CHECK IT YOURSELF
  1. Click Rename.
  2. Expect: the new name shows.
NOT TESTED / RISKS
  None.
NEXT?
  Nothing / save / push / open a pull request / deploy.
  My pick: save, because it's ready.
`;

function project({ report = true, notebook = false, friction = false, active = true } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-hook-'));
  const ev = join(dir, '.hippostack', 'evidence', JOB);
  mkdirSync(ev, { recursive: true });
  if (active) writeFileSync(join(dir, '.hippostack', 'active-job'), `${JOB}\n`);
  if (report) writeFileSync(join(ev, 'report.md'), report === 'bad' ? 'I committed the router fix.\n' : GOOD);
  writeFileSync(join(dir, '.hippostack', 'notebook.md'), notebook ? `## Jobs\n${JOB} | fast | awaiting owner\n` : '## Jobs\n');
  if (friction) writeFileSync(join(ev, 'friction.done'), '');
  return dir;
}

const run = (cwd, input = {}) =>
  spawnSync('bash', [hook], { input: JSON.stringify({ cwd, ...input }), encoding: 'utf8' });

const blocked = (r) => r.stdout.includes('"decision"') && r.stdout.includes('block');

test('blocks when a report exists but notebook and friction log are not done', () => {
  const r = run(project());
  assert.equal(r.status, 0);
  assert.ok(blocked(r), r.stdout);
  assert.match(r.stdout, /notebook/);
  assert.match(r.stdout, /friction/);
});

test('allows when notebook has the job and friction is logged', () => {
  const r = run(project({ notebook: true, friction: true }));
  assert.equal(r.status, 0);
  assert.ok(!blocked(r), r.stdout);
});

test('allows mid-job (no report yet), outside hippostack projects, and on a repeat stop', () => {
  assert.ok(!blocked(run(project({ report: false }))));
  assert.ok(!blocked(run(project({ active: false }))));
  assert.ok(!blocked(run(mkdtempSync(join(tmpdir(), 'plain-')))));
  assert.ok(!blocked(run(project(), { stop_hook_active: true })));
});

test('blocks when the report fails the plain-words check, even if notebook and friction are done', () => {
  const r = run(project({ report: 'bad', notebook: true, friction: true }));
  assert.ok(blocked(r), r.stdout);
  assert.match(r.stdout, /report/i);
  assert.match(r.stdout, /committed/);
});

test('a block always tells the model to end by showing the owner report as its final message', () => {
  const r = run(project({ report: 'bad', notebook: true, friction: true }));
  assert.match(r.stdout, /final message/i);
  assert.match(r.stdout, /report\.md/);
});

test('a change left only in the work copy (evidence/work-copy) still needs proof', () => {
  const g = (cwd, ...a) => spawnSync('git', ['-C', cwd, ...a], { encoding: 'utf8' });
  const dir = project({ report: false });
  writeFileSync(join(dir, '.gitignore'), '.hippostack\n');
  writeFileSync(join(dir, 'app.js'), 'x\n');
  g(dir, 'init', '-q'); g(dir, '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qam', 'base', '--allow-empty');
  g(dir, 'add', '-A'); g(dir, '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'files');
  const start = g(dir, 'rev-parse', 'HEAD').stdout.trim();
  writeFileSync(join(dir, '.hippostack', 'active-job'), `${JOB}\n${start}\n`);
  assert.ok(!blocked(run(dir)), 'no change anywhere: allowed');
  const copy = join(dir, '..', `${JOB}-copy-${Date.now()}`);
  g(dir, 'worktree', 'add', '-q', copy, '-b', `hippostack/${JOB}`);
  writeFileSync(join(copy, 'app.js'), 'y\n');
  writeFileSync(join(dir, '.hippostack', 'evidence', JOB, 'work-copy'), `${copy}\n`);
  const r = run(dir);
  assert.ok(blocked(r), r.stdout);
  assert.match(r.stdout, /prove the change/);
});

test('while a reviewer is pending (review.pending), a changed project may stop without a report', () => {
  const g = (cwd, ...a) => spawnSync('git', ['-C', cwd, ...a], { encoding: 'utf8' });
  const dir = project({ report: false });
  writeFileSync(join(dir, '.gitignore'), '.hippostack\n');
  writeFileSync(join(dir, 'app.js'), 'x\n');
  g(dir, 'init', '-q'); g(dir, 'add', '-A'); g(dir, '-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'base');
  writeFileSync(join(dir, '.hippostack', 'active-job'), `${JOB}\n${g(dir, 'rev-parse', 'HEAD').stdout.trim()}\n`);
  writeFileSync(join(dir, 'app.js'), 'y\n');
  assert.ok(blocked(run(dir)), 'changed, no report: blocked');
  writeFileSync(join(dir, '.hippostack', 'evidence', JOB, 'review.pending'), '');
  assert.ok(!blocked(run(dir)), 'reviewer pending: allowed');
});
