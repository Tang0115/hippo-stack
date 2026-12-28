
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

## Dec 27 23:25Z (17:25 CST): end of the native runs, and how rule 3 was applied

- All native runs had ended by 23:15Z, before the 00:00Z cutoff, so the cutoff stopped nothing. The two lane schedulers were then stopped by hand (they had nothing left to start).
- The last Codex window started 18 gstack-full runs at 19:10Z (8 SWE, 10 RB). Codex hit its limit at 20:35Z. 6 SWE runs ended cleanly and count. 10 runs ended on the limit (endedBy infra). 2 RB runs (dsl-2.2.0, slt-1.0.0) hit the limit partway, carried on without Codex to the 240-minute cap and were graded (reward 1 each). Rule 3 leaves out any gstack-full run that hits the Codex limit, so these 2 are left out too. The check is a grep of each graded gstack-full run's Codex sessions and Claude transcripts for the limit message (cxchk.sh); native.py now takes its output (--codex-check) and drops runs with hits > 0. The report also gives the result with the 2 included, as a sensitivity check.
- Idle regrade of the one new native failure (rb-runs56/mko-3.0.0-tstack-full, 0.375) on the PC matched the official grade. All 24 failed or partial native grades regraded once match, so no second pass and no corrected native grade.
