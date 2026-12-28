# Claim ledger

Every headline number in [`../TECHNICAL_REPORT.md`](../TECHNICAL_REPORT.md), audited on 28 December 2026 against the run-level data and, where needed, the unpublished raw rows and transcripts.

Status:
- **verified**: recomputed from the source named and matches.
- **corrected**: an earlier draft or the X article had a different value. The value here is the verified one.
- **trace**: read from transcripts or run folders that aren't published. The coverage is stated.
- **unverifiable**: can't be checked from what survives. Kept only with that label.

"Paths" are relative to `benchmark/`. "raw" means the unpublished result rows. "transcripts" means the unpublished Claude Code session logs.

## Counts and inclusion

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 1 | 47 SWE-Bench Pro tasks | all rounds | 47 | 51 | `docs/preregistration/PREREG-swe-bench-pro.md` exclusions. raw rows | 51 HARD tasks minus 4 with upstream defect issues, fixed before any run. No excluded id appears in any row | verified | – |
| 2 | 19 RoadmapBench tasks | all rounds | 19 | 20 | `PREREG-roadmapbench.md`, `DEVIATIONS-roadmapbench.md` #1 | First task of each of 17 projects, then the second of dsl, fal, fbr. ruf-0.12.0 dropped (gold failed) | corrected (selection wording) | The code that produced the corrected list wasn't kept |
| 3 | 528 counted main-round results | main | 528 | – | `data/runs_main.csv` | 8 setups × 66 tasks, one row each | verified | Outside: 17 capped first tries, 3 infra rows, about 30 restart-killed starts with no row |
| 4 | 17 capped first tries set aside | main | 17 | – | `runs_main.csv` `was_cap_rerun` | 3 SWE + 14 RB | verified | – |
| 5 | 612 follow-up rows, 610 in the primary view | follow-up | 612 | – | `data/runs_small.csv` | 9 setups × 66 + 18 Cursor-tree pstack rows. Minus 2 `pin_violation` rows | verified | – |
| 6 | 223 counted four-hour results, 25 gstack | native | 223 | – | `data/runs_native.csv` | 3 × 66 + 16 + 9 | verified | Excludes 10 Codex-limit, 2 Codex-hit cap runs, 196 limit attempts and others (report Appendix A) |
| 7 | Two Haiku-pinned runs used Opus | follow-up | 2 | 612 | `summary_small.json` `pin_violation_runs`. raw `byModel` | element-web-ecfd1736 (58 requests), navidrome-874b17b8 (18), both pstack-cc-haiku, `claude-opus-5` | verified | Scan of every small-model row on both machines found no other run with an unintended model. No pinned Opus run used another model |
| 8 | 196 weekly-limit attempts, 154 SWE + 42 RB | native | 196 | – | archived `invalid-limit/` run folders | count of folders with the limit line | corrected (split) | The deviation log says 152 + 44 |
| 9 | Claude Code 2.1.354, web tools off, every run | all | all run folders | – | `system/init` event in every PC and VM run folder | read | verified (trace) | – |
| 10 | Every capped run stopped at its cap | all | – | – | raw `wallMs` by `endedBy` | SWE 90.0–90.3, RB 120.0–120.5, native 240.0 min | verified | – |
| 11 | Cap-rerun rule applied once, 9 later qualifying runs not rerun | main + follow-up | 9 | – | PC IO-pressure log against capped rows | literal threshold | verified (trace) | 8 of the 9 already scored 1 |

