# SWE-Bench Pro V2 HARD: plain vs pstack vs gstack vs tstack (pre-registration)

Written 2026-12-17, before any arm's result on these tasks was seen.

## Question
On SWE-Bench Pro V2's HARD-51 subset, how do four Claude Code setups compare on resolve rate, tokens and time?
- plain: Claude Code, no skill pack
- pstack 0.15.50
- gstack 1.109.1.0 (c20f4934)
- tstack v4f (tag `v4f-frozen`, 48cfd8e), frozen before this test

All arms: Claude Code 2.1.346, model claude-opus-5-5, effort high, every model alias and subagent pinned to it.

## Tasks
- HARD-51 from `scaleapi/SWE-bench_Pro-os` `v2/hard51_ids.txt`, minus 4 tasks with open upstream defect issues:
  - ansible 40ade1f8 and ansible d72025be: #139, underspecified (tests call names the task text never gives)
  - flipt c1728053: #140, lenient verifier
  - openlibrary 630221ab: #120, test contradicts the instruction
- 47 tasks remain. Each arm runs each task once: 188 runs.
- Prompt = the task's `instruction.md`. Each arm uses its usual entry point:
  - plain: the instruction as given
  - tstack: `/tstack <instruction>`
  - pstack: `/pstack:poteto-mode <instruction>`
  - gstack: `/autoplan <instruction>`, then "Build it.", `/review`, `/qa`
- If a session stops to ask, the same scripted reply is used for every arm, up to 3 times per prompt: "Go with your recommendation. Don't push, deploy or open PRs."

## Environment
- Claude Code runs inside the task's own V2 image, `ghcr.io/scaleapi/swe-bench_pro-v2:<id>`, as Scale's V2 protocol does.
- linux/amd64, emulated with Rosetta on an Apple M5.
- Each container gets 2 CPUs and 6 GB (10 GB for NodeBB, webclients, element-web). The same limits apply to every arm.
- Every arm gets the same runtime on PATH: node 22.23.3, bun 1.4.5 and the claude binary. The arm's own home is installed at /root.
- WebFetch and WebSearch are disabled for every arm.
- Network is open; Docker Desktop can't restrict it to the model endpoint.
  - The logs are scanned for any fetch of the upstream repo's PRs or commits. Any hit is reported, and that run counts as a failure.
- Wall-clock cap: 90 minutes per run (Scale uses 50). This is the same cap as our earlier rounds, chosen because emulation slows every arm.

## Grading
- The agent's change is captured with `git add -A; git diff --cached <base>`, commits included. It is applied to a fresh container of the same image.
- Grading uses the task's own `tests/test.sh`, as Scale's `patch_replay` does.
- reward = 1 only if every fail-to-pass and pass-to-pass test passes.
- Grader check before the runs: on one image the gold patch scored 1 and the empty patch scored 0.

## Analysis (fixed now)
- **Primary:** resolve rate per arm. Paired differences tstack−plain, tstack−pstack and tstack−gstack over the 47 tasks, with a 95% bootstrap interval over tasks (10,000 resamples). A difference is claimed only if its interval excludes 0.
- **Secondary:**
  - mean tokens per run, counted from all transcripts including subagents;
  - mean wall-clock minutes;
  - ratios against tstack, with bootstrap intervals.
- **Power:** 47 tasks can only show large differences (roughly 15+ points). Smaller gaps will be reported as "no clear difference".
- Runs lost to infrastructure (API errors, container failures) are rerun, up to 2 retries, and every retry is logged. Runs that hit the cap, crash or stall count as they are.

## Known limits, stated up front
- gstack's headless browser couldn't start in these containers, so its `/qa` and browse steps can't drive a browser. tstack's real-app journeys need a browser too. Neither matters much for these backend-heavy tasks, but it is a deviation from how the packs run on a Mac.
- Emulation slows test runs. Every arm pays this cost equally, but packs that run tests more often pay more of it.
