# Rerun on Claude Opus 5.6 / Sonnet 5.6 (written Dec 21 2026, before any 5.6 run)

Owner's decision (Dec 21 2026): Opus 5.6 and Sonnet 5.6 were released on Dec 21, so both benchmarks (SWE-Bench Pro hard set, 47 tasks; RoadmapBench, 19 tasks) are redone on them. The Opus 5.5 rounds stay on file as the previous-model result; they are not mixed with this one.

Changed, and only this:
- Every pinned model id claude-opus-5-5 -> claude-opus-5-6 (session, roles, subagents, effort high as before).
- tstack's real-model arm: Sonnet role claude-sonnet-5-5 -> claude-sonnet-5-6, Opus role -> claude-opus-5-6. Haiku 5.5 and Fable 5.2 unchanged (no newer versions).
- Claude Code in the containers 2.1.353 -> 2.1.354 (checksum-verified; first version that knows the 5.6 models). Node 22.23.3 and bun 1.5.0 unchanged.
- Arms (5, both benchmarks): plain, pstack, gstack, tstack-v4g (Haiku-led, real models, as the launcher starts it), tstack-v4g-opus (same tstack, every role pinned to Opus 5.6). Dropped: tstack (v4f), tstack-design (v4f), tstack-full (cost). Stack versions unchanged from the 5.5 rounds: gstack ec10f546, pstack 0.15.51, tstack v4g f053635.
- tstack v4g was changed after diagnosing 3 of the 47 SWE tasks in the 5.5 round; those 3 are reported separately from the other 44. All RoadmapBench tasks are fresh for v4g.

