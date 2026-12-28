# Deviations, Opus 5.6 rerun

(The file DEVIATIONS.md from the 5.5 round is kept alongside for history.)
- Smoke test passed (5/5 solved, Opus 5.6 in every pinned arm, no 5.5 calls, no leaks); harness unchanged after it, so its 5 runs count. Full chain started 2026-12-21 14:31:54 (unit swebp-chain56, /root/swebp/chain56.sh).
- 2026-12-21 14:47:54: gstack's Alpine (musl) home was broken since its Dec 19 build: gstack ./setup failed (perl: command not found), so none of gstack's skill folders (/autoplan, /review, /qa ...) existed in musl containers. Found by the round-2 loss analysis (webclients gstack runs: "/autoplan isn't installed"). Rebuilt with perl added (/root/swebp/build-gstack-musl.sh): 13 skill folders, same as the glibc home; new sha256 672a353601e92a1c668fc6bf18c5a8d44ac1f33eb5141c8fa25b33b2cca876f0 (old kept as homes/gstack-musl.tar.broken-dec19). gstack's browser cannot start on Alpine (missing Chromium libraries), so /qa runs without a browser on the 10 musl tasks; not fixable from the home alone, disclosed. Swapped in before any musl gstack run of the 5.6 rerun started, so no 5.6 run was affected.

- **Dec 26 2026 ~08:20Z: model-pin gap (small arms).** In `navidrome-874b17b8 pstack-cc-haiku` (VM, SWE) the Haiku main session called pstack's `poteto-agent` with an explicit `model: "opus"` (pstack's skill asks for Opus workers), and that subagent's 18 requests went to `claude-opus-5`, although every alias and `CLAUDE_CODE_SUBAGENT_MODEL` were set to the pinned model. The harness records it in the run's `violations`. Checked all runs so far on both machines: this is the only one with another model; no main Opus run reached `claude-opus-5`. Handling (decided before more results were seen): harness unchanged, so all runs keep one setup; runs with a model violation are not valid instances of a pinned arm: the primary small-model analysis excludes them, a sensitivity view includes them, and the count per arm is reported. If they become common, rerun them with the gap closed (needs its own addendum).

## Dec 26 2026, 07:37-12:57Z: a leftover PC-to-VM copy rewrote VM files with identical bytes
A single-stream copy (unit swebp-xfer on the PC, started 07:37Z) re-sent node, the harness code and rb-data to the VM while VM runs were going. It was stopped by hand at 12:57Z, before it reached the stack bundles.
- The files it wrote match the PC byte for byte: harness code and arms.json (20 files, sha256 identical), and the test, task.toml and instruction files of all 19 RoadmapBench tasks. No SWE-Bench Pro task file was touched.
- Node was rewritten at about 07:37-07:47Z. This explains the one grade error, vuls-e1fab805 gstack-haiku "spawn ETXTBSY" at 07:43Z; that run was regraded by hand (reward 1).
- Each task's test files were rewritten within 1-4 s; no VM grade finished near those moments. No other run or grade error happened in the window.
- Effect on results: none found. Only a download cache file under rb-data/.cache was left partly written; grading does not read it.

