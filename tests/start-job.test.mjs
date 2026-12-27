import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, readdirSync, writeFileSync, mkdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const start = join(import.meta.dirname, '..', 'hooks', 'start-job.sh');
const stop = join(import.meta.dirname, '..', 'hooks', 'end-of-job.sh');

function repo() {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-sj-'));
  execFileSync('git', ['init', '-q'], { cwd: dir });
  writeFileSync(join(dir, 'a.txt'), 'x');
  execFileSync('git', ['add', '.'], { cwd: dir });
  execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'init'], { cwd: dir });
  return dir;
}
const projectsList = join(mkdtempSync(join(tmpdir(), 'hippostack-pl-')), 'projects.txt');
const hook = (script, input) => spawnSync('bash', [script], {
  input: JSON.stringify(input), encoding: 'utf8', env: { ...process.env, HIPPOSTACK_PROJECTS: projectsList },
});

test('a /hippostack prompt opens a job: folder, active-job with start commit, context for the model', () => {
  const dir = repo();
  const r = hook(start, { cwd: dir, prompt: '/hippostack add dark mode' });
  assert.equal(r.status, 0, r.stderr);
  const active = readFileSync(join(dir, '.hippostack', 'active-job'), 'utf8').trim().split('\n');
  assert.match(active[0], /^\d{8}-\d{4}-add-dark-mode$/);
  assert.match(active[1], /^[0-9a-f]{40}$/);
  assert.ok(existsSync(join(dir, '.hippostack', 'evidence', active[0])));
  assert.match(r.stdout, /additionalContext/);
  assert.match(r.stdout, new RegExp(active[0]));
});

test('other prompts and an already-open job are left alone', () => {
  const dir = repo();
  hook(start, { cwd: dir, prompt: 'just a question' });
  assert.ok(!existsSync(join(dir, '.hippostack')));
  hook(start, { cwd: dir, prompt: '/hippostack first' });
  const first = readFileSync(join(dir, '.hippostack', 'active-job'), 'utf8');
  hook(start, { cwd: dir, prompt: '/hippostack second' });
  assert.equal(readFileSync(join(dir, '.hippostack', 'active-job'), 'utf8'), first);
});

test('stop is blocked when files changed but there is no test run or report; allowed when nothing changed', () => {
  const dir = repo();
  hook(start, { cwd: dir, prompt: '/hippostack change a' });
  let r = hook(stop, { cwd: dir });
  assert.ok(!r.stdout.includes('"block"'), 'nothing changed yet: allowed');
  writeFileSync(join(dir, 'a.txt'), 'changed');
  r = hook(stop, { cwd: dir });
  assert.ok(r.stdout.includes('"block"'), r.stdout);
  assert.match(r.stdout, /test run|results\.json/);
  assert.match(r.stdout, /report/);
});

test('a repo with no commits yet records "none" as the start commit', () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-sj-'));
  execFileSync('git', ['init', '-q'], { cwd: dir });
  hook(start, { cwd: dir, prompt: '/hippostack first job' });
  const lines = readFileSync(join(dir, '.hippostack', 'active-job'), 'utf8').trim().split('\n');
  assert.equal(lines.length, 2);
  assert.equal(lines[1], 'none');
});

test('the project list lives outside the repo (HIPPOSTACK_PROJECTS / ~/.claude/hippostack-projects.txt)', () => {
  const dir = repo();
  hook(start, { cwd: dir, prompt: '/hippostack list me' });
  assert.match(readFileSync(projectsList, 'utf8'), new RegExp(dir.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
});

const ignored = (cwd, p) => spawnSync('git', ['check-ignore', '-q', p], { cwd }).status === 0;

test('job files stay out of commits without touching the project .gitignore', () => {
  const dir = repo();
  writeFileSync(join(dir, '.git', 'info', 'exclude'), 'mine'); // no newline at the end
  hook(start, { cwd: dir, prompt: '/hippostack one' });
  assert.ok(!existsSync(join(dir, '.gitignore')));
  for (const p of ['mine', '.hippostack/secrets.md', '.hippostack/active-job', '.hippostack/evidence/x/report.md']) assert.ok(ignored(dir, p), p);
  assert.ok(!ignored(dir, '.hippostack/notebook.md'));
});

test('job files are ignored in a subfolder and in a worktree too', () => {
  const dir = repo();
  mkdirSync(join(dir, 'app'));
  hook(start, { cwd: join(dir, 'app'), prompt: '/hippostack one' });
  assert.ok(ignored(dir, 'app/.hippostack/secrets.md'));
  const wt = join(mkdtempSync(join(tmpdir(), 'hippostack-wt-')), 'wt');
  execFileSync('git', ['worktree', 'add', '-q', wt], { cwd: dir });
  hook(start, { cwd: wt, prompt: '/hippostack two' });
  assert.ok(ignored(wt, '.hippostack/secrets.md'));
});

test('a folder without git gets a .gitignore, so secrets are safe if git comes later', () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ng-'));
  hook(start, { cwd: dir, prompt: '/hippostack one' });
  assert.match(readFileSync(join(dir, '.gitignore'), 'utf8'), /^\.hippostack\/secrets\.md$/m);
});
