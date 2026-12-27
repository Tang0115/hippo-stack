---
name: hippostack-resume
description: "hippostack pickup: rebuild where we left off from the project notebook, open hippostack/* job branches and their evidence, then tell the owner in plain words what's done, what's waiting on them, and what's next. Use for: where was I, continue, pick up where we left off, hippostack resume."
---

# hippostack-resume

## Gather

1. `.hippostack/notebook.md`: last 5 Jobs, recent Decisions.
2. Open job branches: `git branch --list 'hippostack/*'` and `git worktree list`.
   For each, check whether it's merged into the owner's branch.
3. For unmerged jobs: `.hippostack/evidence/<job-id>/decisions.tsv` (last line = last step reached),
   then brief, plan, results, report.

## Tell the owner (plain words, short)

```
Where we are
  ✔ <done job, one line>
  ⏸ <job waiting on you>: <what you need to decide>
  … <job mid-way>: stopped at <build/test/report>

Next I'd do: <one line>. Go?
```

## Continue

On go: re-enter `hippostack` at the step reached, with the brief and plan from evidence. Don't
redo finished steps. A job with a report but no owner answer goes back to the NEXT? question.
