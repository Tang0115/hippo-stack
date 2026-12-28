# RoadmapBench run: preregistration (written Dec 20, 2026, 20:10 CST, before any RoadmapBench agent run)

## Why
SWE-Bench Pro HARD-51 is mostly bug fixes and was used to diagnose tstack's misses, so tstack v4g was tuned partly on it.
RoadmapBench (UniPat-AI, Harbor format) is a fresh, harder test: multi-phase feature work from real release roadmaps
(best published score 39%). No tstack version was looked at or tuned against these tasks.

## Tasks
20 tasks, one per project, fixed in /root/swebp/rb-pick.txt before any run (dsl-2.1.0, fal-1.3.0, fbr-2.27.0, fyn-2.1.0,
glz-3.0.0, ktx-0.10.0, mko-3.0.0, opt-2.0.0, plr-1.0.0, prm-5.0.0, pyg-1.6.3, rat-0.21.0, ruf-0.12.0, slt-1.0.0, spc-3.1.0,
tpl-3.0.0, vbt-1.1.0, dsl-2.2.0, fal-2.0.0, fbr-2.37.0). A task is dropped only if its grader check fails
(gold solution via solution/solve.sh must score 1, an empty patch must score below 1); drops are listed in DEVIATIONS.

## Arms (owner's choice, Dec 20 20:03)
- plain: Claude Code with no kit, every model name pinned to Opus 5.5 (same as round 2).
- pstack: /pstack:poteto-mode, pinned to Opus 5.5 (same as round 2).
- gstack: /autoplan, Build it, /review, /qa, pinned to Opus 5.5 (same as round 2).
- tstack-v4g: tstack v4g (commit f053635) as its launcher starts it: Haiku 5.5 session at default effort, each role on its
  real model (Sonnet 5.5, Opus 5.5, Fable 5.2).
One run per task per arm (80 runs). Same container limits for every arm (2 CPUs, 6 GB), same runtime (Claude Code 2.1.353).

## Limits
- Agent time cap: 120 min per run (RoadmapBench's own agent timeout, 7200 s).
- Grading: the task's own tests/test.sh in a fresh container after replaying the captured patch (same as round 2).
- Spend: credits account first, then the owner's plan (same as round 2). Stop and ask the owner if the API-price estimate
  of all runs passes $450.

## Metrics
- Primary: mean reward per arm (test.sh's weighted pass rate across phases, 0 to 1).
- Secondary: tasks fully solved (reward = 1), cost at API prices from token counts, wall time.
- Paired comparison per task; with 20 tasks, differences under ~0.1 mean reward are reported as no clear difference.

## Known properties (same for every arm)
- Some images were built by compiling the reference version then resetting the source; compiled artifacts stay in target/.
- Some tasks need build-file edits beyond source code (dsl: workspace members, versions); agents must find these themselves.

## No tuning
No tstack, prompt or harness change after the first RoadmapBench agent run, except fixes to harness bugs that affect every
arm alike; each goes in DEVIATIONS with its time.
