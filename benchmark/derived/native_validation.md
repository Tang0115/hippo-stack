# Native ("as designed") configurations: validation runs before the counted runs

Status: validation complete Dec 26 2026 (~22:35Z). The counted native runs start after the VM resize. The original benchmark
results are unchanged; the native configurations are reported separately (owner, Dec 26).

**Method.** Each native arm ran once on one SWE-Bench Pro task (ansible-b748edea) in `/root/swebp/smoke-asd` on the VM. These
runs are not counted. Each trace was read with `analysis/trace_check.py`, which reads only the Claude Code transcripts
(main session and subagents), `run.json` and the Codex session files, and never reads `container.env`. Every claim below is
[measured] from those traces unless marked.

## Final configuration of each native arm

| Arm | Prompt(s) | Session | Bundle | Effort | Models | Cap |
|---|---|---|---|---|---|---|
| `plain-full` | task | Opus 5.6 | plain | Claude Code default (observed: medium) | real | 240 min |
| `gstack-full` | `/office-hours {TASK}`, `/autoplan`, `Build it.`, `/review`, `/qa`, `/gstack-ship` | Opus 5.6 | gstack 1.113.1.0 (sha256 unchanged) + Codex 0.174.0 | default (medium) | real, plus Codex on the owner's ChatGPT plan | 240 min |
| `pstack-cc-full` | `/pstack:poteto-mode {TASK}` | Opus 5.6 | pstack-cc minus the `pstack-models` rule (pstack's own defaults) | default (medium); pstack sets its developers to xhigh | real | 240 min |
| `tstack-full` | `/tstack Use the full team. {TASK}` | Opus 5.6 (full-lane manager) | tstack v4g + router fix 86c2b43 | default (medium); tstack sets each spawn's effort | real | 240 min |

Shared by all four: the same scripted reply ("Go with your recommendation. Don't push, deploy or open PRs.", at most 3 per prompt), the same task text, images, hidden tests and grader, WebFetch/WebSearch off, and the same machine (the cloud VM) for every counted run.

## What each validation run showed

**plain-full.** Opus 5.6 at medium for 8 of 8 messages. No subagents. 1.8 min. As intended.

**pstack-cc-full.** Opus 5.6 lead at medium. One `pstack:poteto-agent` developer spawned with `model: opus, effort: xhigh` (pstack's default slug `claude-opus-5-5-xhigh-fast`, mapped by its Claude Code adapter). It ran on Opus 5.6 at xhigh for 24 of 24 messages, and the lead verified. 7.5 min.
- *Not seen on this task:* review panels (Fable, Opus and Gemini seats). pstack calls a panel only when its playbook asks for one.
- *By pstack's design:* its Claude Code adapter puts the Gemini seat on the session model ("A `gemini-*` ... slug: omit `model` so the agent runs on the session model"), so no Gemini is used.

**gstack-full.**
- *First try (not used).* All six stages started, but gstack turned Codex off: `CODEX_SANDBOX: unavailable`, `CODEX_MODE: sandbox_unavailable`. Two causes:
  - the Codex bundle had only the binary, without its `bwrap` sandbox;
  - with `bwrap` present, Docker still blocks Codex's sandbox: user namespaces are denied, and with seccomp and AppArmor unconfined, "loopback: Failed RTM_NEWADDR: Operation not permitted".
- *Fix.* `bwrap` and `rg` were added to the bundle, and `GSTACK_CODEX_NO_SANDBOX=1` was set. That is gstack's own switch: "Use it only inside a container you trust". Codex then runs with full access inside the throwaway run container, which is itself the sandbox. Disclosed as an override.
- *Second try.* All six stages ran: `/office-hours`, `/autoplan` (`GSTACK_RESULT: skill=autoplan status=complete`), the build, `/review`, `/qa` and `/gstack-ship`. Opus 5.6 at medium for 84 of 84 messages. 10.3 min.
  - Codex connected: one Codex session, model `gpt-6.3-astra`, 15,702 tokens. **Correction (Dec 27):** that session is gstack's connection probe (its prompt is "reply OK"), not a review, so Codex did not review anything in this validation run. The counted runs show the same 15,702-token probe whenever Codex was checked but not used. In the counted runs Codex did review in most runs. In the rest, the gstack session skipped it and said consent was missing, although gstack's docs make Codex reviews on by default (an opt-out: `gstack-config set codex_reviews disabled`). That is reported as a finding in the report; the arm's configuration was not changed.
  - *Skipped by gstack's own rules on this task:*
    - `/office-hours` skipped its interview, because the model judged the task fully specified.
    - `/autoplan` took its small-change fast path (3 files) and ran `plan-eng-review` inline, so no CEO, design or DX reviewer subagents ran and Codex was not called there.
    - `/qa` committed the work first (it needs a clean tree).
    - `/gstack-ship` stopped before pushing, because there is no remote and the scripted reply forbids pushing.
  - The larger RoadmapBench tasks are expected to reach the reviewer subagents [hypothesis: to be checked in the counted runs].

**tstack-full.**
- *First try (sentence after the task) and second try (sentence first).* Both went to the solo lane: "Lane: solo", and the Haiku lead coded. **This is a HippoStack bug.** The full-team trigger is defined only in `chain.md` and the README, while router step 1 sends any job under ~30 files to `solo.md` and says to skip the rest. Fixed in tstack commit 86c2b43, which adds one line to step 1. The original benchmark runs never asked for the full team, so their results are not affected.
- *Third try (fix, Haiku session as the launcher starts it).* The model wrote "Lane: full", but most of the chain was skipped. The Haiku manager wrote the code itself. Only a Sonnet spec reviewer and two Fable final checks ran: no Fable translation, no Fable plan review, no Sonnet builders, no tester. 7.5 min.
- *Fourth try (fix, Opus session).* `chain.md`'s full lane names the manager as "main session, `opus`". With that, the whole chain ran in 23.5 min:
  1. `tstack-translate` skill, with a Fable "CTO engineering brief";
  2. the Opus manager's plan;
  3. Fable "CTO plan review";
  4. Sonnet builder at medium ("Build prepare_multipart helper");
  5. Sonnet tester at low ("Test helper in real use");
  6. Fable "CTO final check".
  - Models: Opus 69 messages, Fable 59, Sonnet 21.
- The counted `tstack-full` runs use the Opus session. The Haiku result is reported as a finding: on the session its launcher starts, HippoStack's full lane mostly does not happen.

## Skipped, unavailable or overridden (disclosed)

| Item | Status | Why |
|---|---|---|
| gstack Codex sandbox | overridden: `GSTACK_CODEX_NO_SANDBOX=1` | Codex's bubblewrap sandbox cannot start in Docker; gstack's documented container switch |
| gstack `/office-hours` interview | skipped by the model | task judged fully specified; scripted replies only |
| gstack `/autoplan` reviewer subagents | skipped by gstack's fast path on small changes | gstack's own scope gate; may run on larger tasks |
| gstack `/gstack-ship` push/PR | not possible | no remote; scripted reply forbids pushing |
| gstack Codex review in some runs | skipped by the session model | it judged consent missing; gstack's docs make Codex reviews on by default. Config left unchanged (same for every gstack-full run) |
| pstack Gemini seat | not used, by pstack's Claude Code design | adapter maps it to the session model |
| pstack review panels | not triggered on the validation task | pstack decides when to call them |
| tstack router | fixed (86c2b43) | the full-team request was unreachable |
| tstack session model | Opus instead of the launcher's Haiku | the full lane names an Opus manager; on Haiku the chain was mostly skipped |
| harness effort check | flags every native run as "VIOLATIONS" | the check expects `high`; native arms use defaults. Expected, not a fault |

## Budgets and differences from the main runs

All four native arms share one cap (240 min), one effort policy (each tool's own default), one scripted reply and one machine.

Differences from the main (preregistered) runs:
- effort default (medium) vs high;
- cap 240 vs 90 (SWE) / 120 (RB) min;
- real models vs everything pinned to Opus;
- gstack's two extra stages and Codex;
- tstack's router fix.

Codex tokens are on the owner's ChatGPT plan and are counted separately from Claude tokens.
