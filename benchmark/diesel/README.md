# Diesel (dsl-2.1.0) counterfactual experiment

Diagnostic only. None of this changes a benchmark score. The official dsl-2.1.0 result stays v4g 1, v4j 1, every Opus-coded setup 0. Report Chapter 6 tells the story.

## Results

| File | What it holds |
|---|---|
| [`../data/dsl_counterfactuals.csv`](../data/dsl_counterfactuals.csv) | Per main-round patch: official score, check A (gate line undone), check B (explicit test), with controls |
| [`../data/dsl_repeats.csv`](../data/dsl_repeats.csv) | The 15 exploratory repeats (plain, v4g, v4g-opus, 5 each): official score, whether the gate line changed, checks A and B |
| [`../derived/dsl_regrade_b_effect.md`](../derived/dsl_regrade_b_effect.md) | RoadmapBench means against plain if dsl-2.1.0 were scored by check B |
| [`../charts/c6_dsl_counterfactuals.png`](../charts/c6_dsl_counterfactuals.png) | Figure 12 |
| [`regrade-log-checks-A-B.txt`](regrade-log-checks-A-B.txt) | The raw regrade log for checks A and B (26 Dec 2026), including the failed v1 attempts and a harness error on the first v2 retry, both disclosed in the report |
| [`regrade-log-repeats.txt`](regrade-log-repeats.txt) | The raw regrade log for the repeats (27 Dec 2026), including the two plain repeats that needed the v3 revert |

## Method

- **Check A, gate line undone.** [`revert-gate-v2.mjs`](revert-gate-v2.mjs) copies a patch and reverts only its change to the feature gate above `QueryDsl::distinct_on` in `diesel/src/query_dsl/mod.rs` (`postgres_backend` back to `postgres`). It drops hunks left with context lines only. [`revert-gate-v1.mjs`](revert-gate-v1.mjs) is the first version. It left such a hunk in two patches, `git apply` rejected them and the fallback applied them in part, so both scored 0 for a harness reason. Only v2 results are reported. For two plain repeats, where doc comments separated the gate from the method, a v3 variant changed only the one added `postgres_backend` line directly above `fn distinct_on`. That variant was a one-off command and isn't saved as a file. Its two results are in the repeats log.
- **Check B, explicit test.** Each original patch is graded against a diagnostic copy of the hidden test in which the four `distinct_on` calls are written in fully qualified form, so the two imported traits can't collide. Assertions are unchanged (8 lines out, 6 in, counting a 2-line comment). The reference solution still passes and an empty patch still fails. The edited test is not published: RoadmapBench test files carry a canary asking that they not be published or trained on.
- **Controls.** Plain's patch, unchanged, sent through the check A pipeline (still 0). Gold and empty patches under check B (1 and 0).
- **Repeats.** [`make-repeats.mjs`](make-repeats.mjs) set up the five repeats per setup with the same image, harness, homes, models, effort and 120-minute cap as the benchmark, as a separate experiment folder on the PC. Grading used the benchmark's own grader.

## Upstream

Diesel commit [`721ec81e1`](https://github.com/diesel-rs/diesel/commit/721ec81e10981b3cc7076e2d73812b5c54bf4fa3) (aumetra, 9 June 2023, "Enable `distinct_on` with `postgres_backend`") makes the same one-line change. Diesel 2.1.0 has the `postgres` gate. 2.1.1 (25 August 2023) has `postgres_backend`, and 2.2.0 contains the commit. Checked against the GitHub API on 28 December 2026.