Unchanged: tasks, task order (seeded shuffle), prompts, reply rule, caps, graders, exclusions, 3 agents / 2 graders, billing order (org API key, then the owner's plan).

Smoke test: one SWE task (ansible-e9e60012) x 5 arms first, to check the 5.6 models load and every arm runs. If the harness is not changed after it, those 5 runs count as scored runs; if it is changed, they are discarded and rerun.
aead9ae54d617a27d09cf3c292bada9880b2627be6fa7994ccacadd8f4fae6b2  bench56/arms.json
b3c0ce57adabcfa58811c3233221118d6b197c2c01edeb69b5600784f868d633  bench56/bin/analyze.mjs
1a0b059cc1395a4081daebca6cf494bb82736be9227992719bfd375a9a247dea  bench56/bin/grade.mjs
c519d95226a7052d8c1af9d41ef155e24f539cfbd656fb81b9fc89316fbe4af9  bench56/bin/run-all.mjs
1b5336414691f6e72023a4381bd300b939d567b261d3fc17685b06c7cf42acd2  bench56/bin/run.mjs
52677295280861c7ac6b4690b55adc3807f08fa6bf9306eb9778a246891a6975  bench56/lib/logs.mjs
6080771c7f14e158654b472c1b3bf24c93c239bfbcc9b1953131f4c55a583d5e  bench56/lib/sandbox.mjs
6592e7dbbd61c1979d02f2b13ae4bf4e4fb2ef6d54623e54c7ed2be15afbd587  bench56/lib/session.mjs
cea35aab77210a66a341d0a30fbb05bd1386908623eca366baf8383a9594e111  bench56/lib/task.mjs
8f3fb8edda7db443a0e7aa29757c6180d136ba0b4c4a941fdc3a0160f35db673  homes/runtime56-musl.tar
fdff8aba711f27b01809f27190b45ea661308f439afc352d566d9e64e8dee516  homes/runtime56.tar
c2a127fb6e06d1f907810dd4f5b0894006dd6329bcda1235abf8036904f4f0e2  homes/plain.tar
414e5b06ba27987c047e2036b5ec59b55168b5375a2c41b3fd378345e50e283a  homes/plain-musl.tar
c5863e11441796e51cb6dbbac691fb65212e152c968c5e9fea9ba691ab890645  homes/pstack.tar
b85527c1aa752eba97cbf44c85767f86b4147c74f97a271f35e2327b150cbb60  homes/pstack-musl.tar
ee0d943a33d7c4442c0c4c365a82b8917a43d7de0a104dff689886c7c3a2e548  homes/gstack.tar
c3a508f2fada713fab1a3bc721034dcc21369204c0e4a0eacd57d3a2515e6215  homes/gstack-musl.tar
e237723e9ae3964ae83d0e2879a3b356807fa93d154012afe4cfbc4dd49dd942  homes/tstack-v4g.tar
57e26e7e9fe08834737fedf277ab67cdc2ef87a50a76746db0230ca3393bd462  homes/tstack-v4g-musl.tar

## Addendum, Dec 21 2026 ~16:00 CST, before any v4j run: standalone arm tstack-v4j

Owner's decision: add tstack v4j as a standalone sixth arm to both benchmarks; the five original arms (incl. tstack-v4g) are unchanged and stay the main comparison.
- v4j = v4g (f053635) + one commit (334d425, shared/solo.md only), written from the case-by-case loss analysis of round 2 (Opus 5.5, SWE-Bench Pro): a Haiku lead no longer writes code itself (one Sonnet 5.6 developer, Opus 5.6 if risky); tests go through the entry point the task names with the project's own fixtures; existing tests are not loosened; reviewer findings change code only with a test that fails first; the final diff must contain the source change.
- SWE-Bench Pro: v4j was designed from failures on these same 47 tasks, so its SWE result is in-sample (tuned on the test) and is reported as such, never as the headline. RoadmapBench: all 19 tasks are fresh for v4j; that is its real test.
- Same harness, models, caps, graders as the other arms. Runs on the owner's Claude plan (the org API key is used up), by its own scheduler with 1 agent, alongside the main run.

## Addendum, Dec 22 2026 ~08:00 CST, before any run of these arms: plain-haiku and plain-sonnet baselines

Owner's decision: add plain Claude Code on Haiku 5.5 and on Sonnet 5.6 to both benchmarks, as baselines for a later question (can a layer lift a smaller model toward plain Opus?). Every model name, the main session and every subagent are pinned to that one model at effort high, the same way the other plain-family arms pin Opus 5.6. Harness change: bin/run.mjs got an arm option "pinModel" (backup run.mjs.bak-pin); arms without it run exactly as before (same env, same allowed-model check). These arms are not tuned on anything. They start only after the main 5.6 chain (SWE then RoadmapBench) has finished, with the same 3 agents and 2 graders.

## Addendum, Dec 22 2026 ~08:05 CST, before any run of these arms: layered small-model arms; cost cap removed

Owner's decision: alongside plain-haiku and plain-sonnet, run each layer with every role and the session pinned to the same small model: tstack-haiku/tstack-sonnet (tstack v4g, f053635), pstack-haiku/pstack-sonnet, gstack-haiku/gstack-sonnet. Same prompts, homes, caps and graders as the Opus arms; only the pinned model differs. Question: does a layer lift a smaller model toward plain Opus 5.6? tstack v4g was designed from round-2 failures on the SWE tasks, so the SWE result for tstack arms is in-sample; RoadmapBench is the clean test. Harness change: the pstack plugin is now loaded for any arm whose home is pstack (was: arm named exactly "pstack"); same effect for the pstack arm. gstack's browser can't start on musl images, as for the gstack arm.
Owner also removed the cost stop ($1000 SWE / $900 RoadmapBench): all runs now use the owner's plan. The chain unit was replaced by chain56b.sh with the same steps and no cost check; the running SWE unit was not touched.

## Addendum, Dec 22 2026 ~08:55 CST, before any run of this arm: plain-parallel

Owner's decision: add plain-parallel to both benchmarks. Same as plain (Claude Code, every model pinned to Opus 5.6, effort high, no skills or plugins), except one paragraph after the task text asks it to run independent work through parallel helper agents (explore in parallel at the start; at the end one agent runs the relevant tests while another checks every requirement against the diff). Reason: on 5.6 SWE, plain spawned no helper in 25 of 25 runs, while every stack used helpers; this arm separates "helpers" from "a stack". The paragraph was written before any run of this arm and is not tuned. Runs with tstack-v4k on the standalone 1-agent scheduler, after the v4j arm.

## Addendum, Dec 22 2026 ~08:00 CST, before any v4k run: standalone arm tstack-v4k

Owner's decision ("just out of curiosity"): add tstack v4k as a standalone seventh arm to both benchmarks; all earlier arms are unchanged.
- v4k = v4j (334d425) + one commit (8cae7a2), written after seeing the first half of the 5.6 SWE results: (1) the lead no longer writes a brief or explores; it hands the task's exact words to one Opus 5.6 developer at once; (2) a PreToolUse hook denies the lead session (calls without agent_id) any edit to project files while a tstack job is open, because v4j's written rule was ignored in 14 of 41 runs; (3) no test-title helper; a read-only reviewer runs only when the request has more than five separate asks or the diff touches more than eight source files.
- SWE-Bench Pro: v4k was designed after seeing 5.6 results on these same tasks, so its SWE result is in-sample and is reported as such. RoadmapBench: fresh for v4k; that is its real test. Neither replaces the main comparison.
- Same harness, models, caps, graders. Owner's plan only, its own scheduler, 1 agent, started only after the v4j arm finishes.
- v4k smoke (Dec 22, ~09:30 CST, toy repo, not a benchmark task) passed: the Haiku lead handed the job to an Opus 5.6 developer, the job finished with results and report, and a direct edit by the lead was denied under bypassPermissions. It also showed the hook wrongly denied the lead's sed edit of its own report under .tstack/. Fixed before any v4k benchmark run: v4k = 8cae7a2 (only hooks/lead-hands-off.sh and its test changed vs 9748c03); the homes were patched in place (old tars kept as .bak-9748c03).
- v4k effort change (owner, Dec 22 ~22:55 CST), before any v4k benchmark run. Transcripts of the Haiku-led arms showed that helpers spawned without an effort run at the lead's effort: in tstack-v4j the Sonnet developers ran at medium (766 messages), while plain runs Opus at high. v4k spawned its Opus developer and reviewer with no effort, so they would have run at medium. v4k = 04aaa7b: only shared/solo.md changed, both spawns now say `effort: high`. The homes were patched in place (old tars kept as .bak-8cae7a2). The v4k smoke is re-run and its transcript checked for the developer's effort before the arm starts. v4g and v4j results are unchanged and are reported as run (their developers at medium).
- v4k smoke 3 (Dec 22 ~23:05 CST) showed 04aaa7b did not work: the Haiku lead spawned the developer with model opus but left out effort, and the developer ran at medium. v4k = 28b4001: the solo lane now spawns two agent types, tstack-developer and tstack-reviewer (agents/*.md, linked into ~/.claude/agents by install.sh), whose definitions fix model opus and effort high, so the lead has nothing to pass. Homes patched in place (old tars kept as .bak-04aaa7b). Still before any v4k benchmark run; the smoke is re-run.
- v4k smoke 4 (Dec 22 ~23:15 CST) passed on 28b4001: the lead spawned subagent_type tstack-developer, which ran claude-opus-5-6 at effort high (lead: claude-haiku-5-5 medium); the job finished with results.json and report.md.

## Addendum, Dec 23 2026 ~22:45 CST, before any SWE or RoadmapBench run of the small-model arms: start them now, 2 agents

Owner asked to speed up the benchmark. The 8 small-model arms (plain, tstack, pstack and gstack on Haiku 5.5 and Sonnet 5.6) now start right away instead of after the main 5.6 chain, with 2 agents and 1 grader instead of 3 and 2, running in parallel with the main RoadmapBench run and the v4k chain. Reason: the PC had spare capacity (16 cores at load ~6, 21 of 27 GB free); 2 agents keeps memory headroom for the 6 GB RoadmapBench containers. Each run is still its own container with the same prompts, homes, caps, model pins and graders, so rewards are not affected. Minutes per run can rise a little from shared CPU and shared rate limits; time results from this point on are reported with that caveat, for these arms and for main-chain runs that overlap them.

## Addendum, Dec 23 2026 ~22:50 CST, before any RoadmapBench run of the small-model arms: small RoadmapBench starts now too

Owner said the PC is free and more runs can go in parallel. The small-model RoadmapBench step (same 8 arms) starts now with 1 agent and 1 grader, beside the small SWE step (2 agents), instead of after it. Same isolation, prompts, homes, 120-minute cap and graders; rewards are not affected. The time caveat in the addendum above applies to it.

## Addendum, Dec 24 2026 ~07:40 CST: early small-model start undone; overloaded small runs set aside

Starting the small-model arms early (addenda of Dec 23 ~22:45 and ~22:50) overloaded the PC: load average reached ~22 on 16 cores, mostly from CPU-heavy RoadmapBench builds, and two small-model SWE runs hit the 90-minute cap. A capped run under overload is not a fair result, so all 11 small-model runs made since then (8 SWE, 3 RoadmapBench) were moved to _overload-1224 (run folders) and *.overload-1224.jsonl (rows), and will be rerun. The Dec 22 smoke runs (ansible-e9e60012) are kept. The small-model arms now start only after the main RoadmapBench run ends, as first planned: SWE with 2 agents and RoadmapBench with 1 agent, beside the v4k chain (1 agent).
Also at 07:12 today a status check (systemctl is-active) failed under load, and the chain waiters took it for "ended" and exited; the runs themselves never stopped. The waiters were replaced by ones that count a unit as ended only after three checks a minute apart. Main-arm and v4k runs that hit the time cap while the PC was overloaded (Dec 23 22:41 to Dec 24 ~07:30) will be listed in the results and rerun under normal load before analysis.

## Addendum, Dec 24 2026 ~08:00 CST: 5 runs at once

Owner asked to run more in parallel within what the PC can handle. Plan: at most 5 agent runs at once. Now: main RoadmapBench 3, v4k 1, small-model SWE 1. After the main RoadmapBench ends: v4k 1, small-model SWE 2, small-model RoadmapBench 2. Load is watched (alert at load average 20); runs that hit the time cap while load is above 20 are rerun under lower load before analysis.

- Dec 24 ~09:35 CST: disk overload (IO full-stall ~35% while two RoadmapBench Kotlin builds ran). The small-model SWE run was stopped (back to 4 runs); its unfinished run (element-web-772df302 gstack-sonnet) was set aside and will rerun. Small SWE resumes at 2 agents when the main RoadmapBench ends.
- Dec 24 ~09:55 CST: the IO stalls continued at 4 runs while Linux-side writes were only ~15 MB/s, so they come from the disk under WSL rather than the number of runs. The small-model SWE run was restored (5 runs). The cap-rerun rule stands: runs that hit the time cap during sustained IO stall (5-minute full-stall above 20%) are rerun before analysis.

## Addendum, Dec 24 2026 ~20:55 CST: small models last

Owner's decision: run the small-model arms after everything else, to finish the main results sooner. Small-model runs paused (the unfinished one set aside to rerun; finished ones kept). The v4k RoadmapBench step runs 2 agents beside the main RoadmapBench (3), then 4 agents once the main run ends. After it: small SWE 3 agents + small RoadmapBench 2 agents. Same prompts, homes, caps and graders throughout; the cap-rerun rule for sustained IO stall stands.

## Addendum, Dec 25 2026 ~00:00 CST: cap reruns, before any analysis

The main RoadmapBench run ended Dec 24 23:37 CST. Applying the cap-rerun rule (addenda of Dec 24 ~07:40, ~08:00, ~09:55), read literally and fixed before any rerun:
- Rerun every run that hit the time cap and either overlapped the overload window (Dec 23 22:41 to Dec 24 07:30 CST, no IO log yet) or had at least one minute with 5-minute IO full-stall above 20% (io-pressure.log, from Dec 24 09:48 CST). No other threshold.
- Main-arm and v4k runs that qualify: SWE webclients-e65cc5f3 plain-parallel, teleport-eda668c3 plain-parallel, flipt-c188284f tstack-v4k; RoadmapBench dsl-2.2.0 plain/pstack/gstack/tstack-v4g-opus, dsl-2.1.0 gstack/tstack-v4g-opus, tpl-3.0.0 gstack, ktx-0.10.0 gstack, mko-3.0.0 gstack, prm-5.0.0 plain/pstack/gstack/tstack-v4g-opus, opt-2.0.0 gstack. Small-model runs that qualify (flipt-524f2773 gstack-sonnet and gstack-haiku) rerun in the small-model step.
- Each qualifying run is rerun once and the rerun stands, whatever it gives, even if it caps again. The IO stalls come from the disk under WSL and cannot be removed, so reruns run at the same 5-runs-at-once load.
- Run folders moved to _caprerun-1225, rows to results/*.caprerun-1225.jsonl. The report gives the first-try results too. Caveat: only capped runs get a second try, which can only help arms that cap more often (mostly gstack); failures that were not caps are not retried.
- Schedule: v4k RoadmapBench 3 agents, cap reruns 1 RoadmapBench + 1 SWE agent (chain5). Then the spare slot goes to small SWE (1 agent); when either RoadmapBench unit ends, the other takes 4; small models fully start after both.
- Dec 25 ~06:40 CST, infra: runs "adopted" after a scheduler restart were dead (their run process is killed with the old unit), and 4 v4k-step runs sat idle ~7h. run-all now removes such containers and reruns those runs from scratch. No run result is affected: dead runs left no rows.
- Dec 25 ~09:10 CST, owner OK: up to 6 runs at once, RoadmapBench at most 4 (memory: ~5-6 GB per RoadmapBench container on 27 GB) plus SWE 2. Small SWE goes to 2 agents now. When the v4k and cap-rerun RoadmapBench units end, the freed slots go to small RoadmapBench as 4 one-agent units with fixed arm pairs (gstack-haiku+plain-sonnet, gstack-sonnet+plain-haiku, pstack-haiku+tstack-sonnet, pstack-sonnet+tstack-haiku), so no unit with runs in progress is restarted. Same prompts, homes, caps and graders; rewards not affected. If IO stalls return, back to 5.

Addendum Dec 26 00:58Z (owner OK, infra only): small SWE goes from 2 to 4 runs at once. The scheduler now reads its
limit from a cap file before each start, so it can be lowered or raised without stopping runs. A guard checks
every minute and sets it back to 2 when memory available stays under 3 GB or the disk's full-stall share (avg300)
stays over 25% for 3 minutes (at once under 1.5 GB). The 2 small SWE runs in progress at the restart
(vuls-5af1a227 gstack-haiku, ansible-e9e60012 gstack-sonnet; vuls plain-haiku had just finished) were discarded unfinished and are rerun. No result is affected.

Addendum Dec 26 02:35Z (owner OK, infra only): how the runtime and stack bundles get into a run's container changed.
Before: docker cp of the tar into /tmp, then the container's tar extracts it. Now: the container's own tar reads the
same tar file straight from the host (nsenter into the container's mount namespace), so the files are the same and
are written once; if that fails, the old way runs. Tested on a scratch container: tar --compare found no difference.
Setup is not counted in a run's time cap, so no result can change; runs already in setup keep the old way.

Addendum Dec 26 ~04:50Z (owner decisions, before any run below; no result of the arms below has been seen):
1. pstack was loaded from its Cursor source tree. pstack is published in cursor/plugins; for Claude Code that repo's
   marketplace installs a generated copy from harness/pstack/claude-code (README: "claude code installs a generated copy
   of pstack"), in which 23 skills point to the Claude Code adapter (docs/harness/claude-code.md). The benchmark's
   bundle (homes/pstack.tar, 0.15.51) is the Cursor source folder pstack/: the adapter file is there but only 1 skill
   line points to it. So pstack was not run as its author ships it for Claude Code. Owner's choice (option C):
   - new arm pstack-cc (Opus 5.6, both benchmarks, all tasks) and small arms pstack-cc-haiku / pstack-cc-sonnet
     (both benchmarks), home pstack-cc = the same 0.15.51 at cursor/plugins 37a77f7 but the harness/pstack/claude-code
     tree; same prompt (/pstack:poteto-mode), model rule, pins, caps, graders as the pstack arms.
   - The existing pstack, pstack-haiku, pstack-sonnet results stay on file and are reported, labelled "Cursor source
     tree". The old small pstack arms are not run further (replaced by the -cc arms); their finished runs are kept.
   - Harness: run.mjs loads the pstack plugin for any home named pstack or pstack-* (was: exactly pstack). Unchanged
     for every existing arm.
2. A second machine: a cloud VM (Google Compute Engine e2-standard-16, 16 vCPU, 62 GB, SSD, Ubuntu 24.04, Docker 29.1.3,
   the same harness code, Node, Claude Code bundle and stack bundles, each checked by sha256 against the PC copy,
   and the same images, checked by image id). Work is split by task, never by arm: for every task, all small-model
   arms run on one machine. VM: all small-model RoadmapBench runs, small-model SWE tasks 40-47 of the run order
   (navidrome-874b17b8, vuls-ca3f6b1d, vuls-e1fab805, teleport-f432a71a, navidrome-bf2bcb12, vuls-ef2be3d6,
   qutebrowser-deeb15d6, openlibrary-a48fd6ba), and the pstack-cc (Opus) arm on all tasks. PC: everything else.
   Rewards do not depend on the machine; time per run can (the cap is wall clock), so every run records its machine
   and times are reported per machine. The VM runs several at once under a guard that keeps memory and load below
   overload (the cap-rerun rule for sustained overload applies there too).

## Addendum (Dec 26 2026, ~08:10Z): 13 more small-model SWE tasks move to the cloud VM
The PC had finished 51 of its 312 small-model SWE runs, and the VM is projected to finish its share about a day earlier.
Rule: whole tasks only, chosen before any of their runs started: the last 13 not-yet-started tasks in the PC's fixed run
order (seeded shuffle 20261217). All 8 small arms of each moved task run on the VM (same images by id, same bundles by
sha256, same harness code). Each run records its machine through its results file. No result was looked at to choose them.
Moved: webclients-c5a2089c,qutebrowser-c09e1439,webclients-e65cc5f3,openlibrary-6e889f4a,ansible-d33bedc4,teleport-eda668c3,flipt-c188284f,flipt-2ca5dfb3,element-web-5dfde12c,flipt-cd18e54a,openlibrary-53d376b1,webclients-715dbd4e,ansible-b748edea

## Addendum (Dec 26 2026, ~14:40Z): 4 more small-model SWE tasks move to the cloud VM
The PC had finished 68 of its 208 small-model SWE runs at about 12 an hour; the VM was projected to finish about 4 hours
earlier. Same rule as the 08:10Z move: whole tasks only, chosen before any of their runs started: the last 4 not-yet-started
tasks in the PC's fixed run order (seeded shuffle 20261217), after the 13 already moved. All 8 small arms of each moved task
run on the VM (same images by id, same bundles by sha256, same harness code). No result was looked at to choose them.
Moved: ansible-c1f2df47,teleport-1316e672,flipt-3d5a345f,teleport-7744f72c

## Addendum (Dec 26 2026, ~17:45Z): 6 more small-model SWE tasks move to the cloud VM
At 17:40Z the PC had about 95 small-model SWE runs left at about 5 an hour (about 19 hours); the VM had about 118 runs left
at about 16 an hour (about 7 hours). Same rule as the earlier moves: whole tasks only, chosen before any of their runs
started: the last 6 not-yet-started tasks in the PC's fixed run order (seeded shuffle 20261217). All 8 small arms of each
moved task run on the VM (same images by id, same bundles by sha256, same harness code). No result was looked at to choose
them. To avoid killing runs that were hours in, the PC's scheduler was drained (agent cap 1) and restarted without the moved
tasks once no agent run on it was older than 5 minutes.
Moved: teleport-2b15263e,openlibrary-322d7a46,webclients-08bb0991,qutebrowser-3e21c821,tutanota-f373ac38,ansible-de5858f4

## Addendum (Dec 26 2026, ~21:05Z): 2 more small-model SWE tasks move to the cloud VM
After the third move the PC's disk saturated (full io stall about 94%) with only 2 runs going, so its guard held it at 2 runs
(about 2-3 an hour, about 29 runs left), while the VM had headroom again. Same rule as the earlier moves: whole tasks only,
chosen before any of their runs started: the last 2 not-yet-started tasks in the PC's fixed run order (seeded shuffle
20261217). All 8 small arms of each moved task run on the VM (same images by id, same bundles by sha256, same harness code).
No result was looked at to choose them. The PC's scheduler restarts without them once no agent run on it is older than 20
minutes, or as soon as it nears them.
Moved: qutebrowser-e70f5b03,NodeBB-8168c6c4

## Addendum (Dec 26 2026, ~22:00Z, before any counted run of these arms): native ("as designed") configurations

Owner's decision (Dec 26, 15:33-15:47 CST): run gstack, pstack and HippoStack as their authors designed them, plus a plain
baseline on the same settings, and report them separately. The original benchmark results are unchanged and remain the
primary, preregistered comparison ("same model, same effort, Claude-only, unattended").

Arms (arms.json on the VM, SWE and RoadmapBench harness alike):
- `gstack-full`: gstack 1.113.1.0 (same bundle, sha256 unchanged), prompts `/office-hours {TASK}`, `/autoplan`,
  `Build it.`, `/review`, `/qa`, `/gstack-ship` as six turns of one session. Codex CLI 0.174.0 (static binary, bundle
  `codex56.tar`, with its bwrap and rg) on PATH with the owner's ChatGPT-plan login, so gstack's Codex "outside voice" runs
  where gstack calls it; `GSTACK_CODEX_NO_SANDBOX=1` (gstack's own switch) because Codex's sandbox cannot start in Docker.
- `pstack-cc-full`: pstack 0.15.51 Claude Code build with no `pstack-models` rule, so its own defaults apply (bundle
  `pstack-cc-default` = `pstack-cc` minus `root/.claude/rules/pstack-models.md`). pstack's Claude Code adapter maps its
  Gemini panel seat to the session model; no Gemini is used, by pstack's own design.
- `tstack-full`: tstack v4g (f053635) plus one router fix (tstack 86c2b43: step 1 honors "use the full team"; without it
  the request was unreachable), prompt `/tstack Use the full team. {TASK}`, on an Opus 5.6 session, because chain.md's full
  lane names the manager as the Opus main session (on the Haiku session its launcher starts, the validation run skipped most
  of the chain).
- `plain-full`: plain Claude Code on the same settings as the three above.

Settings shared by all four native arms: Opus 5.6 session; Claude
Code's default effort (no effort flag; observed: medium); every model name means its own model (no pinning); 240-minute cap;
same scripted reply, at most 3 replies per prompt; same task text, images, hidden tests and grader; all on the cloud VM.

Harness change (VM bin/run.mjs, SWE and RoadmapBench): a per-arm `capMin` (falls back to the old default), the Codex bundle,
PATH entry and login copied into a container only for arms with `codex: true`, and Codex transcripts copied out to
`<run>/codex-sessions`. For every existing arm the behaviour is unchanged; the file differs from the copy recorded earlier.

Known differences from the main runs, disclosed: effort (default/medium vs high), cap (240 vs 90 SWE / 120 RB), real models
(vs Opus pin), gstack's two extra steps and Codex, machine (VM only). Codex tokens are on the owner's ChatGPT plan and are
counted separately from Claude tokens.

Validation runs (one SWE task, ansible-b748edea, in /root/swebp/smoke-asd, not counted) were read before the counted runs;
what each showed is recorded in research/derived/native_validation.md (gstack's Codex sandbox, tstack's unreachable
full-team trigger and its Haiku manager were found and handled there). Harness effort check: every native run is flagged
because the check expects effort high; expected.

## Addendum (Dec 27 2026, ~01:15Z): corrected grades (owner decision), before any result is rebuilt with them

Finding: grades of the same patch depend on machine load. Diagnostic regrade A on the idle PC: 5 of 6 official
flipt-524f2773 failures pass at idle (official grades 14.9-21.8 min vs 2-3 min at idle), and element-web-772df302
tstack-haiku passes at idle (82/82 required tests). The cause is test-suite timeouts under load.
Owner's decision (Dec 26, 19:11 CST): "if there were mistakes before, use the corrected grades".
Rule, fixed now:
- Every failed or partial official grade (197 in the original, small-model and pstack-cc arms; plus every failed or
  partial native-arm grade) is regraded on an idle machine with the unchanged grader (diag-regrade F; log
  /root/swebp/diag-regrade/F/log.tsv on the PC).
- Where the idle regrade differs from the official grade, the run is regraded once more at idle. The corrected grade is
  the idle result when both idle regrades agree; otherwise the official grade stands.
- Passing grades are not regraded (load causes timeouts, which turn passes into failures, not the reverse). Disclosed.
- The corrected grade is the primary result; the official grade is kept beside it, and every changed grade is listed
  with its official and idle grade times.

## Dec 27 16:20Z: gstack-full runs that hit the plan's Codex usage limit are rerun in a Codex lane

What happened. gstack-full uses Codex (the owner's ChatGPT plan, signed in on the VM) as its outside reviewer. The plan's Codex quota ran out twice: at 02:41Z (reset 06:21Z) and at about 15:26Z (reset 19:07Z, from Codex's own message "try again at 7:07 PM"). When the quota is out, gstack follows its own documented fallback (CODEX_MODE: quota_exhausted, no more Codex calls, Claude-only adversarial pass), so those runs did not run gstack as designed.

What was found. A scan of every graded gstack-full run for Codex's limit message (in the run's Codex sessions) or for "CODEX_MODE: quota_exhausted" (in its transcripts) found 5: SWE ansible-e9e60012 (02:41Z), element-web-66d0b318, openlibrary-0dc5b20f, openlibrary-b67138b3, qutebrowser-e70f5b03 (15:26Z to 15:50Z). They were moved, grades and all, to /root/swebp/invalid-codex/ and are not used. No other arm uses Codex.

What was changed.
1. bin/run.mjs (both harnesses): a codex arm whose Codex session or transcript shows the limit is marked endedBy 'infra' with lastResult "Codex usage limit: ..." and resetAt from Codex's message, so it is never graded. While /root/swebp/caps/codex-hold exists, a codex arm started outside the Codex lane (CODEX_LANE unset) exits at once without touching its run folder.
2. 12 gstack-full runs in flight at 16:17Z were stopped (10 RB, 2 SWE) because the quota was already out and each would reach a Codex step before the reset: SWE NodeBB-8168c6c4, teleport-2b15263e; RB dsl-2.1.0, dsl-2.2.0, fal-2.0.0, fbr-2.37.0, glz-3.0.0, mko-3.0.0, opt-2.0.0, plr-1.0.0, slt-1.0.0, spc-3.1.0. Three of them had already hit the limit. RB prm-5.0.0 had a working Codex probe and was left running; it is scanned when it ends. The main schedulers drop gstack-full after 3 held tries; no other arm is affected.
3. Codex lane: at 19:10Z a one-time timer (cx-lane.sh) lists every task with no valid gstack-full grade, moves any newly found limit-hit runs to invalid-codex, and starts two gstack-only schedulers (CODEX_LANE=1) with their own run folders (runs56-cx, rb-runs56-cx; 6 SWE and 3 RB at once). Their run-all.mjs waits until Codex's stated reset when a run hits the limit, instead of retrying every 30 minutes. Lane results are moved into the main run folders when both are done.

Same arm, prompts, home, model, effort and 240-minute cap as before; only the time the runs happen changes. The report lists the rerun runs and the reason.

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
