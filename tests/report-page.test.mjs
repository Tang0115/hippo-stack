import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const page = join(import.meta.dirname, '..', 'drivers', 'report-page.mjs');
const JOB = '20261208-2200-dark';

test('report page shows headline, sections, screenshots (before/after side by side), video and items', () => {
  const dir = mkdtempSync(join(tmpdir(), 'hippostack-rp-'));
  const ev = join(dir, '.hippostack', 'evidence', JOB);
  mkdirSync(join(ev, 'settings'), { recursive: true });
  writeFileSync(join(ev, 'report.md'), `✔ Done: Settings page now saves your theme
Lane: full

WHAT CHANGED FOR THE USER
  You can pick light or dark <and> it stays.

NEXT?
  My pick: open a pull request because it is ready.
`);
  for (const f of ['01-theme-before.png', '02-theme-after.png', '03-menu-open.png', 'recording.webm']) {
    writeFileSync(join(ev, 'settings', f), 'x');
  }
  writeFileSync(join(ev, 'settings', 'results.json'), JSON.stringify({
    summary: { passed: 1, failed: 1 },
    results: [{ ruleId: 'B1-toggle', pass: true, note: 'ok' }, { ruleId: 'E1-menu', pass: false, note: 'stacked' }],
    shots: [], recording: join(ev, 'settings', 'recording.webm'),
  }));
  writeFileSync(join(ev, 'trace.json'), JSON.stringify({ items: [{ id: 'B1', text: 'Dark toggle', status: 'pass' }] }));

  const r = spawnSync('node', [page, dir, JOB, '--no-open'], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  const html = readFileSync(join(ev, 'report.html'), 'utf8');
  assert.match(html, /<h1[^>]*>✔ Done: Settings page now saves your theme<\/h1>/);
  assert.match(html, /WHAT CHANGED FOR THE USER/);
  assert.match(html, /&lt;and&gt;/, 'text is escaped');
  assert.match(html, /class="pair"[\s\S]*01-theme-before\.png[\s\S]*02-theme-after\.png/);
  assert.match(html, /<img[^>]+settings\/03-menu-open\.png/);
  assert.match(html, /<video[^>]+settings\/recording\.webm/);
  assert.match(html, /E1-menu[\s\S]*stacked/);
  assert.match(html, /B1[\s\S]*Dark toggle/);
});
