# Audit statistics (Dec 28 2026)

Written by `analysis/audit_stats.py` from the published CSVs. Exploratory unless a section says it is the preregistered rule. Bootstrap: 10,000 task resamples, numpy seed 20261228.

## 1. Preregistered SWE-Bench Pro rule: HippoStack version minus each comparator, solved tasks

| Version | vs | Diff (pts) | 95% bootstrap | Interval excludes 0? | Gap of 15 points or more? |
|---|---|---|---|---|---|
| tstack-v4g | plain | -10.6 | -19.1 to -2.1 | yes | no |
| tstack-v4g | pstack | -10.6 | -21.3 to -2.1 | yes | no |
| tstack-v4g | gstack | -4.3 | -17.0 to +6.4 | no | no |
| tstack-v4g-opus | plain | +0.0 | +0.0 to +0.0 | no | no |
| tstack-v4g-opus | pstack | +0.0 | +0.0 to +0.0 | no | no |
| tstack-v4g-opus | gstack | +6.4 | +0.0 to +14.9 | no | no |
| tstack-v4j | plain | -10.6 | -21.3 to -2.1 | yes | no |
| tstack-v4j | pstack | -10.6 | -19.1 to -2.1 | yes | no |
| tstack-v4j | gstack | -4.3 | -14.9 to +6.4 | no | no |
| tstack-v4k | plain | -2.1 | -6.4 to +0.0 | no | no |
| tstack-v4k | pstack | -2.1 | -6.4 to +0.0 | no | no |
| tstack-v4k | gstack | +4.3 | -4.3 to +12.8 | no | no |

The same preregistration says gaps under about 15 points are reported as "no clear difference", so a difference whose interval excludes 0 but is under 15 points meets one sentence of the rule and not the other.

## 2. Preregistered RoadmapBench rule: mean reward against plain, 0.1 band

| Configuration | Diff | 95% bootstrap | Under 0.1? |
|---|---|---|---|
| plain-parallel | -0.037 | -0.111 to +0.000 | yes |
| pstack | -0.027 | -0.071 to +0.000 | yes |
| gstack | -0.125 | -0.248 to -0.035 | no |
| tstack-v4g | -0.110 | -0.256 to +0.056 | no |
| tstack-v4g-opus | -0.036 | -0.091 to +0.000 | yes |
| tstack-v4j | -0.116 | -0.294 to +0.065 | no |
| tstack-v4k | -0.012 | -0.035 to +0.000 | yes |

## 3. Newcombe paired 95% intervals for solve-rate differences against plain (points)

| Benchmark | Configuration | Arm only / plain only | Diff | 95% interval |
|---|---|---|---|---|
| SWE-Bench Pro | plain-parallel | 0 / 1 | -2.1 | -11.7 to +6.3 |
| SWE-Bench Pro | pstack | 0 / 0 | +0.0 | -8.3 to +8.3 |
| SWE-Bench Pro | gstack | 0 / 3 | -6.4 | -17.6 to +2.9 |
| SWE-Bench Pro | tstack-v4g | 0 / 5 | -10.6 | -22.9 to -0.3 |
| SWE-Bench Pro | tstack-v4g-opus | 0 / 0 | +0.0 | -8.3 to +8.3 |
| SWE-Bench Pro | tstack-v4j | 0 / 5 | -10.6 | -22.9 to -0.3 |
| SWE-Bench Pro | tstack-v4k | 0 / 1 | -2.1 | -11.7 to +6.3 |
| RoadmapBench | plain-parallel | 0 / 1 | -5.3 | -22.6 to +11.2 |
| RoadmapBench | pstack | 0 / 2 | -10.5 | -29.3 to +7.7 |
| RoadmapBench | gstack | 0 / 5 | -26.3 | -46.6 to -3.2 |
| RoadmapBench | tstack-v4g | 1 / 7 | -31.6 | -54.7 to -2.3 |
| RoadmapBench | tstack-v4g-opus | 0 / 2 | -10.5 | -29.3 to +7.7 |
| RoadmapBench | tstack-v4j | 1 / 5 | -21.1 | -44.3 to +5.3 |
| RoadmapBench | tstack-v4k | 0 / 1 | -5.3 | -22.6 to +11.2 |

A tie in solved tasks (pstack and v4g-opus on SWE-Bench Pro) is compatible with differences of about 8 points either way. It is a tie in counts, not evidence of equivalence.

## 4. Small models, RoadmapBench mean reward against same-model plain (Wilcoxon, Holm over 6 arms)

| Arm | Tasks | Mean diff | Wilcoxon p | Holm |
|---|---|---|---|---|
| tstack-haiku | 19 | -0.083 | 0.2344 | 0.703 |
| pstack-cc-haiku | 19 | -0.093 | 0.1250 | 0.500 |
| gstack-haiku | 19 | -0.367 | 0.0019 | 0.011 |
| tstack-sonnet | 19 | -0.034 | 0.8750 | 1.000 |
| pstack-cc-sonnet | 19 | -0.059 | 0.5000 | 1.000 |
| gstack-sonnet | 19 | -0.175 | 0.0020 | 0.011 |

