# Harness

The code that ran every agent and grade in the Opus 5.6 rounds, copied from the cloud VM's SWE-Bench Pro bench (`bench56/`). The RoadmapBench bench (`rb-bench56/`) is a sibling copy with the same structure and its own task loader. It isn't included.

| File | What it does |
|---|---|
| `arms.json` | Every setup: its config home, prompts (the scripted turns), session model, model pins and effort, cap, and notes |
| `bin/run.mjs` | Runs one task with one setup in a fresh container: copies the setup's home, starts Claude Code headless, sends the prompts, answers questions with the fixed reply, collects the patch and the logs |
| `bin/run-all.mjs` | The scheduler: seeded task order, parallel slots, rerun rules for infrastructure failures and usage limits |
| `bin/grade.mjs` | Applies the patch in a new container, copies in the hidden tests and grades with the benchmark's own scripts |
| `lib/session.mjs` | Drives a Claude Code session: turns, the reply rule, caps |
| `lib/logs.mjs` | Reads a finished run: token totals per model, pin and effort checks, active time |
| `lib/task.mjs` | Task metadata, containers and paths |
| `lib/sandbox.mjs` | The model and effort pins shared by every pinned arm |

Changes from the machine copies, both in `lib/task.mjs`: the comment on line 1 no longer names the author's drive, and the default `SWEBP_ROOT` on line 6 is `/data/swebp` instead of the author's volume path. Nothing else is changed. The preregistration's file hashes refer to the original files. Backup copies (`*.bak*`) and a home-building script with personal paths are left out.

Reading notes:

- Credentials are read at run time from files under `~/.config/stack-bench/` and passed to Claude Code through the environment. They're never written to the run folder. For the as-designed gstack setup, `bin/run.mjs` also copies the machine's Codex login into the run container, so archived run folders from that setup contain a credential and must never be published.
- `WebFetch` and `WebSearch` are passed to `--disallowedTools` for every setup.
- The fixed reply to any question is in `lib/session.mjs`: "Go with your recommendation. Don't push, deploy or open PRs.", at most three times per prompt.
- The four-hour-round change that grades HippoStack's job branch (what "save" would land) and the usage-limit detection are in `bin/run.mjs`.

To run it you need the task images and data under `SWEBP_ROOT`, Docker, Claude Code 2.1.354, the setup homes (built from the pack versions in the report), and a Claude token. Every run spends real money or subscription allowance.
