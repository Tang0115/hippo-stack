# hippostack files inside a project

```
<project>/
  .hippostack/
    notebook.md     what hippostack knows about this project (committed)
    rules.md        project-specific UI/behavior rules the owner caught (committed)
    verify.md       how to launch, check and drive this app; allowed env (committed)
    features.md     one line per feature: what it is, its journey file, its screens (committed)
    journeys/       one test script per feature, <feature>.mjs, kept up to date (committed)
    evidence/       recordings, screenshots, results.json per job (gitignored)
    secrets.md      test logins, filled by the owner (gitignored)
    active-job      current job id; the end-of-job hook reads it (gitignored)
```

The start hook keeps the last three out of commits through git's private list
(`.git/info/exclude`). Don't edit the project's `.gitignore` for hippostack. Job opened without the
hook? Add these lines to the file `git rev-parse --git-path info/exclude` names:
```
**/.hippostack/evidence/
**/.hippostack/secrets.md
**/.hippostack/active-job
```

## Job ids and worktrees

- Job id: `YYYYMMDD-HHMM-<short-slug>`, e.g. `20261208-2015-dark-mode`.
- Each job runs in a git worktree on branch `hippostack/<job-id>`, at
  `<project>/../.hippostack-worktrees/<project-name>/<job-id>`. The owner's checkout is untouched
  until they approve.
- Project without git: ask the owner once before `git init`.
- Owner rejects: keep the branch, don't merge, note it in the notebook.
- Evidence for a job: `<project>/.hippostack/evidence/<job-id>/` (write it in the main project,
  not the worktree, so it survives worktree cleanup).

## notebook.md shape

```
# <project> notebook
## Map            how the app is put together, 5-15 lines
## Screens        one line per screen/feature: what it does
## Edge cases     found + how handled
## Decisions      what was decided and why, newest first
## Owner taste    inferred from approvals and rejections
## Jobs           one line per job: id, lane, result, branch
```

Keep it under ~300 lines. When longer, compact older Jobs and Decisions into summaries.
Never drop Edge cases or anything referenced by rules.md.

## rules.md shape

One rule per line, numbered, plain words, where it came from, and what enforces it
(`check:<harness fn>`, `journey:<file>`, or `prose` when nothing can):
```
1. Opening Settings while the Share sheet is open closes it first. (owner, 20261208-2015) [journey:20261208-2015-share.mjs]
```
A `prose` rule that is missed twice must get a check or journey assertion.
The tester checks every rule here on every run that touches the related screen.
