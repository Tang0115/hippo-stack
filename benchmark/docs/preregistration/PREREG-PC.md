# Round 2 on the home PC: every arm, latest versions (pre-registration, Dec 19, 2026, before any PC run)

**Why rerun.** Round 1 (Mac) emulated amd64 and pinned every role to Opus 5.5. The owner asked for one full benchmark of everything, on one machine, with the latest versions, including tstack as it is actually used.

**Machine.** Home PC: i7-12700 and 32 GB, running WSL2 Ubuntu 24.04 (28 GB and 16 CPUs given to WSL). Docker 29.1 runs the images natively (amd64), with no emulation. Everything lives on D:.

**Versions.**
- Claude Code 2.1.353
- gstack 1.113.1.0 (ec10f546)
- pstack 0.15.51 (cursor/plugins 37a77f76)
- tstack v4f-frozen (48cfd8e)

**Arms.** All arms run the same 47 tasks as round 1, and each task runs once. Prompts, scripted reply, caps, grading and analysis are the same as in PREREG.md.
1. plain: every role Opus 5.5, high effort.
2. pstack: every role Opus 5.5, high effort.
3. gstack: every role Opus 5.5, high effort.
4. tstack: every role Opus 5.5, high effort.
5. tstack-design: tstack as its launcher starts it. A Haiku 5.5 session at default effort, the router picks the lane, and every role uses its real model (Opus 5.5, Sonnet 5.5, Fable 5.2, Haiku 5.5). The full lane runs only for big or risky jobs.
6. tstack-full: the full lane forced ("Use the full team"), with real models. Runs last, as budget allows.

**Order.** Tasks are shuffled with a fixed seed. Each task's arms run back to back. tstack-full runs after all the others.

**Billing.** The owner's subscription. It starts automatically at 03:00 CST on Dec 20, when the weekly usage resets.

**Primary comparisons.**
- tstack-design vs plain, pstack and gstack: solved and cost, with paired bootstrap 95% intervals.
- The same comparisons for tstack (Opus) vs each of the others.

**Secondary.**
- tstack-full vs everything.
- Round 1 vs round 2 for each arm (version and machine changed).

**Times.** Comparable within this round only, not with round 1 (native vs emulated).

**Prediction.** For tstack-design, see PREDICTION-tstack-design.md (written before any run).
