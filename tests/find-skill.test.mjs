import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const script = join(import.meta.dirname, '..', 'drivers', 'find-skill.sh');

function fakeHome() {
  const home = mkdtempSync(join(tmpdir(), 'hippostack-fs-'));
  const g = join(home, '.claude', 'skills', 'gstack');
  mkdirSync(join(g, 'canary'), { recursive: true });
  writeFileSync(join(g, 'canary', 'SKILL.md'), 'x');
  mkdirSync(join(g, 'review', 'specialists'), { recursive: true });
  writeFileSync(join(g, 'review', 'specialists', 'security.md'), 'x');
  const p = join(home, '.claude', 'plugins', 'cache', 'cursor-plugins', 'pstack');
  for (const v of ['0.9.2', '0.15.50']) {
    mkdirSync(join(p, v, 'skills', 'statechart'), { recursive: true });
    writeFileSync(join(p, v, 'skills', 'statechart', 'SKILL.md'), v);
    mkdirSync(join(p, v, 'skills', 'poteto-mode', 'playbooks'), { recursive: true });
    writeFileSync(join(p, v, 'skills', 'poteto-mode', 'playbooks', 'perf-issue.md'), v);
  }
  return { home, g, p };
}
const run = (home, ...a) => spawnSync('bash', [script, ...a], { env: { ...process.env, HOME: home }, encoding: 'utf8' });

test('finds gstack skills and files, and the newest pstack version', () => {
  const { home, g, p } = fakeHome();
  assert.equal(run(home, 'gstack', 'canary').stdout.trim(), join(g, 'canary', 'SKILL.md'));
  assert.equal(run(home, 'gstack', 'review/specialists/security.md').stdout.trim(), join(g, 'review', 'specialists', 'security.md'));
  assert.equal(run(home, 'pstack', 'statechart').stdout.trim(), join(p, '0.15.50', 'skills', 'statechart', 'SKILL.md'));
  assert.equal(run(home, 'pstack', 'playbook:perf-issue').stdout.trim(), join(p, '0.15.50', 'skills', 'poteto-mode', 'playbooks', 'perf-issue.md'));
});

test('missing skill: exit 1 with a plain message', () => {
  const { home } = fakeHome();
  const r = run(home, 'gstack', 'cso');
  assert.equal(r.status, 1);
  assert.match(r.stdout, /MISSING gstack cso/);
});
