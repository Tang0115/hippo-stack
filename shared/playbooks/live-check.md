# Playbook: live-site check

For "did the deploy break anything", "is the live site OK", "is it slow live", and after any
deploy. Fast lane. The one job allowed on a live URL, and only to look. Finish line: "Live
site OK", or exactly what broke, each with a screenshot.
Never submit a form, sign up, buy, post, delete, or click anything that saves. No load tests.
Sign in only with a read-only test login the owner put in `.hippostack/secrets.md`.

## 1. Set up once (`.hippostack/live.md`, committed)
The live URL; key pages (8 at most); key flows cut to their read-only steps (search, filter,
open an item, reach the checkout page and stop). Show the list to the owner once, then reuse it.
Items: `B1 Every key page loads`, `B2 No new console errors`, `B3 Each flow's read-only steps work`,
`B4 No page is slower than the saved baseline`. One result per page or step.

## 2. The check (`.hippostack/live/check.mjs`, committed, rerun after each deploy)
From the project folder: `HIPPOSTACK_EVIDENCE_DIR=<evidence folder>/live node .hippostack/live/check.mjs`
```js
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { launchWeb, expectVisible } from '<home>/.claude/hippostack/drivers/harness.mjs';
const SITE = 'https://example.com', PAGES = ['/', '/pricing'], BL = '.hippostack/live/baseline.json';
const base = existsSync(BL) ? JSON.parse(readFileSync(BL, 'utf8')) : null, now = {};
const run = await launchWeb('about:blank', { auto: false, evidenceDir: process.env.HIPPOSTACK_EVIDENCE_DIR });
const { page, evidence } = run;
let errs = [];
page.on('console', (m) => m.type() === 'error' && errs.push(m.text()));
await page.route('**', (r) => (r.request().method() !== 'GET' && r.request().url().startsWith(SITE)
  ? r.fulfill({ status: 204 }) : r.continue()));   // writes never reach the site
for (const p of PAGES) {
  errs = []; const ms = [];
  for (let i = 0; i < 3; i++) {
    const res = await page.goto(SITE + p, { waitUntil: 'load' });
    if (!i) evidence.record(`B1-loads${p}`, (res?.status() ?? 0) < 400, `HTTP ${res?.status()}`);
    ms.push(await page.evaluate(() => performance.getEntriesByType('navigation')[0].loadEventEnd));
  }
  await evidence.shot(page, `live${p}`);
  const med = Math.round(ms.sort((a, b) => a - b)[1]), old = base?.[p], seen = [...new Set(errs)];
  const fresh = seen.filter((e) => !old?.errors.includes(e));
  evidence.record(`B2-no-new-errors${p}`, !fresh.length, fresh.join(' | ').slice(0, 300));
  if (old) evidence.record(`B4-speed${p}`, med <= old.ms * 1.5 || med - old.ms <= 500, `${old.ms} -> ${med} ms`);
  now[p] = { ms: med, errors: seen };
}
await page.goto(SITE + '/search?q=chair');   // B3: each flow's read-only steps, like this
await expectVisible(page, evidence, 'B3-search-shows-results', '[data-test=result]');
if (!base) { writeFileSync(BL, JSON.stringify(now, null, 2)); evidence.record('B4-baseline-saved', true); }
await run.close(); await evidence.save();
```
- Errors already in the baseline are old news; only new ones fail (first run: all count).
- Slower = median of 3 loads over 1.5x the baseline and 500 ms more. Any failure: rerun the
  whole check once after 2 minutes, and report only what fails again.
- No baseline yet: this run saves one. The report says there was nothing to compare with.
- A site that reads through POST (GraphQL): allow those exact URLs in the route rule, named in live.md.

## 3. Finish
Run `trace.mjs <project> <job-id>`. Update the baseline only after an OK run, and only when the
owner says the new speed is the one to keep (delete baseline.json; the next run saves a new one).

## Report
`✔ Live site OK: <n> pages and <m> flow steps checked, no new errors, speed as before.`
Or `✖ Live site: <what broke>`, then per problem: the page, what a visitor sees, the screenshot,
and baseline vs now. NEXT: nothing, a fix job, or roll back. Rolling back is the owner's call.