## Main round (Chapter 4)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 12 | Plain 46/47 SWE, pstack 46, v4g-opus 46, plain-parallel 45, v4k 45, gstack 43, v4g 41, v4j 41 | main SWE | as stated | 47 | `runs_main.csv` `solved` | count | verified | Wilson intervals in `NUMBERS.md` |
| 13 | No setup solved an SWE-Bench Pro task plain missed | main SWE | 0 | 47 | `runs_main.csv` | paired | verified | Newcombe interval for a tie: −8.3 to +8.3 pts (`derived/audit_stats.md` §3) |
| 14 | RB mean reward plain 0.888 (16), v4k 0.876 (15), pstack 0.861 (14), v4g-opus 0.853 (14), plain-parallel 0.851 (15), v4g 0.778 (10), v4j 0.773 (12), gstack 0.763 (11) | main RB | sum of reward | 19 | `runs_main.csv` `reward` | mean, equal weight per task | verified | Official grades: plain-parallel 0.842, gstack 0.759 |
| 15 | Preregistered SWE rule: v4g and v4j worse than plain and pstack | main SWE | −10.6 pts | 47 | `derived/audit_stats.md` §1 | paired bootstrap, 10,000, seed 20261228 | corrected (was unreported) | Intervals −19.1 to −2.1 (v4g vs plain), −21.3 to −2.1 (v4j vs plain). The same document's 15-point note says "no clear difference" |
| 16 | gstack, v4g, v4j past the RoadmapBench 0.1 band | main RB | −0.125, −0.110, −0.116 | 19 | `derived/audit_stats.md` §2 | mean paired diff | verified | Only gstack's interval excludes 0 |
| 17 | gstack RB Wilcoxon p 0.031, Holm 0.219 | main RB | 6 non-zero, all negative | 19 | `summary.json` | scipy exact, zeros dropped, Holm over 7 | verified | Test chosen after the preregistration. Robust to tie rules (0.015 to 0.049) |
| 18 | No comparison clears Holm 0.05 on its primary measure | main | 0 | 14 | `summary.json` | smallest Holm 0.219 (RB), 0.438 (SWE) | verified | Holm framework added later |
| 19 | v4g 40 of 44 non-tuning SWE tasks (plain 43), 1 of its 3 tuning tasks | main SWE | 40, 1 | 44, 3 | `data/tuning_tasks.json`, `audit_stats.md` §6 | split | corrected (was unreported) | Preregistered split |
| 20 | Corrected grades moved v4j SWE and gstack RB McNemar 0.031 to 0.062, gstack RB Wilcoxon 0.016 to 0.031 | main | – | – | `runs_main.csv` official vs corrected | recomputed | verified | – |
| 21 | pstack-cc (VM) 44/47, 13/19, 0.849 | follow-up Opus | 44, 13 | 47, 19 | `summary_small.json` `opus_pstack_cc` | count | verified | Cross-machine against plain |

