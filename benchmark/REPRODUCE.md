# Reproducing the experiments

There are two levels. The first is free and checks every number in the report from the published data. The second runs agents again. It costs real money or subscription allowance, takes days of machine time, and won't give identical results, because every result in the report is one run per task.

## Level 1: rebuild the analysis (free, offline, about a minute)

Needs Python 3 with the packages in [`requirements.txt`](requirements.txt). Tested with Python 3.14.6.

```
pip install -r benchmark/requirements.txt
bash benchmark/rebuild.sh                          # charts, chart data, tables, NUMBERS.md
python3 -I benchmark/analysis/audit_stats.py benchmark
python3 -I benchmark/checks/check_all.py           # exits 1 on any failure
git diff --stat                                    # nothing in benchmark/ should change
```

What each step checks is in [`README.md`](README.md). With the same library versions and the Helvetica Neue font, chart PNG and SVG files come out byte-identical. Elsewhere the chart data CSVs still match.

## Level 2: run agents again (paid)

### What you need

- A Linux machine with Docker and plenty of disk (the task images run to hundreds of GB). The main round used a 16-core PC running 3 to 6 tasks at once. The later rounds used a 32-core cloud VM.
- Node 22 or later.
- Claude Code 2.1.354 binaries for Linux (glibc and musl), node and bun tarballs, under `$SWEBP_ROOT/src/` as [`harness/homes/build-homes-pc.sh`](harness/homes/build-homes-pc.sh) expects.
- A Claude subscription token or API key, saved to `~/.config/stack-bench/token` (chmod 600). For the as-designed gstack setup, a Codex login at `~/.config/stack-bench/codex/auth.json`. The harness copies that login into each gstack container, so never publish those run folders.

### 1. Tasks

- **SWE-Bench Pro:** clone `scaleapi/SWE-bench_Pro-os` into `$SWEBP_ROOT/SWE-bench_Pro-os`. The harness reads `v2/hard51_ids.txt` and leaves out the 4 tasks in `harness/swe-bench-pro/lib/task.mjs` (`EXCLUDED`). Pull each task's image (named in its `task.toml`).
- **RoadmapBench:** [`harness/grading/rb-prep.sh`](harness/grading/rb-prep.sh) downloads `UnipatAI/RoadmapBench` from Hugging Face into `$SWEBP_ROOT/rb-data`, picks 20 tasks and pulls their images. The 19 tasks actually used are the ones in [`data/runs_main.csv`](data/runs_main.csv). ruf-0.12.0 is dropped because its reference solution fails the grader.
- **Check the graders first.** `node bin/grade.mjs --check <task> gold` should score about 1 and `... empty` about 0 ([`harness/grading/rb-check.sh`](harness/grading/rb-check.sh)). This check didn't catch the Polars problem (report Chapter 7), so also confirm that the tests import the patched source.

### 2. Setup homes

Each setup runs with a home folder holding only its own pack.

- Put the pack sources under `$SWEBP_ROOT/src/` at the versions in [`stacks/README.md`](stacks/README.md): gstack at commit ec10f546, cursor/plugins at 37a77f76, and HippoStack from [`stacks/hippostack/`](stacks/hippostack/) (copy `v4f/` and apply the version's patch).
- Run [`harness/homes/build-homes-pc.sh`](harness/homes/build-homes-pc.sh) (runtime, plain, pstack, gstack), then `build-v4g.sh`, `build-v4j.sh` and `build-v4k.sh`. Compare the sha256 of each bundle with the preregistration ([`docs/preregistration/PREREG-56.md`](docs/preregistration/PREREG-56.md)).
- For the four-hour round: `pstack-cc-default.tar` is `pstack-cc.tar` with `root/.claude/rules/pstack-models.md` deleted. `codex56.tar` holds the Codex 0.174.0 static binary at `opt/codex/bin/codex`. `tstack-v4g-fix` is the v4g home with [`stacks/hippostack/router-fix-86c2b43.patch`](stacks/hippostack/router-fix-86c2b43.patch) applied.

### 3. Run and grade

The SWE-Bench Pro harness is in [`harness/swe-bench-pro/`](harness/swe-bench-pro/) and the RoadmapBench one in [`harness/roadmapbench/`](harness/roadmapbench/). Both use the same commands:

```
export SWEBP_ROOT=/data/swebp                       # tasks, homes, runs live here
# RoadmapBench only: export SWEBP_TASKS=$SWEBP_ROOT/rb-data
node bin/run-all.mjs --arms plain,pstack,gstack,tstack-v4g --agents 3 --graders 1
```

- `run-all.mjs` runs every (task, setup) once in the seeded order, grades each run in a fresh container, and is resumable. Results go to `results/runs.jsonl` and `results/grades.jsonl`. Infrastructure failures and usage limits are retried. Anything else counts.
- Setup names are the keys of `arms.json` (see [`stacks/README.md`](stacks/README.md)). The cap comes from the setup's `capMin` in `arms.json`, else `BENCH_CAP_MIN` (RoadmapBench, set it to 120 as the main round did), else 90 minutes.
- One main round is 8 setups × 66 tasks = 528 runs. At list prices the recorded runs came to about $2,336 for that round alone.

### 4. Regrade failures the same way

[`harness/grading/diag-regrade-F.sh`](harness/grading/diag-regrade-F.sh) and [`diag-regrade-F2.sh`](harness/grading/diag-regrade-F2.sh) regrade every failed or partial grade on an idle machine, then regrade again wherever the first regrade differed. A grade changes only if both agree. [`regradeN.sh`](harness/grading/regradeN.sh) does the same for the four-hour round. [`diag-regrade-A.sh`](harness/grading/diag-regrade-A.sh) is the Dec 26 load check that started it.

### 5. Analysis on new runs

[`analysis/build_data.py`](analysis/build_data.py), [`build_small.py`](analysis/build_small.py) and [`native.py`](analysis/native.py) turn `runs.jsonl` and `grades.jsonl` into the CSVs in `data/`. Then run Level 1. [`analysis/haiku_requests.py`](analysis/haiku_requests.py) needs the run transcripts, to price Haiku per request.

### What won't reproduce

- Model behaviour changes with time and load. The Diesel repeats show the same setup landing 0 of 5 and 4 of 5.
- The main round ran on an overloaded PC. Wall times depend on it, and so may some caps and grades.
- The four-hour round's gstack coverage depended on a $20 Codex plan running out three times.
