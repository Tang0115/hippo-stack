# Playbook: big migration or rewrite

For "move everything to X", "rewrite", "upgrade the framework", one change across many files.
Full lane. Finish line: the old way is gone, and everything the app did before still works, proven.

## 1. Pin today before anything moves
1. Run the project's tests and every saved journey (`regress.mjs`) on the untouched code. Save
   the output in `<evidence folder>/baseline/`. That is the behavior you must keep.
2. Thin tests in the area? First write tests that record what it does now. Types and lint don't count.
3. Grep for every user of the old path. Save the command and the count: it must reach 0.

## 2. Brief and phase list
Brief items describe the end state, each with its check: `B1 No code uses the old client (grep
finds 0)`, `B2 Every baseline test and journey still passes`. Then `<evidence folder>/phases.md`:
```
P1 [ ] new client + its tests      | items: B3 | check: npm test        | broken meanwhile: none
P2 [ ] move billing callers (14)    | items: B4 | check: npm test billing | broken meanwhile: none
P5 [ ] delete old client and config | items: B1 B2 | check: full suite + regress.mjs
```
- One phase = one change that lands alone and ends with every check green.
- Riskiest unknown first: put the hardest caller on the new path early.
- New path and its check first, then callers in batches (by folder or feature), then one phase
  that deletes the old path. No adapter that keeps both alive. No "keep it just in case".
- Inside a phase things may break. At its end nothing may.
- Tests that only guard the old path's insides go with it. Tests of behavior move over.
Tell the owner the phases in plain words and start. Ask first only when a phase changes data
users already have, or an API that other people's code calls.

## 3. One phase at a time
1. Start from the last green phase's commit. Make only this phase's change.
2. Write `<evidence folder>/P<n>/check.mjs` and run it with `node`. It turns checks into proof:
```js
import { spawnSync } from 'node:child_process';
import { Evidence } from '<home>/.claude/hippostack/drivers/harness.mjs';
const ev = new Evidence('<evidence folder>/P2');
const check = (id, cmd, ok = (r) => r.status === 0) => {
  const r = spawnSync(cmd, { shell: true, encoding: 'utf8' });
  ev.record(id, ok(r), `${cmd}: exit ${r.status} ${(r.stdout + r.stderr).trim().slice(-200)}`);
};
check('B4-billing-off-old-client', 'grep -rln oldClient src/billing', (r) => r.status === 1);
check('B2-suite-green', 'npm test');
await ev.save();
```
3. Red: fix inside the phase and rerun (each run replaces that phase's results.json). Two
   failed fixes on one idea: stop and test the idea itself.
4. Green: commit `P<n>: <change>` on the job branch, tick `[x] <commit>`. Never start a phase on red.

## 4. Finish
The grep count is 0. The full suite and `regress.mjs` match the baseline. Drive the main
screens once like a user. Then `trace.mjs <project> <job-id>`: every item `pass`.

## Overnight: one phase per job
Queue one line per phase: `migrate P3 (phases: .hippostack/evidence/<first-job>/phases.md)`.
Each job does the next open phase only, from the previous phase's branch. Its brief.md holds
only that phase's items. It ticks the line with its job id. A red phase is marked `[!]` and
the later phases of that migration wait. A phase that changes stored user data stops as DECISION NEEDED.

## Report
Phases done and left, each proven before the next began. What a user notices (often
nothing: say so). Users of the old path: before and after.
