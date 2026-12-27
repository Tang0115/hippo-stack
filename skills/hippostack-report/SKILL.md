---
name: hippostack-report
description: "hippostack final step: write the owner's results-only report: what changed for the user, proof (recording, screenshots, edge cases passed/failed), check-it-yourself click steps, what wasn't tested, extras added, then ask what to do next. No code. Used by /hippostack; call directly for: report results, hippostack report."
---

# hippostack-report

Follow `~/.claude/hippostack/shared/report.md` exactly.

## Gather

- Brief: `.hippostack/evidence/<job-id>/brief.md` (goal, extras, platforms)
- Results: every `results.json` under `.hippostack/evidence/<job-id>/` (one folder per feature, plus
  `<feature>-breakit` if the owner asked for it) and `regression/regression.json` (the safety net)
- Screenshots and `recording.webm` in each feature folder
- `trace.json`: one line per item (pass / fail / not-tested). Every item the owner asked for
  appears in the report, in plain words, with its result
- Lane used, anything NOT TESTED, anything Fable flagged

## Write

- Translate result ids into plain words ("menu closes when you click elsewhere").
- Pick the 3-6 edge cases the owner would care about most; give the full count.
- "Check it yourself" steps come from the test plan, rewritten as clicks with what to expect.
- List every failed check under the headline. Never round failures away.
- Save the report to `.hippostack/evidence/<job-id>/report.md` too, then run
  `node ~/.claude/hippostack/drivers/report-check.mjs <that file>` and fix every line it names until it
  says REPORT OK (no jargon, no raw dates like 2026-12-11, no code or file names). The end-of-job
  hook runs the same check.

## Cost, page, ping

- Cost line: `node ~/.claude/hippostack/drivers/cost.mjs <project> <job-id>`; put its line at the end of
  PROOF. It counts the whole job, this session and its helpers, from Claude Code's own logs.
- Report page: `node ~/.claude/hippostack/drivers/report-page.mjs <project> <job-id>` builds
  `report.html` (proof first, before/after side by side, recordings, every check) and opens it.
  Tell the owner the page is open; the terminal report stays short.
- **Ping:** if the job ran over 10 minutes, or the owner seems away, send one phone
  notification with the PushNotification tool (load it with ToolSearch if needed):
  "hippostack: <headline>. Waiting for you." Also ping when a job stops to ask the owner. Never
  ping for routine progress.

## Then

Ask the NEXT? question and stop. Do not save, push, open a PR or deploy until the owner answers.
Their answer goes to `hippostack-ship`. If they report a miss, it goes to `.hippostack/rules.md` first.
