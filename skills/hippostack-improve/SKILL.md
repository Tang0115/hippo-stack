---
name: hippostack-improve
description: "hippostack fixes itself: reads the friction log that testers and the manager write after every job, applies small fixes to hippostack's own skills, rules and test engine when hippostack's tests still pass, promotes rules seen in 2+ projects to the global list, and saves big changes as questions for the owner. Runs at the end of every /hippostack job; call directly for: improve hippostack, hippostack improve."
---

# hippostack-improve

hippostack's home: `~/.claude/hippostack` (a symlink to the hippostack git repo). Resolve the real path
with `cd ~/.claude/hippostack && pwd -P` and work there.

## 1. Log friction (end of every job, before the report)

Ask the tester (in its brief) and yourself: what about hippostack itself got in the way? Unclear
steps, missing info, a check the harness lacks, a harness bug, a rule that misfired, a step
that wasted time. Append one line each to `~/.claude/hippostack/improve/inbox.md`:

```
- <YYYY-MM-DD> | <project name> | <job-id> | <skill or file> | <what happened> -> <suggested fix>
```

When the owner caught a miss, also log which hippostack step should have caught it (translate,
plan, journey, or evidence review) and why it didn't. Nothing to log: append nothing. Then `touch .hippostack/evidence/<job-id>/friction.done` in the
project (the end-of-job hook checks for it).

Also read `handoffs.tsv` from recent jobs (projects in `~/.claude/hippostack-projects.txt`): many fix rounds on the
same kind of item, helpers often blocked on the same missing info, or hand-backs sent back for
the same reason all point at instructions to fix. Log each pattern as an inbox line.

## 2. Filter, then sort each inbox line

Keep a line only if: it will still matter in six months, it changes what hippostack does next
time, and hippostack doesn't already say it. Anything a check or test could enforce becomes a
check or test, not more words. If a skill should have been used and wasn't, fix its description.
Drop the rest into `done.md` marked `dropped: <why>`.

**Small (apply on your own):** clearer wording in a skill; a missing step or tip; a harness
bug fix; a new harness check; a new global UI rule; a journey-writing tip; a helper script.

**Big (ask the owner):** anything that changes how the chain works (roles, lanes, when Fable
is used, escalation), how reports look, safety or shipping rules, when hippostack asks the owner,
removing or renaming a skill, a new dependency or service.

Unsure → big.

## 3. Apply small fixes

1. `git -C <hippostack> status --porcelain`. Not clean → skip applying (the owner is editing
   hippostack); leave the inbox as is and say so in one line.
2. Make the fix. For harness changes, add or update a test in `tests/` first.
3. `npm test --prefix <hippostack>`. Fail → `git -C <hippostack> checkout -- . && git -C <hippostack> clean -fd`
   to undo, and move the line to "big" with the failure noted.
4. **Blind check for wording changes** (skills, shared, rules; harness changes rely on tests):
   take one recent real task (a brief from any project's evidence). Spawn two Agents
   `model: sonnet`, A and B in random order, one with the old text and one with the new, each
   asked to plan how they'd carry out that task. A third Agent `model: opus` sees both plans
   labeled only A and B and judges which better follows hippostack's goals (real-user proof,
   edge cases, smallest change, plain report). Keep the change only if new wins or ties;
   otherwise undo it and log why. One blind check can cover all wording changes in a run.
5. Pass → commit in the hippostack repo: `improve: <what improved>`, ending with the commit
   attribution lines your instructions require. Local commit only. Never push hippostack.
6. Move the line from `inbox.md` to `done.md` with the short commit hash.

## 4. Promote repeated rules

Read every project in `~/.claude/hippostack-projects.txt` and its `.hippostack/rules.md`. When
2 or more projects hold the same kind of rule from the owner or observed in testing (same user expectation, any wording), add one
general version to `~/.claude/hippostack/rules/ui-rules.md` (a small fix: apply as in step 3) and
note in each project's rules.md: `(promoted to global ui-rules: <rule id>)`.

## 5. Big changes

Append each to `~/.claude/hippostack/improve/proposals.md`: what, why (which inbox lines), what it
would change for the owner. In the job report's NOT TESTED / RISKS section add one line:
"hippostack has <n> improvement ideas waiting for your OK; say 'show hippostack ideas' to see them."
On "show hippostack ideas": list them in plain words, one by one, with a recommendation. Apply
the approved ones as in step 3; move rejected ones to `done.md` marked rejected.

## 6. Tell the owner

One line at the end of the report's PROOF section (omit when none):
`hippostack improved itself: <plain-words summary of small fixes>`