## Dec 26 2026: second model-pin violation (pstack-cc-haiku, element-web-ecfd1736, PC)
Found while reading traces for the rescue analysis. The Haiku session passed model "claude-opus-5-5-high-fast" (a name it read in pstack's skill text) to pstack:poteto-agent; 58 requests were served by claude-opus-5. Re-scan of every small-model run dir (PC 98, VM 204): this and navidrome-874b17b8 pstack-cc-haiku are the only two. Same handling: left out of the primary same-model analysis, included in the sensitivity view; harness unchanged. Both cases are pstack-cc-haiku, i.e. pstack's skill text steering a Haiku session to ask for Opus workers.

## Dec 26 2026, 19:40Z: one small-model run killed by a scheduler restart (third task move)
The PC was drained before the third move so no long run would be killed, but after about 2 hours one run was still going
(element-web-66d0b318 gstack-sonnet, about 2 hours in) while 5 of the 6 slots sat idle. The scheduler was restarted
anyway; that run was stopped before it finished and was never graded, and it reruns from the start, as the 6 runs stopped by
the 14:33Z restart did. No result was looked at. An orphaned grading container from the 14:33Z restart was also removed:
all 8 runs of its task (ansible-d62496fe) already had grades.

## Dec 26 2026, 21:15Z: two young runs stopped by the fourth-move restart
The scheduler restarted when every agent run on the PC was under 20 minutes old. Two runs (openlibrary-7cbfb812
tstack-haiku and plain-haiku) were stopped before they finished, were never graded, and rerun from the start. No result was
looked at.

## Dec 27 2026, ~13:45Z: 196 native runs ended on a usage-limit message and were rerun
The owner's weekly Claude limit ran out about 03:00Z, after which Claude Code answered every native run with "You've hit
your weekly limit · resets 9am (UTC)" as an ordinary final message. The harness took that as a finished run, so 196 native
runs (152 SWE, 44 RoadmapBench; 182 with an empty patch, 14 cut off part way) were graded as empty or partial attempts. They
are set aside unchanged in /root/swebp/invalid-limit/ on the VM. run.mjs now marks a run that ends on a limit message as
'infra', so the scheduler pauses for the limit and reruns it; valid runs are unaffected. All 196 were rerun after the
weekly reset with the same arms and settings. No original, small-model or pstack-cc run had a limit message (scan of every
run on both machines).

## Dec 27 16:20Z: gstack-full runs that hit the plan's Codex usage limit are rerun in a Codex lane

What happened. gstack-full uses Codex (the owner's ChatGPT plan, signed in on the VM) as its outside reviewer. The plan's Codex quota ran out twice: at 02:41Z (reset 06:21Z) and at about 15:26Z (reset 19:07Z, from Codex's own message "try again at 7:07 PM"). When the quota is out, gstack follows its own documented fallback (CODEX_MODE: quota_exhausted, no more Codex calls, Claude-only adversarial pass), so those runs did not run gstack as designed.

What was found. A scan of every graded gstack-full run for Codex's limit message (in the run's Codex sessions) or for "CODEX_MODE: quota_exhausted" (in its transcripts) found 5: SWE ansible-e9e60012 (02:41Z), element-web-66d0b318, openlibrary-0dc5b20f, openlibrary-b67138b3, qutebrowser-e70f5b03 (15:26Z to 15:50Z). They were moved, grades and all, to /root/swebp/invalid-codex/ and are not used. No other arm uses Codex.

What was changed.
1. bin/run.mjs (both harnesses): a codex arm whose Codex session or transcript shows the limit is marked endedBy 'infra' with lastResult "Codex usage limit: ..." and resetAt from Codex's message, so it is never graded. While /root/swebp/caps/codex-hold exists, a codex arm started outside the Codex lane (CODEX_LANE unset) exits at once without touching its run folder.
2. 12 gstack-full runs in flight at 16:17Z were stopped (10 RB, 2 SWE) because the quota was already out and each would reach a Codex step before the reset: SWE NodeBB-8168c6c4, teleport-2b15263e; RB dsl-2.1.0, dsl-2.2.0, fal-2.0.0, fbr-2.37.0, glz-3.0.0, mko-3.0.0, opt-2.0.0, plr-1.0.0, slt-1.0.0, spc-3.1.0. Three of them had already hit the limit. RB prm-5.0.0 had a working Codex probe and was left running; it is scanned when it ends. The main schedulers drop gstack-full after 3 held tries; no other arm is affected.
3. Codex lane: at 19:10Z a one-time timer (cx-lane.sh) lists every task with no valid gstack-full grade, moves any newly found limit-hit runs to invalid-codex, and starts two gstack-only schedulers (CODEX_LANE=1) with their own run folders (runs56-cx, rb-runs56-cx; 6 SWE and 3 RB at once). Their run-all.mjs waits until Codex's stated reset when a run hits the limit, instead of retrying every 30 minutes. Lane results are moved into the main run folders when both are done.

Same arm, prompts, home, model, effort and 240-minute cap as before; only the time the runs happen changes. The report lists the rerun runs and the reason.

## Dec 27 18:15Z: one run wrongly counted as a usage limit
teleport-2b15263e tstack-full (ended 16:58Z) was marked infra because its final message, a PR summary, said "people may reach usage limits sooner", which matched the limit check. It was not graded and reruns from the queue. The check now matches only the short limit line Claude Code itself prints (under 300 characters). No other native run since 13:45Z was affected.

## Dec 27 18:12Z: RB tstack-full rerun, because the harness missed work left on tstack's job branch

What happened. tstack's full lane builds on its own job branch (tstack/<job-id>, in /.tstack-worktrees) and lands it in the owner's branch only when the owner says "save" (skills/tstack-ship). The harness graded only the change in the task's checkout (/app). In 10 of the 19 RB tstack-full runs, the session ended with the work on the job branch and asked the owner to save, merge or open a PR. The harness's fixed reply ("Go with your recommendation. Don't push, deploy or open PRs.") did not say save, so the checkout held only tstack's .tstack notes: dsl-2.1.0, dsl-2.2.0, fal-2.0.0, ktx-0.10.0, mko-3.0.0, opt-2.0.0, plr-1.0.0, prm-5.0.0, rat-0.21.0, spc-3.1.0. All 10 were graded 0. The other 9 had landed their work in /app.

Scope. A scan of every graded run on both machines, for an empty source patch plus worktree or branch commands in the transcript, found no other affected run. The two other matches (PC flipt-524f2773 pstack-cc-sonnet, VM plr-1.0.0 plain-haiku) used detached worktrees of the base commit for test comparisons only. SWE tstack-full is unaffected: every run left its change in /app.

What was changed. bin/run.mjs (both harnesses, all arms): if the checkout's patch has no file outside .tstack/, and a tstack job branch (the newest refs/heads/tstack/* that is not a builder's -A/-B/-T branch) has moved past the base, the graded patch is that branch against the base, with .tstack/ excluded. This is what tstack's own save would land. The checkout's patch is kept as model.checkout.patch, and run.json records capturedFrom. The rule cannot fire for a run whose checkout holds source changes, so it changes nothing for any completed run that did.

Rerun. The branches died with the containers, so the 10 cannot be regraded. To avoid giving only the failures a second draw, all 19 RB tstack-full runs were moved to /root/swebp/invalid-capture/ and rerun (unit tsr-rb, 5 at once). They use the same arm, prompts, model, effort and cap. The old 9 that landed their work are kept as a run-to-run check. The report shows the old and new RB tstack-full numbers and says why.

## Dec 27 18:30Z (12:30 CST): stopping rule for the as-designed (native) runs, set before the remaining results are seen

Decision by the owner: the report is due at 22:00 CST (04:00Z Dec 28), so all native runs stop by 18:00 CST (00:00Z). The full-pipeline runs answer "were the stacks run as designed?" through (1) the trace audit in native_validation.md, (2) a paired comparison on a subset of tasks chosen by the rule below, and (3) the published harness and configs. They are not a second full leaderboard.

Rule, fixed now:
1. plain-full, pstack-cc-full and tstack-full keep running on every task (SWE 47, RB 19, with RB tstack-full rerun from scratch, see 18:12Z). Any of their runs not finished at 00:00Z is stopped and left out.
2. gstack-full gets one Codex window, the one that opens at 19:07Z. At 19:10Z the lane starts gstack-full on every RB task without a valid gstack-full run, all at once (RB first, because RB separates the setups and SWE is near ceiling). It also starts SWE tasks without one, 4 at a time, in the scheduler's fixed seeded task order (seed 20261217), until the first Codex limit hit or 20:30Z, whichever comes first. After that no gstack-full run starts. Runs already going continue to their normal end, the 240-minute cap, or 00:00Z, whichever comes first.
3. A gstack-full run that hits the Codex limit, or is still going at 00:00Z, is left out (not as designed or not finished). It is not retried.
4. Analysis: each native setup is compared with plain-full on the tasks where both have a valid run. The 4-way table uses the tasks where all four do. The report gives the task count for each comparison, says that the gstack-full subset was set by this rule, and says the subset can rule out only large differences.
