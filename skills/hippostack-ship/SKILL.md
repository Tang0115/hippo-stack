---
name: hippostack-ship
description: "hippostack shipping, owner-approved only: after the owner reads the report, do exactly the action they chose: save (commit/merge into their branch), push, open a pull request, or deploy. Asks every time, never on its own. Use for: ship it, push this, open a PR, deploy, save this, hippostack ship."
---

# hippostack-ship

Rules: `~/.claude/hippostack/shared/safety.md` "Shipping". The owner chose an action this time,
or you ask now. One action per answer. A previous approval doesn't count.

## Before any action

Compare `commit` in the job's `results.json` with the branch head. Different, or `dirty`
was true: rerun the job's journey first; the proof must match what ships.

## Actions

**save:** merge the job branch `hippostack/<job-id>` into the owner's current branch locally
(fast-forward if possible). If merge conflicts: resolve only if mechanical, else tell the owner
in plain words and ask.

**push:** push the owner's branch (or the job branch if they want it separate). Show the
remote and branch in one line first.

**open a PR:** push the job branch, open a PR with `gh pr create`. Title: plain-words result.
Body: the report's WHAT CHANGED, PROOF summary, NOT TESTED, and the check-it-yourself steps.
End the body with the attribution line your instructions require. Give the owner the link.

**deploy:** only if the project documents how (README, scripts, `.hippostack/verify.md`). Name
the target in plain words and ask "Deploy to <target> now?" before running. Before deploy,
open the live app headless and save a read-only baseline (screenshot, console errors). After,
do the same and compare; new console errors or a broken changed screen = tell the owner now.
No test actions on production.

**nothing / reject:** keep the branch, don't merge. Note it in the notebook.

## After

Clean up the job worktree only after save or reject (the branch stays). Update the notebook's
Jobs line via `hippostack-notebook`.
