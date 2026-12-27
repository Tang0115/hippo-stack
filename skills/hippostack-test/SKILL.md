---
name: hippostack-test
description: "hippostack step 4: a Sonnet tester drives the real app headless the way a user would: global UI rules, project rules, and messy states (another window open, menu open, mid-task, after a failure). Saves screenshots, video and results as proof. Web and Electron today; iPhone and native Mac set up on demand. Use for: test this, check it works, does X work, hippostack test."
---

# hippostack-test

Proof comes from using the real app. Reading code is not testing.
Read `~/.claude/hippostack/shared/safety.md` before every run.

## 1. Verification guide

Test data stays separate: read `~/.claude/hippostack/shared/safety.md` "Test data". If `.hippostack/verify.md` is missing, write it first (have the Sonnet tester do it):
- **Launch:** exact command to start the app for testing, and the sign it's ready
  (a log line, a URL responding with the real page)
- **Surface:** website URL / Electron entry / Xcode scheme / Mac app
- **Screens:** main screens, how to reach each, what "working" looks like
- **Environment:** allowed (local/test) and forbidden actions
- **Isolate:** how to start the app with its own empty data (temp folder, test database,
  test account), and proof it isn't touching the owner's real data
- **Cleanup:** how to stop what launch started
The first journey run's opening screenshot is the proof the guide works; no separate step.

No `.hippostack/rules.md` yet: there are no project rules to check; `hippostack-notebook` init creates it.
Test-only jobs (nothing built) run in the owner's checkout, read-only; no worktree.

## 2. Driver per surface

| Surface | How | Setup |
|---|---|---|
| Website | `launchWeb(url, {evidenceDir})` | ready |
| Electron | `launchElectron(appEntry, {evidenceDir})` (window kept off-screen) | ready; needs project's `electron` |
| iPhone | Simulator via `xcrun simctl`, headless | run `~/.claude/hippostack/drivers/ios-doctor.sh`; if missing, ask owner before installing Xcode, else NOT TESTED |
| Native Mac | inside the VMPal VM | see `~/.claude/hippostack/drivers/macos-vm.md`; ask owner before setup, else NOT TESTED |

Harness: `~/.claude/hippostack/drivers/harness.mjs`. Import it by absolute path; it resolves
Playwright from the hippostack folder. Headless by default; rerun with `headless: false` only if
something looks wrong headless (popups, file pickers, fonts), and say so in the report.

## 3. Write and run the journey

Solo lane: you write and run the journey yourself, only for layout, styling or markup changes
project tests can't see (`solo.md` step 5), or when the owner asked for a test of the app. Otherwise spawn Agent `model: sonnet`,
`effort: low` (medium for messy-state or break-it), with a short brief: the item ids to prove,
`.hippostack/verify.md`, the pack (which already holds the ui-rules and project rules that apply),
and "read `~/.claude/hippostack/shared/worker.md` and `~/.claude/hippostack/shared/journeys.md`". Don't hand
it the whole rule books. It updates or creates the
journey for each feature the job touches (`.hippostack/journeys/<feature>.mjs`, see journeys.md),
runs them, and ends with the hand-back form (`~/.claude/hippostack/shared/handoffs.md`). Result ids
start with the brief item id they prove (`B2-persists-after-restart`). Check the hand-back with
`handback.mjs` as in `hippostack-build`.

Then the **safety net**: `node ~/.claude/hippostack/drivers/regress.mjs <project> <job-id> --skip <features
just run>` reruns every other feature's journey (failures get one retry; pass-on-retry = flaky). A past journey that now fails is a
regression: back to build. Sort each failure: real bug (back to build), outdated journey (the
change meant to alter that behavior: update the journey, say so in the report), or harness gap
(log to friction). Flaky journeys go to the friction log.

If the journey itself was wrong, fix it and rerun; the rerun replaces the evidence. Say so in the
report. Never loosen a check in a rerun. Stop anything launch started.

## 3a. Look pass

For each changed screen: `checkLook(page)` in the journey (records `look` findings), then the
tester reviews the screenshots against `~/.claude/hippostack/rules/look-rules.md` and lists findings
as Broken / Ugly / Fragile. Fix Broken and Ugly in what the job changed; ask the owner before
anything that changes the app's overall style.

## 3b. Break-it tester (only when the owner asks for it)

It costs more than building the feature. Spawn a second Agent `model: sonnet` that gets **only** the brief's GOAL and BUILD list,
`.hippostack/verify.md`, the safety rules and journeys.md: never the test plan or the first
tester's journey. Brief: "Use the app like a careless, curious, impatient user and try to break
this feature. Write each attempt into `.hippostack/journeys/<feature>-breakit.mjs`. Run it twice;
report only problems that happened both times, each with its screenshot." You rerun each
finding's steps yourself before keeping it (drop what you can't reproduce). Confirmed findings
go into the results like any other failure; keep its journey as part of the feature's
tests if it found something.

## 4. You judge the evidence

Run `node ~/.claude/hippostack/drivers/trace.mjs <project> <job-id>`: every item must be `pass`; anything
`not-tested` goes back to the tester, `fail` back to build. Open the results, look at the screenshots yourself. Check that they show what the result
claims. Reject any result recorded from a constant or a value the journey never read off the
page, any check removed or loosened since the last run, and evidence whose `commit` isn't the
job branch head. Sort visual findings Broken / Ugly / Fragile. Failures → back to `hippostack-build` with the failing ids and screenshots.
Pass → `hippostack-report`.

## Owner caught something we missed

Add it to `.hippostack/rules.md` as a numbered plain-words rule (see
`~/.claude/hippostack/shared/project-files.md`), add it to the journey, then fix.
