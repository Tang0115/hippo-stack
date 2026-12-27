# How hippostack agents talk to each other

Every handoff between Fable, Opus and Sonnet follows this page. Goal: nothing gets lost in
retelling, nothing gets called done without proof, and every item can be traced from the
owner's words to the proof in the report.

## 1. One job folder: point, don't retell

`.hippostack/evidence/<job-id>/` is the single source of truth:

| File | Written by | Read by |
|---|---|---|
| `brief.md` | Fable (or Opus, fast lane) | everyone |
| `plan.md` | Opus | Fable, Sonnet |
| `decisions.tsv` | Opus | Fable, resume |
| `handoffs.tsv` | Opus | hippostack-improve |
| `handbacks/<n>-<role>.md` | Opus saves each helper's answer | Opus, Fable |
| `trace.json` | `trace.mjs` | Opus, Fable, report |
| `<feature>/results.json` + screenshots | tester | everyone |

Briefs to helpers **name these files by absolute path** and say which parts to read. Opus never
re-explains what a file already says; it adds only what the file can't: which task is theirs,
which files they own, and anything learned since the file was written.

## 2. Numbered items

The brief numbers every item: `B1, B2…` (build), `E1, E2…` (edge cases), `X1…` (extras). The
same id is used everywhere after:
- plan steps say which ids they deliver: `3. Save theme to storage (B2)`
- test result ids start with the item id: `B2-persists-after-restart`
- reviews, fix lists, escalations and the report refer to ids
Global rule checks (like `click-outside-closes`) keep their own ids.

`node ~/.claude/hippostack/drivers/trace.mjs <project> <job-id>` lists every item as `pass`, `fail`,
`not-tested` or `not-planned` and writes `trace.json`. Run it after planning (expect
`not-tested`, never `not-planned`) and after testing (everything must be `pass`, or the report
says why not).

## 3. The hand-back form

Every helper (Sonnet builder, Sonnet tester, break-it tester) ends its answer with:

```
STATUS: DONE | BLOCKED | NEEDS DECISION
ITEMS: B1 ✔  B2 ✔  E1 ✖ (why)
PROOF:
  <commands run and their real output, trimmed; screenshot paths>
CHANGED: <files>
FINDINGS: <results not tied to an item id: messy-*, look-*, break-it; or none>
QUESTION: <only for NEEDS DECISION or BLOCKED: options + "My pick: X because Y">
GOT IN MY WAY: <anything about hippostack's instructions or tools that slowed you; or none>
```

Keep it under **300 words**: PROOF holds the decisive lines only; save long logs to a file in
the job folder and link it. Testers return result ids and paths, never pasted logs.

Opus saves it to `handbacks/<n>-<role>.md` and checks it:
`node ~/.claude/hippostack/drivers/handback.mjs < handbacks/<n>-<role>.md`.
`SEND BACK` → return the reasons to the same helper. DONE without proof, or DONE with a ✖ item,
is never accepted. "GOT IN MY WAY" lines go to the friction log.

## 4. Questions and fix rounds

Helpers never ask the owner. When unsure, a helper stops with `STATUS: NEEDS DECISION`, the
options and its pick. Opus decides (or, only if it's the owner's kind of call per chain.md,
asks the owner) and **sends the answer back to the same helper with SendMessage**, so its work
continues. That is the only reason to continue a helper.

**Fix rounds** don't continue the old helper (its growing history is re-billed every turn):
- Fix of 3 lines or fewer, and you already have the quoted line: do it yourself.
- Bigger: a **fresh** helper with the context pack, the fix list (item id, file, quoted line,
  what done looks like), and the previous hand-back. Same worktree.

## 5. Escalation memo (Opus to Fable)

Used only under chain.md's two-strikes rule. Fixed shape:

```
ESCALATION  job <job-id>   items: <ids>
PROBLEM:     <one line, user's view>
TRIED:       1) <attempt> -> <result>   2) <attempt> -> <result>
ASSUMPTION:  <what both attempts relied on>
EVIDENCE:    <paths: screenshots, results, handbacks>
OPTIONS:     a) ...  b) ...  c) ...
MY PICK:     <letter> because <reason>
```

Fable answers: `DECISION: <letter or new direction>` + `REASON: <one line>`. Opus logs both in
`decisions.tsv` and briefs a fresh Sonnet with the decision.

## 6. Fable reviews (plan and final)

Fable answers in this shape, every point tied to an id:

```
VERDICT: APPROVE | CHANGES
MUST:  <id>: <what to change>      (blocks approval)
SHOULD: <id>: <what to change>     (Opus decides; logs why if skipped)
```

A MUST needs a quoted line or a repro; Opus drops nits, hypotheticals, "I'd design it
differently" and findings that need context Fable didn't have, and logs each drop.
Opus applies every remaining MUST, decides each SHOULD, and resubmits once. A second CHANGES with the
same MUST: take Fable's version and log it.

## 7. File ownership

Parallel Sonnets each get an explicit list of files they own. A helper that needs a file it
doesn't own stops with NEEDS DECISION; it never edits it. Opus merges.

## 8. Handoff log

Opus appends one line per handoff to `handoffs.tsv`:
`time<TAB>from<TAB>to<TAB>kind<TAB>round<TAB>items<TAB>outcome<TAB>model<TAB>tokens<TAB>ms`
(first line is that header; `tokens` and `ms` come from the helper's usage when it finishes)
- kind: `brief | fix | question | answer | escalation | review`
- outcome: `accepted | sent-back | needs-decision | blocked | approve | changes`

`hippostack-improve` reads these across jobs to find waste (many fix rounds on the same kind of
item, helpers often blocked on the same missing info) and fixes the instructions that caused it.

## 9. Context pack

The fix for helpers re-reading the whole project. Before any helper spawn, Opus writes
`.hippostack/evidence/<job-id>/pack/<task>.md`, about 150 lines max:

```
GOAL + ITEMS      the item ids this helper owns, one line each
FILES             path:line-range for every place to read or change, with why
EXCERPTS          the key functions / data shapes, pasted (short)
COMMANDS          start the app, run tests, build
CONVENTIONS       naming, style, patterns this code already uses
RULES THAT APPLY  only the ui-rules / project rules lines relevant to this task
```

Build it from a scout's file:line table (chain.md roles) plus what Opus already knows; Opus
doesn't bulk-read the project itself. The helper's brief is short: goal, owned files, worktree,
"Read `~/.claude/hippostack/shared/worker.md`, then the pack at <path>", done-when. One pack can
serve the builder and tester of the same task.
