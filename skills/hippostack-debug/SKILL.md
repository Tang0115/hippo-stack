---
name: hippostack-debug
description: "hippostack bug path: reproduce the bug in the real app first (headless, with screenshots), find the root cause, fix it with Sonnet, prove the fix with the same reproduction, and add a rule so it never comes back. Use for: it's broken, fix this bug, X doesn't work, hippostack debug."
---

# hippostack-debug

Solo lane (`~/.claude/hippostack/shared/solo.md`): you reproduce, fix and prove it yourself, in place.
Principles: `~/.claude/hippostack/shared/principles.md` (root causes, two strikes).

## Steps

1. **Understand** the owner's words. If you can't tell what they saw, ask one plain question.
2. **Rule first** if the owner caught it: add it to `.hippostack/rules.md`, and make it enforced:
   a journey assertion or harness check that fails on the current buggy build (show it failing).
3. **Reproduce** with the cheapest faithful repro: a test in the project's own suite that does
   what the user did and fails the way they saw (turn its JSON
   report into proof with `~/.claude/hippostack/drivers/suite-results.mjs`). Use a journey
   (`.hippostack/journeys/<feature>.mjs`, per `~/.claude/hippostack/shared/journeys.md`) with a screenshot
   only when the bug is something seen on screen that a test can't show. See it fail before any
   fix. No reproduction = not understood yet: gather more (logs, console, steps) first.
4. **Root cause:** find the first place things go wrong. Write it in one line. A guard that
   hides the symptom is not a fix. Revert any "might help" change the evidence didn't support.
5. **Fix** it yourself. The same fix failed twice: ask Fable (`~/.claude/hippostack/shared/handoffs.md` section 5).
6. **Prove:** rerun the repro; it must now pass. Search sibling code for the same mistake and
   fix or list each hit. Then run `hippostack-test` for the area so
   the fix didn't break neighbors.
7. **Report** via `hippostack-report`: what was broken (user's view), proof it's fixed (before/after
   screenshots), how to check.
8. Notebook: record the edge case and cause.
