---
name: hippostack-build
description: "hippostack step 3: Sonnet developers implement the plan in the job worktree; the Opus manager reviews each task and sends fixes back; two failed fixes on one problem escalate to Fable. Used by /hippostack; call directly for: build this plan with hippostack."
---

# hippostack-build

Sonnet builds. You review. Fable only if stuck.
Every handoff follows `~/.claude/hippostack/shared/handoffs.md` (job folder, item ids, hand-back
form, questions, escalation memo, file ownership, handoff log).

## Per task in the plan

1. Spawn Agent `model: sonnet` with this brief:

Write the context pack first (`handoffs.md` §9). Spawn with `effort: medium`.

```
Read ~/.claude/hippostack/shared/worker.md, then your pack: <abs path to pack/<task>.md>.
Your task: plan steps <n..m>, delivering items <ids>.
Files you own (edit only these): <list>
Worktree: <path>  (work only here)
Since the plan was written: <only new facts, or "nothing">
Done when: your items work, project tests/build pass, committed to the worktree branch.
Never ask the owner. Unsure or blocked: stop with STATUS: NEEDS DECISION or BLOCKED.
End with the hand-back form from handoffs.md.
```

2. **Check the hand-back:** save it to `handbacks/<n>-builder.md`, run
   `node ~/.claude/hippostack/drivers/handback.mjs < <that file>`. SEND BACK → return the reasons to
   the same Sonnet (SendMessage). NEEDS DECISION → decide, answer the same Sonnet (SendMessage).
   Log every handoff in `handoffs.tsv`.
3. **Review** the diff yourself (`git -C <worktree> diff`). Check:
   - does it do every step, and nothing extra that wasn't planned or briefed?
   - root-cause fixes, no hacks, no dead code, no swallowed errors
   - project build and tests actually pass (run them)
   - anything that could break another screen
   - security: user text shown as text (no injection), auth and permission checks intact,
     no secrets in code, paid or external calls capped
   - races and double-submit; every case of a list/enum handled, including outside the diff
   - **test integrity:** tests or journeys deleted, skipped, or loosened; proof from mocks or
     code reading. Never accept these; send back. Touching `.hippostack/journeys/` needs a reason.
   - quote the exact line for each problem you send back; no line, no finding
   Anything touching data users already have, or login/permissions, gets the one reviewer from
   `~/.claude/hippostack/shared/solo.md` step 5.
4. **Problems** → per `handoffs.md` §4: fixes of 3 lines or fewer you make yourself; bigger ones
   go to a fresh Sonnet with the pack, the fix list (item id, file, quoted line, what's wrong,
   what done looks like) and the previous hand-back.
5. **Two strikes:** same problem failed twice → stop and send Fable (`model: fable`) the
   escalation memo from handoffs.md. Log Fable's DECISION in `decisions.tsv`; brief a fresh
   Sonnet with it.
6. Task passes → next task.

## Parallel

Independent tasks can run as parallel Sonnets in separate worktrees off the job branch, each
with its own owned-files list (no file in two lists). Merge into the job branch yourself and
re-run tests.

## Done

All tasks pass review, project build/tests green. Hand to `hippostack-test`. Code passing review
is not done: only test evidence is.