## Coverage and grading cases (Chapters 3, 5 to 7)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 22 | SWE: 34 solved by all, 1 by none, picker 46. RB: 7, 2, 17 | main | as stated | 47, 19 | `charts/data/c5_coverage.csv`, `runs_main.csv` | per-task sets | verified | – |
| 23 | 197 of 200 failed or partial grades regraded | main + follow-up | 197 | 200 | `data/regrade_logs/main_pass1.tsv` | join on task and setup | corrected (was "every") | 3 late VM Sonnet runs not regraded |
| 24 | 12 differed, 11 confirmed to full pass, 1 disagreement kept official | main + follow-up | 11 | 12 | `data/corrected_grades.csv`, `main_pass2.tsv` | both regrades agree | verified | – |
| 25 | Of the 11 changes: 6 HippoStack, 2 gstack, 2 plain-parallel, 1 pstack-cc-haiku, 0 plain | main + follow-up | 6 | 11 | `corrected_grades.csv` `config` | count | corrected (attribution added) | – |
| 26 | 12 passes regraded in a Dec 26 load check, all stayed passes | one task | 12 | 12 | PC load-check log | read | verified (trace) | One task only |
| 27 | All 24 failed or partial native grades matched on regrade | native | 24 | 24 | `regrade_logs/native_pass1.tsv` | compare | verified | – |
| 28 | Diesel: every Opus-coded main-round patch moved the `distinct_on` gate, hidden test fails to compile, 0 of 14 | main RB dsl-2.1.0 | 8 attempts | 8 | patches and grade logs (unpublished) | read | verified (trace) | – |
| 29 | Check A: 7 of 7 Opus patches pass with the gate line undone. Control still fails | diagnostic | 7 | 7 | `data/dsl_counterfactuals.csv` | regrades | verified | Revert script v1 fault disclosed, v2 reported |
| 30 | Check B: 9 of 9 pass the explicit test. Gold passes, empty fails | diagnostic | 9 | 9 | `dsl_counterfactuals.csv` | regrades | verified | Test edit: four calls rewritten, 8 lines out and 6 in incl. a 2-line comment (corrected from "14 lines" and "four lines") |
| 31 | Repeats: plain 0/5, v4g 4/5, v4g-opus 1/5 | diagnostic | – | 15 | `data/dsl_repeats.csv` | count | verified | Fisher p 0.048 and 0.21, uncorrected |
| 32 | Upstream commit 721ec81e1 makes the same change, first released in 2.1.1 | public | – | – | GitHub API, diesel-rs/diesel, read 28 Dec | file contents at tags v2.1.0, v2.1.1, v2.2.0 | corrected (release was "2.2.0") | aumetra, 2023-06-09 |
| 33 | Gate moved by Sonnet 3 of 5, Haiku 0 of 10, Opus in all but one attempt | all rounds dsl-2.1.0 | – | – | patches (unpublished) | read | verified (trace) | Answers the earlier "not checked" |
| 34 | Polars: grader imports preinstalled 0.20.31, reference installs 1.0.0, hidden tests pass 51/51 on 1.0.0 | RB plr-1.0.0 | 51 | 51 | task files, 8 grade logs. local reproduction | read | verified (mechanism), unverifiable (51/51 log not kept) | – |
| 35 | Open Library: all 8 used a transaction, fake has none, 4/8 each. With a no-op method v4j and v4k pass 8/8 | SWE openlibrary-7cbfb812 | 2 | 8 | patches, grade logs. local harness | read | verified (4/8), unverifiable (8/8 log not kept) | Author's harness, not the benchmark container |
| 36 | mko-3.0.0 ceiling 0.875 in every round | RB | – | – | all three CSVs | max | verified | Mechanism from a local reproduction |
| 37 | Those four tasks cover every main-round plain Opus miss | main | 4 | 4 | `runs_main.csv` plain reward < 1 | list | verified | Main round only |

## Costs and time (Chapter 8)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 38 | $/run SWE: plain 1.02, pstack 2.20, v4g-opus 2.23, gstack 9.55 | main SWE | sum `est_cost_usd` | 47 | `runs_main.csv` | mean | verified | Estimate at list prices, cache writes 1.5x |
| 39 | $/solve RB: plain 5.44, v4j 4.22, gstack 38.68 | main RB | sum `est_cost_usd` | solves | `runs_main.csv` | sum / solved, failures included | verified | Excludes set-aside first tries (plain 6.63, gstack 53.15 with them). v4j/plain ratio 0.78 (0.47–1.34) |
| 40 | Cache writes priced by lifetime: total about $2,375, SWE plain $1.19 vs v4g $1.06 per solve | main | – | 528 | `derived/cache_ttl_main.md` | transcript 5m/1h split | corrected (earlier: "transcripts don't split") | Main round only |
| 41 | Main round $2,336 estimated | main | – | 528 | `runs_main.csv` | sum | verified | – |
| 42 | Plain Haiku RB $/solve $0.41 to $2.30 after per-request pricing | follow-up | – | 9 solves | `data/haiku_requests.csv`, `summary_small.json` | per-request cards | verified | $15.55 of the rise is the over-100K card |
| 43 | 43.5% of Haiku requests over 100K tokens | main + follow-up | 12,772 | 29,362 | `haiku_requests.csv` | sum, counted runs | verified | – |
| 44 | Plain + parallel: 14.6 to 24.6 min, $1.02 to $3.99, 45 vs 46. RB $4.58 to $12.11, 15 vs 16 | main | – | – | `runs_main.csv` | means | verified | – |
| 45 | v4k manager waits 93.5% of wall time on RB | main RB | – | 19 runs | `derived/overhead_summary.csv` | pooled share | verified (exploratory) | Heuristic classifier. Median run 92.6% |
| 46 | Files read by more than one agent, RB: about 24 (plain-parallel), about 40 (gstack) per run. 31 and 106 extra reads | main RB | – | 19, 18 runs | overhead rows (unpublished), `overhead_summary.csv` | per-run means | corrected ("31 and 106 files") | gstack 18 of 19 runs |
| 47 | Overhead table covers 525 of 528 counted runs | main | 525 | 528 | `overhead_summary.csv` `runs` | wallMs identity | corrected (earlier "18 of 19 for four setups") | 3 reruns predate their overhead rows |

