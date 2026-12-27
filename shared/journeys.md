# Writing a hippostack journey

A journey is a short Node script that uses the real app like a person and records proof.
File: `.hippostack/journeys/<feature>.mjs`, one per feature (e.g. `theme-menu.mjs`), listed in
`.hippostack/features.md`. A job that changes a feature **updates that feature's journey** (new checks
added, checks for replaced behavior changed, never silently deleted) instead of writing a new
file. A new feature gets a new journey and a features.md line.
Harness: `~/.claude/hippostack/drivers/harness.mjs`.

## Template

```js
import { launchWeb, watchErrors, discover, expectVisible, expectText, checkClickOutsideCloses,
  checkEscCloses, checkNoStackedDialogs, checkDoubleClickOnce, checkNoOverflow }
  from '<abs path>/.claude/hippostack/drivers/harness.mjs';
const EVIDENCE = process.env.HIPPOSTACK_EVIDENCE_DIR ?? '<project>/.hippostack/evidence/<job-id>/<feature>';
const run = await launchWeb(URL, { evidenceDir: EVIDENCE });
const { page, evidence } = run;
watchErrors(page, evidence);          // console errors, crashes, failed requests = failures

await page.getByRole('button', { name: 'Theme', exact: true }).click();
await expectVisible(page, evidence, 'theme-menu-opens', '[role=menu]');
const r = await checkClickOutsideCloses(page, { trigger: '#theme-btn', popup: '[role=menu]' });
evidence.record(r.ruleId, r.pass, r.note);
await page.reload();
await expectText(page, evidence, 'theme-persists-after-reload', '#theme-label', 'Dark');

await run.close(); await evidence.save();   // close first: it saves recording.webm
```

## Automatic checks (you don't call these)

`launchWeb` records console errors and crashes by itself, and every `evidence.shot()` also
re-checks that screen: at phone width (390px, `-phone.png`; `auto-phone-fit`, `auto-long-text`,
`auto-tall-buttons`), for raw dates (`auto-raw-date`), for readable contrast (`auto-contrast`), and in
the app's own dark mode if it has one (`-dark.png`; `auto-dark-contrast`, `auto-dark-inputs`). Take a shot of every changed screen in
its final state so each gets this check. Fix any `auto-phone-fit` failure before reporting.

## Helpers

- `expectVisible(page, ev, id, selector)` / `expectText(page, ev, id, selector, 'text' | /re/)`:
  observe, screenshot and record in one call. **Prefer these to `evidence.record(id, ok)`**; a
  hand-computed `ok` must come from a value read off the page in the line above, never a constant.
- `launchWeb(url, { storage: { key: value } })` seeds localStorage before the app loads (test
  data without clicking through setup). Objects are saved as JSON. Seeded once per run.
- Commit stamp: run journeys with `HIPPOSTACK_REPO=<worktree path>` (or `{ repo }` on launch), so
  `results.json` records the version actually tested.
- `discover(page)`: the accessibility tree plus clickable things with no proper role. Run it
  on each changed screen first; every interactive element there belongs in the test plan, and
  each `clickableWithoutRole` entry is a finding (keyboard users can't reach it).
- `checkDoubleClickOnce`: `counter` (a number on screen) or `items` (selector to count). Passes
  only if the action ran exactly once; a dead button fails.
- `checkNoOverflow(page, {width: 360})`: page too wide, or content cut off at the right edge.
- `checkLook(page, {scope, baseline})`: low contrast, gradient text, emoji icons, tiny click
  targets. Repeats are merged. Pass `baseline` (findings from the same screen before the change)
  so only problems this job introduced are reported; say how many were skipped. Record each finding: `evidence.record('look-' + f.kind, false, f.where + ': ' + f.note)`.
- `no-stacked-dialogs` on a toggle passes with a "toggle" note: weak, say so.

## Rules

- Use what a user sees: roles, labels, visible text, with `{ exact: true }`. No brittle CSS chains.
- Every brief item gets a recorded result whose id starts with the item id:
  `B2-persists-after-restart`, `E1-menu-open-while-toggling`. `trace.mjs` matches on that prefix.
- Apply every relevant global rule and every `.hippostack/rules.md` rule.
- **Messy-state pass** per changed feature: clean start, another dialog open, a menu open,
  mid-way through another task, after a failed action, after reload/restart.
- **Collisions** from the plan: drive each pair.
- **Worst-case data** where the feature shows user text: values from
  `~/.claude/hippostack/rules/worst-case-values.md`, entered through the UI or test fixtures, never
  by editing a real database.
- Start each check from a fresh page load, unless the point is the combination.
- Check side effects, not just the screen: data saved, file written, reload shows it.
- Never weaken a check to make it pass. A failure is a result.
- Read `HIPPOSTACK_EVIDENCE_DIR` as in the template, so the safety net can rerun the journey.
- Time cap: one journey run ≤ 10 minutes. Over → split it, and report what wasn't covered.
