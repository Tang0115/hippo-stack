#!/usr/bin/env node
// hippostack iPhone helper: Simulator pictures, XCUITest results and app logs as hippostack proof.
// Everything merges into <dir>/results.json, the shape harness Evidence.save writes, so
// trace.mjs and report-page.mjs read it like web evidence.
//   node ios.mjs shot <dir> <label> [--device <udid>] [--plain]
//       the screen as it is, then dark mode (-dark.png) and the largest text size (-bigtext.png);
//       both settings are put back. --plain: just the one picture. Pictures record no pass.
//   node ios.mjs xcresult <bundle.xcresult> <dir>
//       test cases named test_B1_addsItem / "B1 adds item" / test_auto_a11y_list become results
//       (B1-adds-item, auto-a11y-list); attached screenshots are exported next to them.
//       Exit 0 all pass, 1 some failed, 2 no item-named tests.
//   node ios.mjs log <dir> <id> <process> <regex> [--last 5m] [--absent] [--device <udid>]
//       <id> passes when the app's log has a line matching regex (--absent: has none).
// HIPPOSTACK_XCRUN overrides the xcrun command (tests use a fake).
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { Evidence } from './harness.mjs';

const XCRUN = process.env.HIPPOSTACK_XCRUN ?? 'xcrun';
const SETTLE = Number(process.env.HIPPOSTACK_IOS_SETTLE_MS ?? 1200);
const argv = process.argv.slice(2);
const flag = (name) => { const i = argv.indexOf(name); return i < 0 ? null : argv.splice(i, 2)[1]; };
const has = (name) => { const i = argv.indexOf(name); if (i >= 0) argv.splice(i, 1); return i >= 0; };
const device = flag('--device') ?? 'booted';
const last = flag('--last') ?? '5m';
const plain = has('--plain');
const absent = has('--absent');
const [cmd, ...args] = argv;

const xcrun = (...a) => {
  const r = spawnSync(XCRUN, a, { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
  if (r.status !== 0) throw new Error(`xcrun ${a.slice(0, 3).join(' ')} failed: ${(r.stderr || r.error?.message || '').trim().split('\n')[0]}`);
  return r.stdout.trim();
};
const wait = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);
const slug = (s) => s.replace(/([a-z0-9])([A-Z])/g, '$1-$2').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 80);

// Earlier results in the folder are kept: each call adds to them.
function open(dir) {
  const ev = new Evidence(dir);
  const file = join(dir, 'results.json');
  if (existsSync(file)) {
    const old = JSON.parse(readFileSync(file, 'utf8'));
    ev.results = old.results ?? [];
    ev.shots = old.shots ?? [];
  }
  return ev;
}

function shot([dir, label]) {
  const ev = open(dir);
  const file = join(dir, `${String(ev.shots.length + 1).padStart(2, '0')}-${slug(label)}.png`);
  const take = (f, l) => { xcrun('simctl', 'io', device, 'screenshot', f); ev.shots.push({ label: l, file: f }); };
  take(file, label);
  if (!plain) {
    for (const [setting, value, suffix] of [['appearance', 'dark', 'dark'], ['content_size', 'accessibility-extra-extra-extra-large', 'bigtext']]) {
      const before = xcrun('simctl', 'ui', device, setting);
      xcrun('simctl', 'ui', device, setting, value);
      wait(SETTLE);
      try { take(file.replace(/\.png$/, `-${suffix}.png`), `${label} (${suffix})`); }
      finally { if (before && before !== 'unsupported') xcrun('simctl', 'ui', device, setting, before); }
    }
  }
  ev.save();
  console.log(ev.shots.slice(-(plain ? 1 : 3)).map((s) => s.file).join('\n'));
}

function xcresult([bundle, dir]) {
  const tree = JSON.parse(xcrun('xcresulttool', 'get', 'test-results', 'tests', '--path', bundle));
  const ev = open(dir);
  const before = ev.results.length;
  const walk = (nodes = []) => nodes.forEach((n) => {
    if (n.nodeType === 'Test Case') {
      const m = n.name.replace(/\(\)$/, '').match(/^(?:test_?)?([BEX]\d+|auto)(?:[_\s:.-]+(.*))?$/);
      if (m && /^(Passed|Failed|Expected Failure)$/.test(n.result)) {
        const failure = (n.children ?? []).find((c) => c.nodeType === 'Failure Message')?.name;
        ev.record(m[2] ? `${m[1]}-${slug(m[2])}` : m[1], n.result !== 'Failed', n.result === 'Failed' ? (failure ?? 'failed').slice(0, 300) : '');
      }
    }
    walk(n.children);
  });
  walk(tree.testNodes);
  const added = ev.results.slice(before);
  if (!added.length) {
    console.error('no tests named after a brief item (test_B1_..., test_auto_...); name each test after what it proves');
    process.exit(2);
  }
  try { xcrun('xcresulttool', 'export', 'attachments', '--path', bundle, '--output-path', join(dir, 'xcui-shots')); }
  catch (e) { console.error(`screenshots not exported (${e.message})`); }
  ev.save();
  const failed = added.filter((r) => !r.pass);
  console.log(`${added.length} tests, ${failed.length} failing${failed.length ? ': ' + failed.map((r) => r.ruleId).join(', ') : ''}`);
  process.exit(failed.length ? 1 : 0);
}

function log([dir, id, proc, pattern]) {
  if (!/^[\w .-]+$/.test(proc ?? '')) throw new Error('process name: letters, digits, space, dot, dash only');
  const out = xcrun('simctl', 'spawn', device, 'log', 'show', '--style', 'compact', '--last', last, '--predicate', `process == "${proc}"`);
  const hit = out.split('\n').find((l) => new RegExp(pattern).test(l));
  const pass = absent ? !hit : Boolean(hit);
  const ev = open(dir);
  ev.record(id, pass, hit ? `log: ${hit.trim().slice(0, 200)}` : `no log line matching /${pattern}/ in the last ${last}`);
  ev.save();
  console.log(`${id} ${pass ? 'pass' : 'FAIL'}`);
  process.exit(pass ? 0 : 1);
}

const commands = { shot, xcresult, log };
if (!commands[cmd] || args.length < (cmd === 'log' ? 4 : 2)) {
  console.error('usage: node ios.mjs shot <dir> <label> | xcresult <bundle> <dir> | log <dir> <id> <process> <regex>');
  process.exit(2);
}
try { commands[cmd](args); } catch (e) { console.error(e.message); process.exit(2); }
