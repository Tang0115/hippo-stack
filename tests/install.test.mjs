import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readdirSync, readlinkSync, realpathSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const root = realpathSync(join(import.meta.dirname, '..'));
const script = join(root, 'install.sh');
const skills = readdirSync(join(root, 'skills'));

const run = (home, ...args) =>
  spawnSync('bash', [script, ...args], { env: { ...process.env, HOME: home }, encoding: 'utf8' });

test('install twice links repo and every skill; uninstall removes only our links', () => {
  const home = mkdtempSync(join(tmpdir(), 'hippostack-home-'));
  const keep = join(home, '.claude', 'skills', 'someone-else');
  mkdirSync(keep, { recursive: true });

  for (let i = 0; i < 2; i++) {
    const r = run(home);
    assert.equal(r.status, 0, r.stderr);
  }
  assert.equal(readlinkSync(join(home, '.claude', 'hippostack')), root);
  for (const s of skills) {
    const link = join(home, '.claude', 'skills', s);
    assert.ok(lstatSync(link).isSymbolicLink(), `${s} not linked`);
    assert.equal(readlinkSync(link), join(root, 'skills', s));
  }

  const u = run(home, '--uninstall');
  assert.equal(u.status, 0, u.stderr);
  assert.ok(!existsSync(join(home, '.claude', 'hippostack')));
  for (const s of skills) assert.ok(!existsSync(join(home, '.claude', 'skills', s)));
  assert.ok(existsSync(keep), 'unrelated skill kept');
});

test('install refuses to overwrite a real folder with a hippostack skill name', () => {
  const home = mkdtempSync(join(tmpdir(), 'hippostack-home-'));
  const clash = join(home, '.claude', 'skills', 'hippostack-test');
  mkdirSync(clash, { recursive: true });
  const r = run(home);
  assert.notEqual(r.status, 0);
  assert.ok(lstatSync(clash).isDirectory() && !lstatSync(clash).isSymbolicLink(), 'real folder untouched');
});

test('--hooks merges hippostack hooks into settings once, keeps others; uninstall removes only ours', async () => {
  const { readFileSync, writeFileSync } = await import('node:fs');
  const home = mkdtempSync(join(tmpdir(), 'hippostack-home-'));
  mkdirSync(join(home, '.claude'), { recursive: true });
  const settingsPath = join(home, '.claude', 'settings.json');
  const other = { matcher: 'Bash', hooks: [{ type: 'command', command: 'other-guard' }] };
  writeFileSync(settingsPath, JSON.stringify({ model: 'opus', hooks: { PreToolUse: [other] } }, null, 2));

  for (let i = 0; i < 2; i++) assert.equal(run(home, '--hooks').status, 0);
  let s = JSON.parse(readFileSync(settingsPath, 'utf8'));
  assert.equal(s.model, 'opus');
  const ours = (ev) => (s.hooks[ev] ?? []).filter((h) => h._hippostack_source);
  assert.equal(ours('Stop').length, 1);
  assert.equal(ours('PreToolUse').length, 1);
  assert.match(ours('Stop')[0].hooks[0].command, /end-of-job\.sh/);
  assert.match(ours('PreToolUse')[0].hooks[0].command, /ask-before-ship\.sh/);
  assert.equal(ours('UserPromptSubmit').length, 1);
  assert.match(ours('UserPromptSubmit')[0].hooks[0].command, /start-job\.sh/);
  assert.ok(s.hooks.PreToolUse.some((h) => h.hooks[0].command === 'other-guard'), 'other hook kept');
  assert.ok(existsSync(`${settingsPath}.hippostack-bak`), 'backup written');

  assert.equal(run(home, '--uninstall').status, 0);
  s = JSON.parse(readFileSync(settingsPath, 'utf8'));
  assert.equal((s.hooks.Stop ?? []).filter((h) => h._hippostack_source).length, 0);
  assert.equal(s.hooks.PreToolUse.filter((h) => h._hippostack_source).length, 0);
  assert.ok(s.hooks.PreToolUse.some((h) => h.hooks[0].command === 'other-guard'));
});

test('--hooks also hides overlapping gstack/pstack skills from auto-use; uninstall restores', async () => {
  const { readFileSync, writeFileSync } = await import('node:fs');
  const home = mkdtempSync(join(tmpdir(), 'hippostack-home-'));
  mkdirSync(join(home, '.claude'), { recursive: true });
  const settingsPath = join(home, '.claude', 'settings.json');
  writeFileSync(settingsPath, JSON.stringify({ skillOverrides: { mine: 'off', review: 'off' } }));
  assert.equal(run(home, '--hooks').status, 0);
  let s = JSON.parse(readFileSync(settingsPath, 'utf8'));
  assert.equal(s.skillOverrides.qa, 'user-invocable-only');
  assert.equal(s.skillOverrides['gstack-ship'], 'user-invocable-only');
  assert.equal(s.skillOverrides.review, 'off', "owner's own choice kept");
  assert.equal(s.skillOverrides.mine, 'off');
  assert.equal(run(home, '--uninstall').status, 0);
  s = JSON.parse(readFileSync(settingsPath, 'utf8'));
  assert.equal(s.skillOverrides.qa, undefined);
  assert.equal(s.skillOverrides.review, 'off');
  assert.equal(s.skillOverrides.mine, 'off');
});
