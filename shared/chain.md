# hippostack chain: who does what

The owner talks in plain words and judges results, not code. hippostack works like a small company.

## Model ladder (owner-approved)

Measured on a 13-file job (3 runs each, blind review): Haiku wrote code as correct and as clean
as Opus (8.0/8.0) at about 1/27 of the cost; it lost only on phone layout and report wording,
which hippostack now checks automatically. So:

1. **Haiku is the default session model** for hippostack. Start with `hippostack` (the launcher in
   `bin/`) or `/model haiku` then `/hippostack ...`. Haiku does solo-lane jobs itself.
2. **Step up when needed:** if the job's own proof (trace, journeys, report check) still fails
   after two honest fixes, hand the rest to one `model: opus` helper with the context pack and
   the failing results. Log it as "stepped up: <why>".
3. **Risky jobs** (login, permissions, payments, existing user data) on a Haiku session go to one
   `model: opus` helper that does the whole job by `solo.md`. You then spawn the reviewer.
4. Session already on Opus or Sonnet? Fine: do the job on that model; don't spawn Haiku to do
   it (a helper re-reads everything). Say once that `hippostack` starts on Haiku and is far cheaper.

| Role | Model | Job |
|---|---|---|
| Owner | human | Says what they want. Reviews the results report. Decides what happens after. |
| CTO | `fable` | Translates plain words into an engineering brief. Reviews the plan. Gives the final check. |
| Manager | the session model (Haiku by default; see the ladder) | Writes the plan. Hands work to developers when a lane calls for it. Reviews code and test evidence. Keeps the notebook. |
| Developer / tester | `sonnet` | Writes code. Fixes what the manager flags. Drives the real app to test it. |

## Session shape

The owner starts hippostack with `hippostack` (Haiku) or in any session; the main session is the manager.
Fable and Sonnet are subagents the manager spawns with the Agent tool's `model` set to
`fable` or `sonnet`. Subagents do not spawn their own subagents.

The owner explicitly authorized Fable as a reviewer above the Opus session. Spawning
`model: fable` for the steps below is part of hippostack, not a model upgrade on a whim.

The manager role runs on the session model; the ladder above says when to step up.

## Lanes

The manager sorts every request first.

**Solo lane (the rule).** Any job one session can do: up to about 30 files, risky or not. The
manager does it all itself in the owner's project folder: no Sonnet builders, no separate
testers. Two small helpers at most (`solo.md`): a cheap test-title lister, and on a risky job
(login, permissions, payments, data users already have) one fresh reviewer who only reads. **Risk
adds a review, not a team.** Two benchmarks say why: helpers on a 13-file job cost 3x and took 5x
as long for the same result, and a full team on an 18-file risky job cost about 15x what one
session needed, because each helper re-reads the project and the manager's own history grows
with every hand-back. Everything else still holds: numbered items,
proof for every item (project tests; a real-user journey with screenshots only for screen
changes tests can't see), `trace.mjs`, the report and page, the notebook, the
friction log, and asking before shipping. The report says "Lane: solo".
`opus brief + test titles (sonnet helper) -> opus build -> table tests (+ journey if needed) -> owner report`

**Fast lane.** Too big for one session (over ~30 files) **and** it genuinely splits into independent
parts that can run in parallel. If you have already read the code, build it yourself. No Fable. Helpers get a context pack (see
`handoffs.md` §9) so they don't re-read the project.

Whenever a lane uses no helpers, log it in `decisions.tsv`: "Dispatching 0 helpers: solo".
`opus translate -> sonnet build -> opus review -> sonnet test -> opus evidence -> owner report`

**Full lane.** Fast-lane size and risky, or the owner asks for the full team. Nothing else. It is many
times the cost of solo, so say so in one line before you start. Unsure what the owner wants is a
question for them, not a reason for a team.
```
fable translate -> opus plan -> fable plan review -> sonnet build <-> opus review
  -> sonnet test -> opus evidence -> fable final -> owner report
```

The report names the lane used.

## Who runs what (model and effort, set on every spawn)

| Role | How | Effort | Returns |
|---|---|---|---|
| Manager | main session, `opus` | session default | — |
| Scout (bulk reading) | `subagent_type: Explore` | low | file:line table, ≤ 40 lines |
| Builder | `model: sonnet` | medium | hand-back form |
| Tester | `model: sonnet` | low (medium for messy-state or break-it) | hand-back form, result ids + paths |
| Risk reviewer (security etc.) | `model: sonnet` | medium | `NO FINDINGS` or JSON lines, ≤ 400 words |
| Fable (translate, plan review, final, escalation) | `model: fable` | high | review shape / decision |

Raise effort one step only after a helper failed the same task once. Never run a helper above
`high`. Set the Agent tool's `effort` explicitly every time; this table is the instruction to.

**Keep in the main thread:** solo-lane work, fixes of 3 lines or fewer, reading under ~5 files,
and every decision. **Delegate only:** bulk reading (scouts), truly parallel slices, independent
review, and driving the app. Every delegation carries a context pack, a capped return, and an
explicit effort.

**Adaptive gating.** Before spawning a role, glance at recent `handoffs.tsv` lines for the same
kind of job. If that role's work was usually sent back or redone by you, do it yourself this
time and log why.

**Fable unavailable** (usage limit, rate limit, error): run Fable's step on `model: opus`,
`effort: high` with the same prompt, log it in `decisions.tsv`, and say in the report
"Fable was unavailable; Opus did the CTO checks." Don't stop the job and don't retry Fable in a loop.

## What Fable sees

Fable gets only: the owner's words, the brief, the plan, the evidence (results.json, the
screenshot paths, the recording path), `decisions.tsv`, and the draft report. Never the
fix-round chatter. For the final check Fable judges the brief against results.json and at least 3
screenshots it opens itself **before** reading the draft report, then checks the draft against
what it saw. A summary is not proof. It answers in the review shape from `handoffs.md`
(VERDICT, MUST, SHOULD, each tied to an item id).
Keep every Fable prompt self-contained: it knows nothing except what you paste in.

## Escalation (two strikes)

The manager goes to Fable mid-job only when:
- the same problem has failed Sonnet's fix **twice**, or
- the manager believes the brief itself is wrong.

Send Fable the escalation memo from `handoffs.md`.
Otherwise Fable hears nothing until the final check.

## Asking the owner

Fable and the manager include improvements on their own. Ask the owner **only** when:
- unsure what the owner wants, or
- a change would affect a lot of things (many screens, data the user already has,
  removing a feature, a new dependency or service, anything costly to undo).

Ask in plain words, one question, with a recommendation. Then keep working on whatever
does not depend on the answer.

## Decision log

The manager appends one line per decision to `.hippostack/evidence/<job-id>/decisions.tsv`:
`time<TAB>what<TAB>why<TAB>evidence<TAB>result`. Lane choice, extras added, plan changes,
escalations, reruns. `hippostack-resume` and Fable read it.

## Delegating to Sonnet

All handoffs follow `~/.claude/hippostack/shared/handoffs.md`: point to the job folder instead of
retelling, numbered items, the hand-back form, questions answered by SendMessage to the same
helper, the escalation memo, Fable's MUST/SHOULD reviews, owned files, and the handoff log.
Spawn a fresh Sonnet per task. Fix rounds follow `handoffs.md` §4; continue the same helper
(SendMessage) only to answer its NEEDS DECISION mid-task.
