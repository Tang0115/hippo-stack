# hippostack specialists

Expert work, run through the normal hippostack chain (brief, plan, build, proof, plain report, ask
before shipping) with hippostack's own playbook as the method. Read only the playbook the job needs.

## The table

| Owner says something like | Area | Playbook | Lane |
|---|---|---|---|
| "make it look better", "new look", "design this screen", "show me options" | **Design** | `~/.claude/hippostack/shared/playbooks/design.md` | full |
| "write docs", "explain how to use it", "update the docs" | **Docs** | `~/.claude/hippostack/shared/playbooks/docs.md` | fast |
| "is it secure", "security check", "can someone hack this" | **Security** | `~/.claude/hippostack/shared/playbooks/security-audit.md` | full |
| "watch the live site", "did the deploy break anything", "is it slow live" | **Live check** | `~/.claude/hippostack/shared/playbooks/live-check.md` | fast |
| "test/fix the iPhone app", "iPhone looks wrong" | **iPhone** | `~/.claude/hippostack/shared/playbooks/iphone.md` | full |
| "make it faster", "it's slow", "uses too much memory" | **Performance** | `~/.claude/hippostack/shared/playbooks/faster.md` | full |
| "make sure this can never break", "prove it's correct", payments/sync/locking logic | **Never breaks** | `~/.claude/hippostack/shared/playbooks/never-breaks.md` | full |
| "move everything to X", "rewrite", "upgrade the framework", any change across many files | **Big migration** | `~/.claude/hippostack/shared/playbooks/migrate.md` | full |

**Optional extras, only when installed** (check with `~/.claude/hippostack/drivers/find-skill.sh`):
gstack's iPhone bridge (`ios-qa`) lets a tester tap through an app that has no UI test target;
gstack `design-shotgun` adds image mockups next to hippostack's real-page options. hippostack's
playbook stays the method; the extra is a tool inside it. Not installed: say what is lost in
one plain line and go on.

## How a specialist job runs

1. **Translate** (Fable, or Opus on fast lane) as usual: numbered items, plus the playbook's
   own finish line as items, e.g. Performance: `B1 Page opens in under 1 second (now 3.2s)`.
2. **Plan** (Opus) from the playbook. Where it and the hippostack chain differ, the chain wins:
   owner-facing report, ask before shipping, safety and test-data rules, hand-back form,
   item ids, worktree per job.
3. **Do the work** (Sonnet): its brief names the playbook path and the items it owns.
4. **Prove** it with the playbook's own proof (measure.mjs numbers, exhaustive tests, findings
   with the exact line), plus real-user journeys for anything a user touches. `trace.mjs` must
   show every item `pass`.
5. **Report** in plain words with the playbook's report line, area by area.

## Risk reviewers (fast and full lane)

Solo jobs use the one reviewer in `solo.md` step 5 instead. After build, if the diff touches risky paths, dispatch reviewers **in one message**, each
`model: sonnet`, `effort: medium`, fresh context:

| Diff touches | Reviewer reads (path, never pasted) |
|---|---|
| login, sessions, permissions, tokens, cookies, user text, secrets, paid calls | `~/.claude/hippostack/shared/checks/security.md` |
| payments, prices, money math | `~/.claude/hippostack/shared/checks/money.md` |
| database schema, migrations, stored data shape | `~/.claude/hippostack/shared/checks/data.md` |
| statuses, multi-step flows, jobs, retries, concurrency | `~/.claude/hippostack/shared/checks/flows.md` |
| exported functions, props, API shapes, enums used outside the diff | `~/.claude/hippostack/shared/checks/contracts.md` |

Each checklist starts with the grep that says whether it applies; run it on the diff first.

Brief: the checklist path, the `git diff` command to run, up to 5 relevant notebook lines.
Return: `NO FINDINGS`, or one JSON line per finding
`{"severity","confidence":1-10,"path","line","problem","fix"}`, 400 words max, nothing else.
No output = coverage gap, never "clean". Merge: dedupe, drop confidence under 5 into the report
appendix, drop nits and hypotheticals. Diff under 50 lines with no risky path: no reviewers.

## Area rules

- **Security** findings never get auto-fixed when the fix changes who can see or do what; ask.
  Never run attacks against live systems; local and test only.
- **Monitoring** is read-only on production. No test actions there, ever.
- **Migrations** run phase by phase; each phase ends green and proven before the next starts.
  Long ones can run in overnight mode, one phase per job.
- **Design** changes to the app's overall style always show options and ask the owner.
- **Performance** numbers must be measured the same way before and after, on the same machine,
  more than once; report the spread, not one lucky run.
