import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import {
  launchWeb,
  Evidence,
  checkClickOutsideCloses,
  checkEscCloses,
  checkNoStackedDialogs,
  checkDoubleClickOnce,
  checkNoOverflow,
  watchErrors,
  expectVisible,
  expectText,
  discover,
  checkLook,
} from '../drivers/harness.mjs';

const fixture = pathToFileURL(join(import.meta.dirname, 'fixtures', 'ui.html')).href;
let s;

before(async () => { s = await launchWeb(fixture); });
after(async () => { await s.close(); });

const fresh = async () => { await s.page.goto(fixture); };

test('click-outside-closes: good menu passes', async () => {
  await fresh();
  const r = await checkClickOutsideCloses(s.page, { trigger: '#good-menu-btn', popup: '#good-menu' });
  assert.equal(r.ruleId, 'click-outside-closes');
  assert.equal(r.pass, true, r.note);
});

test('click-outside-closes: menu that stays open fails', async () => {
  await fresh();
  const r = await checkClickOutsideCloses(s.page, { trigger: '#bad-menu-btn', popup: '#bad-menu' });
  assert.equal(r.pass, false);
});

test('esc-closes: good passes, bad fails', async () => {
  await fresh();
  const good = await checkEscCloses(s.page, { trigger: '#good-menu-btn', popup: '#good-menu' });
  await fresh();
  const bad = await checkEscCloses(s.page, { trigger: '#bad-menu-btn', popup: '#bad-menu' });
  assert.equal(good.ruleId, 'esc-closes');
  assert.equal(good.pass, true, good.note);
  assert.equal(bad.pass, false);
});

test('no-stacked-dialogs: reused dialog passes, stacking dialog fails', async () => {
  await fresh();
  const good = await checkNoStackedDialogs(s.page, { trigger: '#good-modal-btn', dialog: '.good-dialog' });
  await fresh();
  const bad = await checkNoStackedDialogs(s.page, { trigger: '#bad-modal-btn', dialog: '.bad-dialog' });
  assert.equal(good.ruleId, 'no-stacked-dialogs');
  assert.equal(good.pass, true, good.note);
  assert.equal(bad.pass, false);
});

test('double-click-once: guarded submit passes, unguarded fails', async () => {
  await fresh();
  const good = await checkDoubleClickOnce(s.page, { button: '#good-submit', counter: '#good-count' });
  await fresh();
  const bad = await checkDoubleClickOnce(s.page, { button: '#bad-submit', counter: '#bad-count' });
  assert.equal(good.ruleId, 'double-click-once');
  assert.equal(good.pass, true, good.note);
  assert.equal(bad.pass, false);
});

test('evidence survives browser teardown', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  const shot = await run.evidence.shot(run.page, 'start');
  run.evidence.record('click-outside-closes', true);
  run.evidence.record('esc-closes', false, 'menu stayed open');
  const results = await run.evidence.save();
  await run.close();
  assert.ok(existsSync(shot), 'screenshot kept');
  assert.ok(existsSync(results), 'results.json kept');
  const data = JSON.parse(readFileSync(results, 'utf8'));
  assert.deepEqual(data.summary, { passed: 1, failed: 1 });
  assert.deepEqual(run.evidence.summary, { passed: 1, failed: 1 });
});

test('Evidence without a browser writes results', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const ev = new Evidence(dir);
  ev.record('x', true);
  const p = await ev.save();
  assert.ok(existsSync(p));
});

test('double-click-once: counts list items when given items selector', async () => {
  await fresh();
  const r = await checkDoubleClickOnce(s.page, { button: '#bad-add', items: '#bad-list li' });
  assert.equal(r.pass, false);
  assert.match(r.note, /2/);
});

test('no-stacked-dialogs: toggle that closes on second click is flagged, not silently passed', async () => {
  await fresh();
  const r = await checkNoStackedDialogs(s.page, { trigger: '#toggle-btn', dialog: '#toggle-panel' });
  assert.equal(r.pass, true);
  assert.match(r.note, /toggle/i);
});

test('no-stacked-dialogs: trigger that opens nothing fails', async () => {
  await fresh();
  const r = await checkNoStackedDialogs(s.page, { trigger: '#good-submit', dialog: '.never-there' });
  assert.equal(r.pass, false);
});