## 5. Main round, estimated cost per solve with the set-aside first tries added back

| Benchmark | Configuration | Solved | Counted runs $ | + first tries $ | $/solve | $/solve incl. first tries |
|---|---|---|---|---|---|---|
| SWE-Bench Pro | plain | 46 | 48.16 | 0.00 | 1.05 | 1.05 |
| SWE-Bench Pro | plain-parallel | 45 | 187.31 | 12.95 | 4.16 | 4.45 |
| SWE-Bench Pro | pstack | 46 | 103.23 | 0.00 | 2.24 | 2.24 |
| SWE-Bench Pro | gstack | 43 | 448.99 | 0.00 | 10.44 | 10.44 |
| SWE-Bench Pro | tstack-v4g | 41 | 46.92 | 0.00 | 1.14 | 1.14 |
| SWE-Bench Pro | tstack-v4g-opus | 46 | 104.66 | 0.00 | 2.28 | 2.28 |
| SWE-Bench Pro | tstack-v4j | 41 | 46.81 | 0.00 | 1.14 | 1.14 |
| SWE-Bench Pro | tstack-v4k | 45 | 72.58 | 5.54 | 1.61 | 1.74 |
| RoadmapBench | plain | 16 | 87.02 | 18.99 | 5.44 | 6.63 |
| RoadmapBench | plain-parallel | 15 | 230.03 | 0.00 | 15.34 | 15.34 |
| RoadmapBench | pstack | 14 | 172.18 | 53.57 | 12.30 | 16.13 |
| RoadmapBench | gstack | 11 | 425.53 | 159.09 | 38.68 | 53.15 |
| RoadmapBench | tstack-v4g | 10 | 45.60 | 0.00 | 4.56 | 4.56 |
| RoadmapBench | tstack-v4g-opus | 14 | 114.62 | 31.48 | 8.19 | 10.44 |
| RoadmapBench | tstack-v4j | 12 | 50.68 | 0.00 | 4.22 | 4.22 |
| RoadmapBench | tstack-v4k | 15 | 151.65 | 0.00 | 10.11 | 10.11 |

## 6. Preregistered v4g split: the tuning tasks against the other SWE-Bench Pro tasks

| Configuration | Solved on the 44 other tasks | Solved on the 3 tuning tasks |
|---|---|---|
| plain | 43 | 3 |
| plain-parallel | 42 | 3 |
| pstack | 43 | 3 |
| gstack | 41 | 2 |
| tstack-v4g | 40 | 1 |
| tstack-v4g-opus | 43 | 3 |
| tstack-v4j | 38 | 3 |
| tstack-v4k | 42 | 3 |

## 7. Four-hour round: Claude tokens against plain on each task set (ratio of sums; Codex excluded)

| Benchmark | Task set | Tasks | Plain mean tokens (M) | gstack | pstack | HippoStack |
|---|---|---|---|---|---|---|
| SWE-Bench Pro | four-way common | 16 | 0.398 | 45.37x (n=16) | 2.80x (n=16) | 13.89x (n=16) |
| SWE-Bench Pro | all tasks with a pair | 47 | 0.546 | 45.37x (n=16) | 2.11x (n=47) | 10.71x (n=47) |
| RoadmapBench | four-way common | 9 | 2.074 | 14.83x (n=9) | 2.46x (n=9) | 7.47x (n=9) |
| RoadmapBench | all tasks with a pair | 19 | 4.472 | 14.83x (n=9) | 2.15x (n=19) | 4.87x (n=19) |

gstack against plain on RoadmapBench (9 tasks): mean reward difference -0.109. 3 tasks differ, all negative. A resample contains none of them with probability (6/9)^9 = 2.6%. That is above 2.5%, so the exact upper end of the 95% percentile interval is 0.000. The -0.030 printed earlier came from one seed.

## 8. Routing: an oracle that chooses the model before starting (upper bound)

Cost and time take the cheap arm's recorded run where it solved and plain's recorded run where it did not. Nobody has this predictor; it shows where the value of routing would have to come from.

| Benchmark | Cheap arm | Solved | Est. $ | Min per task | Plain alone: solved, $, min |
|---|---|---|---|---|---|
| SWE-Bench Pro | tstack-v4g | 46/47 | 46.11 | 15.8 | 46, 48.16, 14.6 |
| SWE-Bench Pro | tstack-v4j | 46/47 | 48.05 | 19.9 | 46, 48.16, 14.6 |
| RoadmapBench | tstack-v4g | 17/19 | 68.46 | 31.2 | 16, 87.02, 36.3 |
| RoadmapBench | tstack-v4j | 17/19 | 73.19 | 33.9 | 16, 87.02, 36.3 |

