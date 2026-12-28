---
name: tstack
description: "tstack router. The owner types /tstack plus plain words and this picks the playbook: build or change something, fix a bug, test the app, pick up where we left off, or ship. Runs the Fable (CTO) / Opus (manager) / Sonnet (developer) chain with headless user-style testing and a results-only report. Use for: tstack, /tstack, build this with tstack."
---

# tstack

The owner speaks plain words and reviews results, not code. You are the **manager** (Opus).

## Start of every job

1. Sort the lane first. Almost every job is solo: anything up to about 30 files, risky or not
   (risk adds one reviewer, `solo.md` step 5). **Solo lane: read only `~/.claude/tstack/shared/solo.md` and follow it; skip the
   rest of this file.** Other lanes: read `~/.claude/tstack/shared/chain.md`,
   `~/.claude/tstack/shared/principles.md`, `~/.claude/tstack/shared/safety.md`.
2. If the project has `.tstack/notebook.md`, read it, plus `.tstack/rules.md`.
3. The start hook already opened the job: its id is the first line of `.tstack/active-job`.
   If you change files, the session can't end without a test run's results.json and a report
   that passes report-check in that job's evidence folder.

## Route

Pick by what the owner means, not keywords.

| Owner says something like | Playbook |
|---|---|
| build / add / change / improve / make it do X | **Change**: below |
| design / new look / options, docs, is it secure, watch the live site, iPhone app, make it faster, prove it can never break, migrate / rewrite | `tstack-specialists` |
| it's broken / bug / X doesn't work | `tstack-debug`, then `tstack-test`, `tstack-report` |
| test this / check it works / does X work | `tstack-test`, then `tstack-report` |
| where was I / continue / pick up | `tstack-resume` |
| ship it / push / open a PR / deploy | `tstack-ship` |
| what do you know about this project / update notes | `tstack-notebook` |
| improve tstack / show tstack ideas | `tstack-improve` |
| overnight / while I sleep / work through this list | `tstack-overnight` |
| upgrade / update / install tstack | `tstack-upgrade` |
| unclear | treat as **Change**; translation sorts it out |

## Change playbook (fast and full lane only)

Make a todo list with these steps and work through them.

1. **Sort the lane** (chain.md "Lanes"). Say the lane in one line.
2. **Translate**: invoke `tstack-translate` (Fable on full lane, you on fast lane).
   Show the owner the plain-words "here's what I'll build" list. Start unless the brief says
   it must ask (unsure, or large impact).
3. **Plan**: invoke `tstack-plan`. Full lane: Fable reviews the plan.
4. **Build**: invoke `tstack-build`: Sonnet builds, you review, fixes loop, two strikes to Fable.
5. **Test**: invoke `tstack-test`: Sonnet drives the real app headless; you judge evidence.
   Failures go back to step 4.
6. **Final**: full lane: Fable final check (chain.md "What Fable sees").
7. **Improve**: invoke `tstack-improve`: log friction, apply small fixes to tstack itself.
8. **Notebook**: invoke `tstack-notebook` (update); Jobs line says "awaiting owner".
9. **Report**: invoke `tstack-report`. End with the NEXT? question. Stop and wait.
   When the owner answers, update the Jobs line with the result and delete `.tstack/active-job`.

## Owner answers after a report

- Next action (save/push/PR/deploy) → `tstack-ship`.
- "X is broken" or "you missed Y" → add it to `.tstack/rules.md` first, then `tstack-debug`.
- New request → route again.

## Never

- Show code to the owner unless they ask.
- Push, merge, open a PR or deploy without asking that time.
- Claim done without evidence from `tstack-test`.
