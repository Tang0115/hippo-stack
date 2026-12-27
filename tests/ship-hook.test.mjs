import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const hook = join(import.meta.dirname, '..', 'hooks', 'ask-before-ship.sh');

function hippostackProject() {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-proj-'));
  mkdirSync(join(dir, '.hippostack'));
  mkdirSync(join(dir, 'src', 'deep'), { recursive: true });
  return dir;
}

const run = (cwd, command) =>
  spawnSync('bash', [hook], {
    input: JSON.stringify({ cwd, tool_name: 'Bash', tool_input: { command } }),
    encoding: 'utf8',
  });
const asks = (r) => r.stdout.includes('"permissionDecision": "ask"') || r.stdout.includes('"permissionDecision":"ask"');

test('asks before shipping commands inside a hippostack project (and its subfolders)', () => {
  const dir = hippostackProject();
  for (const cmd of [
    'git push origin main',
    'git -C /x push',
    'cd app && git push --force-with-lease',
    'gh pr create --fill',
    'gh pr merge 12 --squash',
    'git merge hippostack/20261208-2000-x',
    'npm publish',
    'vercel deploy --prod',
    'npx netlify deploy --prod',
    'fly deploy',
    'firebase deploy',
    'wrangler deploy',
  ]) {
    const r = run(join(dir, 'src', 'deep'), cmd);
    assert.equal(r.status, 0, r.stderr);
    assert.ok(asks(r), `should ask for: ${cmd}\n${r.stdout}`);
  }
});

test('asks inside a hippostack job worktree', () => {
  const base = mkdtempSync(join(tmpdir(), 'wt-'));
  const wt = join(base, '.hippostack-worktrees', 'app', '20261208-2000-x');
  mkdirSync(wt, { recursive: true });
  assert.ok(asks(run(wt, 'git push -u origin hippostack/20261208-2000-x')));
});

test('stays silent for normal commands and outside hippostack projects', () => {
  const dir = hippostackProject();
  for (const cmd of ['git status', 'git commit -m "x"', 'npm test', 'echo "git push later"', 'gh pr view 3']) {
    assert.ok(!asks(run(dir, cmd)), `should not ask for: ${cmd}`);
  }
  assert.ok(!asks(run(mkdtempSync(join(tmpdir(), 'plain-')), 'git push')));
});
