import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const driver = join(import.meta.dirname, '..', 'drivers', 'ios.mjs');

// A fake xcrun: logs every call, fakes the simulator, an xcresult bundle and the app log.
function setup() {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ios-'));
  const fake = join(dir, 'xcrun');
  writeFileSync(join(dir, 'tests.json'), JSON.stringify({ testNodes: [{ name: 'AppUITests', nodeType: 'UI test bundle', children: [
    { name: 'AppUITests', nodeType: 'Test Suite', children: [
      { name: 'test_B1_addsItemToList()', nodeType: 'Test Case', result: 'Passed' },
      { name: 'test_E2_longNameWraps()', nodeType: 'Test Case', result: 'Failed', children: [
        { name: 'AppUITests.swift:40: XCTAssertTrue failed - name clipped', nodeType: 'Failure Message' }] },
      { name: 'test_auto_a11y_list()', nodeType: 'Test Case', result: 'Passed' },
      { name: 'testLaunchPerformance()', nodeType: 'Test Case', result: 'Passed' },
      { name: 'test_E3_skippedOne()', nodeType: 'Test Case', result: 'Skipped' },
    ] }] }] }));
  writeFileSync(fake, `#!/bin/bash
echo "$*" >> "${dir}/calls.log"
case "$*" in
  "simctl io "*" screenshot "*) echo png > "\${@: -1}" ;;
  "simctl ui "*" appearance") echo light ;;
  "simctl ui "*" content_size") echo large ;;
  "simctl ui "*) ;;
  "xcresulttool get test-results tests "*) cat "${dir}/tests.json" ;;
  "xcresulttool export attachments "*) mkdir -p "\${@: -1}" && echo png > "\${@: -1}/B1-list.png" ;;
  "simctl spawn "*" log show "*) echo "12:00:01 App[42] Saved note 7"; echo "12:00:02 App[42] Sync ok" ;;
  *) echo "unexpected: $*" >&2; exit 1 ;;
esac
`);
  chmodSync(fake, 0o755);
  const run = (...a) => spawnSync(process.execPath, [driver, ...a], {
    encoding: 'utf8', env: { ...process.env, HIPPOSTACK_XCRUN: fake, HIPPOSTACK_IOS_SETTLE_MS: '0', HIPPOSTACK_REPO: dir },
  });
  const results = () => JSON.parse(readFileSync(join(dir, 'ev', 'results.json'), 'utf8'));
  const calls = () => readFileSync(join(dir, 'calls.log'), 'utf8').trim().split('\n');
  return { dir, run, results, calls };
}

test('ios shot: light, dark and big-text pictures; settings put back; nothing passes by itself', () => {
  const { dir, run, results, calls } = setup();
  const r = run('shot', join(dir, 'ev'), 'B1 list', '--device', 'ABC');
  assert.equal(r.status, 0, r.stderr);
  for (const f of ['01-b1-list.png', '01-b1-list-dark.png', '01-b1-list-bigtext.png']) assert.ok(existsSync(join(dir, 'ev', f)), f);
  const log = calls();
  assert.ok(log.indexOf('simctl ui ABC appearance light') > log.indexOf('simctl ui ABC appearance dark'), 'appearance restored');
  assert.ok(log.includes('simctl ui ABC content_size large'), 'text size restored');
  assert.equal(results().shots.length, 3);
  assert.equal(results().results.length, 0);
  assert.equal(run('shot', join(dir, 'ev'), 'after', '--plain').status, 0);
  assert.equal(results().shots.length, 4, 'second call adds to the first');
  assert.ok(existsSync(join(dir, 'ev', '04-after.png')));
});

test('ios xcresult: item-named tests become results trace.mjs can match', () => {
  const { dir, run, results } = setup();
  const r = run('xcresult', join(dir, 'run.xcresult'), join(dir, 'ev'));
  assert.equal(r.status, 1, 'a failing item test fails the run');
  const byId = Object.fromEntries(results().results.map((x) => [x.ruleId, x]));
  assert.deepEqual(Object.keys(byId).sort(), ['B1-adds-item-to-list', 'E2-long-name-wraps', 'auto-a11y-list']);
  assert.equal(byId['B1-adds-item-to-list'].pass, true);
  assert.equal(byId['E2-long-name-wraps'].pass, false);
  assert.match(byId['E2-long-name-wraps'].note, /name clipped/);
  assert.ok(existsSync(join(dir, 'ev', 'xcui-shots', 'B1-list.png')), 'attachments exported');
});

test('ios log: present and absent checks read the real log lines', () => {
  const { dir, run, results } = setup();
  assert.equal(run('log', join(dir, 'ev'), 'B2-note-saved', 'App', 'Saved note \\d+').status, 0);
  assert.equal(run('log', join(dir, 'ev'), 'E1-no-save-error', 'App', 'Save failed', '--absent').status, 0);
  assert.equal(run('log', join(dir, 'ev'), 'E4-sync-error', 'App', 'Sync ok', '--absent').status, 1);
  const res = results().results;
  assert.deepEqual(res.map((x) => x.pass), [true, true, false]);
  assert.match(res[0].note, /Saved note 7/);
  assert.equal(run('log', join(dir, 'ev'), 'E5', 'App"; rm', 'x').status, 2, 'odd process names refused');
});
