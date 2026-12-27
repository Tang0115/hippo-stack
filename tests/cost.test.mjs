import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const cost = join(import.meta.dirname, '..', 'drivers', 'cost.mjs');
const JOB = '20261208-2200-dark';
const line = (id, model, at, usage) => JSON.stringify({ type: 'assistant', timestamp: at, message: { id, model, usage } });

function setup() {
  const base = mkdtempSync(join(tmpdir(), 'hippostack-cost-'));
  const dir = join(base, 'app.one');
  const ev = join(dir, '.hippostack', 'evidence', JOB);
  mkdirSync(ev, { recursive: true });
  return { dir, ev, config: join(base, 'config') };
}

test('cost adds up every request of the job, manager and helpers, from the session logs', () => {
  const { dir, ev, config } = setup();
  const logs = join(config, 'projects', dir.replace(/[^A-Za-z0-9]/g, '-'));
  mkdirSync(join(logs, 's1', 'subagents'), { recursive: true });
  const during = new Date(2026, 11, 8, 22, 5).toISOString();
  const before = new Date(2026, 11, 8, 21, 0).toISOString();
  writeFileSync(join(logs, 's1.jsonl'), [
    line('old', 'claude-opus-5-5', before, { input_tokens: 9e6, output_tokens: 9e6 }),
    line('m1', 'claude-opus-5-5', during, { input_tokens: 1e6, output_tokens: 1 }),
    // the same request is logged again as it streams: count it once, with its last numbers
    line('m1', 'claude-opus-5-5', during, { input_tokens: 1e6, output_tokens: 1e5, cache_read_input_tokens: 1e6, cache_creation_input_tokens: 1e6 }),
    'not json',
  ].join('\n'));
  writeFileSync(join(logs, 's1', 'subagents', 'agent-a.jsonl'),
    line('h1', 'claude-sonnet-5-5', during, { input_tokens: 1e6, output_tokens: 1e6 }));
  const r = spawnSync('node', [cost, dir, JOB], { encoding: 'utf8', env: { ...process.env, CLAUDE_CONFIG_DIR: config } });
  assert.equal(r.status, 0, r.stderr);
  const c = JSON.parse(readFileSync(join(ev, 'cost.json'), 'utf8'));
  assert.equal(c.byModel.opus.calls, 1);
  assert.equal(c.byModel.opus.tokens, 3100000);
  assert.equal(c.helpers, 1);
  assert.equal(c.totalTokens, 5100000);
  // opus 4 + 0.1*20 + 0.4 + 5 = 11.4 ; sonnet 2 + 10 = 12
  assert.equal(c.estimateUsd, 23.4);
  assert.match(r.stdout, /5\.1M tokens/);
  assert.match(r.stdout, /1 helper/);
});

test('cost says so when there is no session log, instead of guessing', () => {
  const { dir, ev, config } = setup();
  const r = spawnSync('node', [cost, dir, JOB], { encoding: 'utf8', env: { ...process.env, CLAUDE_CONFIG_DIR: config } });
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /cost unknown/i);
  assert.equal(JSON.parse(readFileSync(join(ev, 'cost.json'), 'utf8')).estimateUsd, null);
});