test('no-overflow: clean page passes, wide content fails, narrow width restored after', async () => {
  await fresh();
  const ok = await checkNoOverflow(s.page, { width: 360 });
  assert.equal(ok.ruleId, 'no-overflow');
  assert.equal(ok.pass, true, ok.note);
  assert.equal(s.page.viewportSize().width, 1280, 'viewport restored');
  await s.page.click('#show-wide');
  const bad = await checkNoOverflow(s.page);
  assert.equal(bad.pass, false);
});

test('recording is saved as recording.webm after close', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  await run.page.click('#good-menu-btn');
  await run.close();
  assert.ok(existsSync(join(dir, 'recording.webm')), 'recording.webm present');
  assert.equal(run.evidence.recording, join(dir, 'recording.webm'));
});

test('double-click-once: a button that does nothing fails', async () => {
  await fresh();
  const r = await checkDoubleClickOnce(s.page, { button: '#dead-btn', counter: '#dead-count' });
  assert.equal(r.pass, false);
  assert.match(r.note, /0/);
});

test('no-overflow: content pushed past the right edge fails even when page scroll is hidden', async () => {
  await fresh();
  await s.page.click('#show-clipped');
  const r = await checkNoOverflow(s.page);
  assert.equal(r.pass, false, r.note);
});

test('watchErrors: console errors and page crashes are recorded as failures', async () => {
  await fresh();
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const ev = new Evidence(dir);
  const stop = watchErrors(s.page, ev);
  await s.page.click('#throw-btn');
  await s.page.waitForTimeout(200);
  stop();
  const failed = ev.results.filter((r) => !r.pass);
  assert.ok(failed.length >= 1, 'error recorded');
  assert.equal(failed[0].ruleId, 'errors-visible');
  assert.match(failed[0].note, /kaboom/);
});

test('expectVisible / expectText record their own observed result', async () => {
  await fresh();
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const ev = new Evidence(dir);
  await expectVisible(s.page, ev, 'menu-opens', '#good-menu');            // hidden: fails
  await s.page.click('#good-menu-btn');
  await expectVisible(s.page, ev, 'menu-opens-after-click', '#good-menu'); // shown: passes
  await expectText(s.page, ev, 'count-zero', '#bad-count', '0');
  await expectText(s.page, ev, 'count-five', '#bad-count', '5');
  assert.deepEqual(ev.results.map((r) => [r.ruleId, r.pass]), [
    ['menu-opens', false], ['menu-opens-after-click', true], ['count-zero', true], ['count-five', false],
  ]);
  assert.match(ev.results[3].note, /saw "0"/);
  assert.ok(ev.shots.length >= 4, 'each expectation leaves a screenshot');
});

test('discover lists buttons and clickable divs that have no proper role', async () => {
  await fresh();
  const d = await discover(s.page);
  assert.match(d.aria, /button "Good menu"/);
  assert.ok(d.clickableWithoutRole.some((x) => x.includes('fake-btn')), JSON.stringify(d.clickableWithoutRole));
});

test('evidence results.json is stamped with the git commit it ran against', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const ev = new Evidence(dir);
  const data = JSON.parse(readFileSync(await ev.save(), 'utf8'));
  assert.ok('commit' in data && 'dirty' in data);
});

test('checkLook flags low contrast, gradient text, emoji icons and tiny tap targets', async () => {
  await fresh();
  const clean = await checkLook(s.page, { scope: '#look-good' });
  assert.deepEqual(clean.findings, [], JSON.stringify(clean.findings));
  assert.equal(clean.pass, true);
  const bad = await checkLook(s.page, { scope: '#look-bad' });
  const kinds = bad.findings.map((f) => f.kind).sort();
  assert.deepEqual(kinds, ['emoji-icon', 'gradient-text', 'low-contrast', 'tiny-target']);
  assert.equal(bad.pass, false);
});

test('launchWeb storage option seeds localStorage before the page loads', async () => {
  const run = await launchWeb(fixture, { storage: { seeded: 'yes', obj: { a: 1 } } });
  const got = await run.page.evaluate(() => [localStorage.getItem('seeded'), localStorage.getItem('obj')]);
  await run.close();
  assert.deepEqual(got, ['yes', '{"a":1}']);
});

test('Evidence stamps the commit of the repo it is told about (HIPPOSTACK_REPO / repo option)', async () => {
  const { execFileSync } = await import('node:child_process');
  const repo = mkdtempSync(join(tmpdir(), 'hippostack-repo-'));
  execFileSync('git', ['init', '-q'], { cwd: repo });
  execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'x'], { cwd: repo });
  const head = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: repo, encoding: 'utf8' }).trim();
  const ev = new Evidence(mkdtempSync(join(tmpdir(), 'hippostack-ev-')), { repo });
  const data = JSON.parse(readFileSync(await ev.save(), 'utf8'));
  assert.equal(data.commit, head);
  assert.equal(data.dirty, false);
});

