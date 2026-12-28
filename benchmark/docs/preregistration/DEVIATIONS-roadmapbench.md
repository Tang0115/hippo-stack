# RoadmapBench deviations

## 1. ruf-0.12.0 dropped before any agent run (Dec 20, 21:45 CST)
Grader check: the gold solution (solution/solve.sh) scores 0. Cause: `cargo build -p ruff` fails with
"failed to get `salsa` as a dependency of package `ruff_db`": the reference change needs a salsa revision that is not
cached in the image and cannot be fetched inside the container, so the tests run the old prebuilt binary. A benchmark
environment problem, not the agents'. Dropped per the prereg rule (gold must score 1); 19 tasks remain.

## 2. Grader check uses solution/solve.sh (Dec 20, 20:05 CST)
dsl-2.1.0's solution needs build-file edits beyond changes.patch (workspace member, versions); solve.sh makes them.
The first check applied only the patch and wrongly scored dsl's gold 0. Agents are graded from their own patch, as in
round 2; only the sanity check changed.

## 3. Fifth arm added before any agent run: tstack-v4g-opus (Dec 21, 10:30 CST)
Owner-approved. The four preregistered arms had plain, pstack and gstack pinned to Opus 5.5 but tstack-v4g on its real
flow (Haiku session, real role models). In round 2 the Haiku-led tstack arm was the weakest and the Opus-pinned tstack arm
second best, so a loss by tstack-v4g alone could not separate "tstack" from "Haiku". The new arm runs the same frozen
tstack v4g home (f053635) pinned to Opus 5.5 for the session and every role, exactly like the other three. Nothing in
tstack changed. 19 tasks x 5 arms = 95 runs. The cost stop moves from $450 to $600 to cover the added arm (owner approved
about $50-150 extra). Decided from round 2's SWE-Bench Pro results only; no RoadmapBench result had been seen.

## 4. Scheduler restarted to add a billing fallback (Dec 21, about 11:10 CST)
Owner added a second organisation's API key as a billing fallback: credits account first, then that key, then the
owner's plan. The scheduler's switching rule was fixed so running out of the credits account no longer marks the API key
as spent. Restarting the scheduler (11:04) stopped 3 runs in progress on vbt-1.1.0: gstack (17 min in), plain (5 min)
and tstack-v4g (3 min). Their containers were removed and those runs start again from scratch. Two runs had already
finished and been graded (vbt-1.1.0 pstack and tstack-v4g-opus) and are kept. Which account
pays for a run does not change the model, settings or limits the agent gets.

## 5. Billing moved to the org API key now (Dec 21, about 11:13 CST)
Owner asked to stop using the credits account. Scheduler restarted with the org API key first, then the owner's plan; the
credits account is no longer used. Runs in progress were stopped, their containers removed, and they start again from
scratch (listed in results/run-all.log just before the restart line). Billing does not change what the agent gets.

6. Cost stop raised from $600 to $800 (owner, Dec 21 12:19 CST). After 10 runs the per-arm average x 19 tasks projected about $690 (gstack about $20/run), so $600 would have cut gstack and Opus tstack short. Billing order unchanged: org API key, then the owner's plan. Only the guard was restarted; no run was touched.

7. plr-1.0.0's image has no git repo in /app, so run setup (git rev-parse HEAD) failed for all 5 arms at 18:58-19:02Z (no agent ran; nothing was spent). run.mjs now runs `git init` when /app is not a repo, before the usual baseline commit; identical for every arm and a no-op on the other 18 images (all checked). plr-1.0.0 rerun for all 5 arms by a second scheduler (unit swebp-rb-plr, 1 agent, org key first). Backup bin/run.mjs.bak-gitinit.

8. PAUSED Dec 21 13:55 CST by the owner: Claude Opus 5.6 and Sonnet 5.6 were released the same day. All RB units, the cost guard and the queued v4g SWE rerun were stopped; in-progress run containers removed. Finished Opus 5.5 runs are kept as a pilot only. The owner may redo everything on the 5.6 models.

- **Dec 26 2026 ~08:20Z: model-pin gap (small arms).** In `navidrome-874b17b8 pstack-cc-haiku` (VM, SWE) the Haiku main session called pstack's `poteto-agent` with an explicit `model: "opus"` (pstack's skill asks for Opus workers), and that subagent's 18 requests went to `claude-opus-5`, although every alias and `CLAUDE_CODE_SUBAGENT_MODEL` were set to the pinned model. The harness records it in the run's `violations`. Checked all runs so far on both machines: this is the only one with another model; no main Opus run reached `claude-opus-5`. Handling (decided before more results were seen): harness unchanged, so all runs keep one setup; runs with a model violation are not valid instances of a pinned arm: the primary small-model analysis excludes them, a sensitivity view includes them, and the count per arm is reported. If they become common, rerun them with the gap closed (needs its own addendum).
