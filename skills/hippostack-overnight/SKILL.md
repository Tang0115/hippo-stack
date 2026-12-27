---
name: hippostack-overnight
description: "hippostack overnight mode: the owner queues several requests before bed; hippostack works through them one by one with the full chain, never blocks on a question, never ships, and leaves one report page per job plus a morning summary waiting for decisions. Use for: overnight, while I sleep, work through this list, queue these, hippostack overnight."
---

# hippostack-overnight

Read `~/.claude/hippostack/shared/chain.md`, `~/.claude/hippostack/shared/safety.md` and
`~/.claude/hippostack/shared/handoffs.md` first.

## 1. Take the queue

Write the owner's requests to `.hippostack/queue.md`, one per line, numbered, in their words:
```
1. [ ] add dark mode to settings
2. [ ] the save button sometimes does nothing
```
Show the list back in plain words and say "Working through these now. Nothing gets pushed or
deployed; you'll decide each one in the morning." Then start. Don't wait for a reply.

## 2. Work each one

For each line, in order, run the normal `hippostack` playbook with these changes:
- **Never block on the owner.** Where a job would ask (unsure, or big impact), pick the safer,
  smaller option, note it as `DECISION NEEDED` in that job's report, and keep going. If the
  question decides the whole job, stop that job at the plan, write the question in its report,
  and move to the next line.
- **Never ship.** No save/merge, push, PR or deploy. Every job ends at its report.
- Each job runs on its own branch `hippostack/<job-id>`. A later job that needs an earlier one's
  change starts from that branch, and says so in its report.
- Mark the line `[x] <job-id> done`, `[!] <job-id> needs you`, or `[-] <job-id> failed: <why>`.
- Time cap per job: 90 minutes. Over → stop it, report what's done, move on.
- If something breaks the environment (app won't start, disk full), stop the whole queue and
  write why in the summary.

## 3. Morning summary

Write `.hippostack/morning.md` and build each job's report page
(`node ~/.claude/hippostack/drivers/report-page.mjs <project> <job-id> --no-open`):

```
Good morning. Overnight: <n> jobs.
✔ <job one line>        → report: <path to report.html>     My pick: <action>
⏸ <job one line>        → needs you: <the one question>
✖ <job one line>        → why it stopped
Cost: <sum of each job's cost line>
```

Then send one phone ping (see `hippostack-report` "Ping"): "hippostack overnight done: <n> ready,
<m> need you." Don't open report pages; the owner opens them in the morning.

## 4. When the owner is back

Go through the jobs one at a time, in queue order: show the report page, ask its NEXT?
question, and do what they choose with `hippostack-ship`.