## Escalation, hooks, routing (Chapter 10)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 48 | v4g called Opus in 0 of 66 runs | main | 0 | 66 | `runs_main.csv` `models` | presence | verified | – |
| 49 | Fable in 54 of 66 v4g runs | main | 54 | 66 | `models` | presence | verified | 53 with at least 2,000 output tokens |
| 50 | v4j lead coded alone in 15 of 47 SWE runs | main | 15 | 47 | raw `byModel`, transcripts | no non-Haiku developer, lead edits, non-empty patch | corrected (was 16) | The 16th went to the allowed Opus developer |
| 51 | No HippoStack lead declared the chain lane | main | 0 | 264 | transcripts | `Lane:` lines | verified (trace), wider than earlier "16 sampled" | solo 215, fast 5, none 44 |
| 52 | Start hook opened no job: SWE 11/11/25/17, RB 5/5/5/8 | main | – | 47, 19 | transcripts | full scan | corrected (RB counts) | 2 RB tasks had no timeout record |
| 53 | v4k: Haiku coded only in two Navidrome runs | main SWE | 2 | 47 | `models`, transcripts | read | verified | – |
| 54 | gstack guard timed out 461 times in 49 of 66 runs | main | 461 | 66 runs | transcripts | `hook_cancelled` events | verified (trace) | Earlier draft gave a 4-run sample (71) |
| 55 | SWE routing: 4 sends, all already solved. 6 failures missed | main SWE | 0 TP, 4 FP | 47 | `data/routing.json` | simulation | verified (exploratory) | – |
| 56 | RB oracle after failure: $87.02 to $92.18 (+5.9%), 36.3 to 51.9 min (+42.9%), 17 vs 16 | main RB | – | 19 | `routing.json` | simulation | verified (exploratory) | v4g only. With v4j: about 1% cheaper than plain |
| 57 | RB oracle before starting: 17/19 for $68.46, 31.2 min | main RB | – | 19 | `derived/audit_stats.md` §8 | simulation | new (exploratory) | Needs a predictor nobody has |

## Smaller models and model-by-pack (Chapters 11, 12)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 58 | Small-model solves and rewards (Chapter 11 tables) | follow-up | – | 47/45, 19 | `runs_small.csv` | count, mean | verified | – |
| 59 | gstack on Haiku and Sonnet worse than plain on RB reward, Holm 0.011 | follow-up RB | p 0.0019, 0.0020 | 19 | `derived/audit_stats.md` §4 | Wilcoxon, Holm over 6 | corrected (earlier "every Holm p ≥ 0.094") | Test added later |
| 60 | HippoStack on Sonnet 15 vs 14 full solves, reward 0.859 vs 0.894 | follow-up RB | 15 | 19 | `runs_small.csv` | count | verified | – |
| 61 | Haiku RB pools: 3 rescues in 30 chances (3 tasks), 9 losses in 27 (7 tasks) | follow-up RB | 3, 9 | 30, 27 | `data/rescue_break.csv` | pack–task pairs | verified | – |
| 62 | Losses outnumber rescues for every model on both benchmarks | pools | – | – | `capability_summary.json` `pooled` | pooled | verified (pooled), false per pack in 2 cells | – |
| 63 | Interaction RB: +7.0 pts on full solves, −11.4 (−24.4 to −1.3) on mean reward | pools | – | 19 matched | `capability_summary.json` `interaction` | task-cluster bootstrap 4,000 | corrected (reward version added) | Full-solve lower bound −14 to −16 by seed |
| 64 | Larger half lost more in 4 of 6 cells | pools | 4 | 6 | `rescue_break.csv`, `task_complexity.csv` | median split by lines | verified | Files split also 4 of 6, different cells |
| 65 | Element Web: plain Haiku's test used the wrong order. gstack-haiku caught it in its `/review` turn. HippoStack-haiku had it right first | follow-up SWE element-web-ecfd1736 | – | – | transcripts | read | verified (trace), "independent reviewer" corrected | gstack-haiku had no subagent. Same session |
| 66 | Trace coverage: 11 of 11 rescues, 31 of 52 losses read | pools | 31 | 52 | private trace notes | count | corrected (earlier "breaks not yet read") | 21 losses unread |