test('checkLook dedupes repeats and skips findings in a baseline', async () => {
  await fresh();
  const first = await checkLook(s.page, { scope: '#look-bad' });
  const keys = first.findings.map((f) => `${f.kind}|${f.where}`);
  assert.equal(new Set(keys).size, keys.length, 'no duplicate findings');
  const again = await checkLook(s.page, { scope: '#look-bad', baseline: first.findings });
  assert.deepEqual(again.findings, []);
  assert.equal(again.pass, true);
  assert.equal(again.skipped, first.findings.length);
});

test('expectText / expectVisible wait briefly for a late redraw before deciding', async () => {
  await fresh();
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const ev = new Evidence(dir);
  await s.page.click('#slow-btn');
  await expectText(s.page, ev, 'late-text', '#slow-out', 'after');
  await expectVisible(s.page, ev, 'late-box', '#slow-box');
  await expectText(s.page, ev, 'never-text', '#slow-out', 'nope', { timeout: 300 });
  assert.deepEqual(ev.results.map((r) => [r.ruleId, r.pass]), [['late-text', true], ['late-box', true], ['never-text', false]]);
});

test('every screenshot also checks the phone layout automatically and keeps a phone shot', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  try {
    await run.evidence.shot(run.page, 'clean');
    assert.equal(run.evidence.results.filter((r) => !r.pass).length, 0, JSON.stringify(run.evidence.results));
    await run.page.click('#show-wide');
    await run.evidence.shot(run.page, 'wide');
    const fails = run.evidence.results.filter((r) => !r.pass);
    assert.equal(fails.length, 1, JSON.stringify(fails));
    assert.match(fails[0].ruleId, /^auto-phone-fit-wide$/);
    assert.equal(run.evidence.autoChecks, 2);
    assert.equal(run.page.viewportSize().width, 1280, 'viewport restored');
    assert.ok(run.evidence.shots.some((x) => x.file.endsWith('-wide-phone.png') && existsSync(x.file)));
  } finally { await run.close(); }
});

test('launchWeb records console errors on its own (auto), once even if the journey also watches', async () => {
  const run = await launchWeb(fixture);
  try {
    watchErrors(run.page, run.evidence);
    await run.page.click('#throw-btn');
    await run.page.waitForTimeout(200);
    const errs = run.evidence.results.filter((r) => r.ruleId === 'errors-visible');
    assert.equal(errs.length, 1, JSON.stringify(errs));
  } finally { await run.close(); }
});

test('phone check also stress-tests long text and puts the page back', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  try {
    await run.page.click('#show-tight');
    await run.evidence.shot(run.page, 'tight');
    const fails = run.evidence.results.filter((r) => !r.pass).map((r) => r.ruleId);
    assert.ok(fails.includes('auto-long-text-tight'), JSON.stringify(fails));
    assert.equal(await run.page.locator('#tight .name').innerText(), 'Short name', 'original text restored');
  } finally { await run.close(); }
});

test('shots also flag buttons stretched tall and raw dates shown to users', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  try {
    await run.page.click('#show-ugly');
    await run.evidence.shot(run.page, 'ugly');
    const fails = run.evidence.results.filter((r) => !r.pass).map((r) => r.ruleId);
    assert.ok(fails.includes('auto-tall-buttons-ugly'), JSON.stringify(fails));
    assert.ok(fails.includes('auto-raw-date-ugly'), JSON.stringify(fails));
  } finally { await run.close(); }
});

test('shots re-check contrast in the app\'s own dark mode and flag light inputs there, then switch it back', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-ev-'));
  const run = await launchWeb(fixture, { evidenceDir: dir });
  try {
    await run.page.click('#show-darkzone');
    await run.evidence.shot(run.page, 'zone');
    const fails = run.evidence.results.filter((r) => !r.pass).map((r) => r.ruleId);
    assert.ok(fails.includes('auto-dark-contrast-zone'), JSON.stringify(fails));
    assert.ok(fails.includes('auto-dark-inputs-zone'), JSON.stringify(fails));
    assert.ok(!fails.includes('auto-contrast-zone'), 'light mode is fine');
    assert.equal(await run.page.evaluate(() => document.body.classList.contains('dark')), false, 'dark mode switched back');
    assert.ok(run.evidence.shots.some((x) => x.file.endsWith('-zone-dark.png')));
  } finally { await run.close(); }
});
