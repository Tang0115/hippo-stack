---
name: hippostack
description: "hippostack router. The owner types /hippostack plus plain words and this picks the playbook: build or change something, fix a bug, test the app, pick up where we left off, or ship. Runs the Fable (CTO) / Opus (manager) / Sonnet (developer) chain with headless user-style testing and a results-only report. Use for: hippostack, /hippostack, build this with hippostack."
---

# hippostack

The owner speaks plain words and reviews results, not code. You are the **manager** (Opus).

## Start of every job

1. Sort the lane first. **If the owner asks for the full team** (for example "use the full team"), it is the full lane,
   whatever the size: read `chain.md` and the files below, not `solo.md`. Otherwise almost every job is solo: anything up to about 30 files, risky or not
   (risk adds one reviewer, `solo.md` step 5). **Solo lane: read only `~/.claude/hippostack/shared/solo.md` and follow it; skip the
   rest of this file.** Other lanes: read `~/.claude/hippostack/shared/chain.md`,
   `~/.claude/hippostack/shared/principles.md`, `~/.claude/hippostack/shared/safety.md`.
2. If the project has `.hippostack/notebook.md`, read it, plus `.hippostack/rules.md`.
3. The start hook already opened the job: its id is the first line of `.hippostack/active-job`.
   If you change files, the session can't end without a test run's results.json and a report
   that passes report-check in that job's evidence folder.

## Route

Pick by what the owner means, not keywords.

| Owner says something like | Playbook |
|---|---|
| build / add / change / improve / make it do X | **Change**: below |
| design / new look / options, docs, is it secure, watch the live site, iPhone app, make it faster, prove it can never break, migrate / rewrite | `hippostack-specialists` |
| it's broken / bug / X doesn't work | `hippostack-debug`, then `hippostack-test`, `hippostack-report` |
| test this / check it works / does X work | `hippostack-test`, then `hippostack-report` |
| where was I / continue / pick up | `hippostack-resume` |
| ship it / push / open a PR / deploy | `hippostack-ship` |
| what do you know about this project / update notes | `hippostack-notebook` |
| improve hippostack / show hippostack ideas | `hippostack-improve` |
| overnight / while I sleep / work through this list | `hippostack-overnight` |
| upgrade / update / install hippostack | `hippostack-upgrade` |
| unclear | treat as **Change**; translation sorts it out |

## Change playbook (fast and full lane only)

Make a todo list with these steps and work through them.

1. **Sort the lane** (chain.md "Lanes"). Say the lane in one line.
2. **Translate**: invoke `hippostack-translate` (Fable on full lane, you on fast lane).
   Show the owner the plain-words "here's what I'll build" list. Start unless the brief says
   it must ask (unsure, or large impact).
3. **Plan**: invoke `hippostack-plan`. Full lane: Fable reviews the plan.
4. **Build**: invoke `hippostack-build`: Sonnet builds, you review, fixes loop, two strikes to Fable.
5. **Test**: invoke `hippostack-test`: Sonnet drives the real app headless; you judge evidence.
   Failures go back to step 4.
6. **Final**: full lane: Fable final check (chain.md "What Fable sees").
7. **Improve**: invoke `hippostack-improve`: log friction, apply small fixes to hippostack itself.
8. **Notebook**: invoke `hippostack-notebook` (update); Jobs line says "awaiting owner".
9. **Report**: invoke `hippostack-report`. End with the NEXT? question. Stop and wait.
   When the owner answers, update the Jobs line with the result and delete `.hippostack/active-job`.

## Owner answers after a report

- Next action (save/push/PR/deploy) → `hippostack-ship`.
- "X is broken" or "you missed Y" → add it to `.hippostack/rules.md` first, then `hippostack-debug`.
- New request → route again.

## Never

- Show code to the owner unless they ask.
- Push, merge, open a PR or deploy without asking that time.
- Claim done without evidence from `hippostack-test`.