## Four-hour round (Chapter 13)

| # | Claim | Scope | Num | Den | Source + field | Computation | Status | Uncertainty / note |
|---|---|---|---|---|---|---|---|---|
| 67 | Common sets: SWE 16 (all 15), RB 9 (8, 5, 7, 8) | native | – | 16, 9 | `runs_native.csv` | intersect, count | verified | – |
| 68 | Pairwise: SWE gstack 15 v 15 /16, pstack 46 v 45 /47, HippoStack 45 v 45 /47. RB 5 v 8 /9, 14 v 15 /19, 14 v 15 /19 | native | – | – | `runs_native.csv` | paired | verified | – |
| 69 | Tokens vs plain: 45.4x /16, 10.7x /47, 2.1x /47, 14.8x /9, 4.9x /19, 2.1x /19. On the common sets HippoStack 13.9x and 7.5x | native | – | – | `derived/audit_stats.md` §7 | ratio of sums, Claude tokens | corrected (baselines differ) | Codex excluded |
| 70 | gstack RB −0.109, interval −0.216 to 0.000 | native | – | 9 | `audit_stats.md` §7 | exact percentile bound | corrected (was −0.030) | – |
| 71 | gstack: six stages in 24 of 25, Codex beyond its probe in 17 of 25 | native | 24, 17 | 25 | `data/native_stages.jsonl` | stages sent, Codex sessions and tokens | verified | "Reviewed" is a heuristic |
| 72 | pstack: developers in 47 of 66 runs, xhigh in 24 of 47, no panel in 66 | native | – | 66 | `native_stages.jsonl`, raw effort records | count | corrected (earlier "developers at xhigh") | – |
| 73 | HippoStack full team: Fable and Sonnet in 66 of 66 | native | 66 | 66 | `native_stages.jsonl` | presence | verified | – |
| 74 | First full-team RB pass: 10 of 19 without a source change (2 empty, 8 notes only). Rerun 14 of 19 | native RB | 10 | 19 | archived first-pass folders, `runs_native.csv` | read | verified (trace) | "Work was on the branch" rests on session text |
| 75 | Stopping rule set after 149 of 223 counted results | native | 149 | 223 | `runs_native.csv` `at` | count before 18:30Z | verified | Includes all 9 counted RB gstack results |
| 76 | 41 of 55 gstack tasks hit by the weekly limit never got a valid run | native | 41 | 55 | archived limit folders vs `runs_native.csv` | set difference | corrected (earlier "reran all") | – |
| 77 | $/solve: SWE $8.79 vs $0.80 (HippoStack vs plain), RB $24.10 vs $4.16 | native | – | 47, 19 | `runs_native.csv` | sum / solved | verified | Claude tokens only |
| 78 | Median minutes on the 16 shared SWE tasks: 8, 10, 29, 47 | native | – | 16 | `runs_native.csv` `wall_min` | median | verified | VM overloaded at times |
