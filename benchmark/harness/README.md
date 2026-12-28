# Harness: benchmark runner, graders and build scripts

The code that ran every agent and grade in the Opus 5.6 rounds, copied from the benchmark machines. How to use it: [`../REPRODUCE.md`](../REPRODUCE.md). What each setup was given: [`../stacks/README.md`](../stacks/README.md).

| Path | What it does |
|---|---|
| `swe-bench-pro/arms.json` | Every setup for SWE-Bench Pro: home, prompts (the scripted turns), session model, pins, effort, cap, notes |
| `swe-bench-pro/bin/run.mjs` | Runs one task with one setup in a fresh container: copies the setup's home, starts Claude Code headless, sends the prompts, answers questions with the fixed reply, collects the patch and logs, marks usage-limit replies as outages |
| `swe-bench-pro/bin/run-all.mjs` | The scheduler: seeded task order, parallel slots, retries for infrastructure failures and usage limits |
| `swe-bench-pro/bin/grade.mjs` | Applies the patch in a new container, copies in the hidden tests and grades with the benchmark's own scripts. `--check <task> gold|empty` is the grader sanity check |
| `swe-bench-pro/lib/` | `session.mjs` (turns, the reply rule, caps), `logs.mjs` (tokens per model, pin and effort checks, active time), `task.mjs` (tasks, containers, paths, the 4 excluded tasks), `sandbox.mjs` (model and effort pins) |
| `roadmapbench/` | The same files for RoadmapBench, with its task loader and a weighted-reward grader |
| `homes/build-homes-pc.sh` | Builds the runtime and the plain, pstack, gstack and v4f homes (glibc and Alpine) |
| `homes/build-v4g.sh`, `build-v4j.sh`, `build-v4k.sh` | Build the HippoStack version homes, same recipe |
| `homes/build-gstack-musl.sh` | The one-off rebuild of gstack's Alpine home (deviation log, 21 Dec) |
| `homes/pstack-models.md` | The pstack model rule that pins every pstack role to the run's model at high effort |
| `grading/rb-prep.sh` | Downloads RoadmapBench, applies the selection rule, pulls images |
| `grading/rb-check.sh` | Gold and empty patch check for every picked RoadmapBench task |
| `grading/diag-regrade-A.sh` | The Dec 26 load check (12 passes and 10 failures regraded on an idle PC) |
| `grading/diag-regrade-F.sh`, `diag-regrade-F2.sh` | The corrected-grade rule: regrade every failed or partial grade, then regrade again where the first differed |
| `grading/regradeN.sh` | The same rule for the four-hour round |

Changes from the machine copies:

- In both `lib/task.mjs` files, the comment on line 1 no longer names the author's drive, and the default `SWEBP_ROOT` on line 6 is `/data/swebp` instead of the author's volume path. Nothing else is changed, so the preregistration's file hashes don't match these two files.
- Backups (`*.bak*`), the stale round-1 home builder (it hard-codes personal paths) and the scheduler chain scripts are left out. Shell scripts keep their original `/root/swebp` paths.

Reading notes:

- Credentials are read at run time from `~/.config/stack-bench/` and passed to Claude Code through the environment. They're never written to the run folder.
- For the as-designed gstack setup, `run.mjs` copies the machine's Codex login into the run container. Archived run folders from that setup contain a credential and must never be published.
- `WebFetch` and `WebSearch` are passed to `--disallowedTools` for every setup.
- The fixed reply is in `lib/session.mjs`: "Go with your recommendation. Don't push, deploy or open PRs.", at most three times per prompt.
- The four-hour-round change that grades HippoStack's job branch (what "save" would land) is in `run.mjs`, under `capturedFrom`.

Every run spends real money or subscription allowance.
