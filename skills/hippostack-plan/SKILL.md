---
name: hippostack-plan
description: "hippostack step 2: the Opus manager turns the brief into a build plan and a test plan; on the full lane Fable (CTO) reviews the plan against the brief. Used by /hippostack; call directly for: plan this brief, make a hippostack plan."
---

# hippostack-plan

You (manager) write the plan. Fable reviews it on the full lane.

## Before planning

- Solo lane: read the code the brief touches yourself.
- Fast/full lane: send a scout (`subagent_type: Explore`, `effort: low`) for a file:line table
  (≤ 40 lines) of everything the brief touches; read only the parts you need from it. That
  table feeds the context packs (`handoffs.md` §9).
- Check `.hippostack/verify.md`. If missing, note that `hippostack-test` will create it.
- Create the worktree: branch `hippostack/<job-id>` (see `~/.claude/hippostack/shared/project-files.md`).

## Plan shape

Save to `.hippostack/evidence/<job-id>/plan.md`:

```
GOAL           (copied from brief)
STEPS          numbered, each small and checkable:
               - what changes, which files, done-when, which item ids it delivers (B2, E1)
               - which Sonnet task it belongs to (group into 1-4 tasks)
TEST PLAN      for each item id in the brief (result ids will start with it: B2-...):
               - how a user reaches it, what they do, what they should see
               - which global rule ids apply (from ui-rules.md), plus .hippostack/rules.md rules
               - which messy states to try
               - platforms to drive; mark NOT TESTED where no driver is set up
COLLISIONS     other features that share state, popups, storage or shortcuts with this change
               (from notebook Screens). Each pair gets a test: "safe because ___, proven by ___".
RISKS          what could break elsewhere
```

Every brief item maps to at least one step and one test. Smallest change that covers it all.
The brief's BUILD and EDGE CASE items are the finish line: never drop or soften one to get green.

## Fable plan review (full lane only)

Spawn Agent `model: fable` with: the brief, the plan, and this ask:

```
You are the CTO. Check this plan against your brief (both files: <paths>). Answer in the
review shape: VERDICT: APPROVE | CHANGES, then MUST: <id>: ... and SHOULD: <id>: ... lines.
Look for: items with no step or no test, edge cases skipped, steps bigger than needed,
risky changes not flagged.
```

Before sending, run `node ~/.claude/hippostack/drivers/trace.mjs <project> <job-id>`: every item must
be `not-tested` (planned), none `not-planned`. Apply every MUST; decide each SHOULD and log it.

Apply CHANGES and resubmit once. If Fable still objects, take its version and note it.

## Fast lane

Short plan (steps + test plan), no Fable review.
