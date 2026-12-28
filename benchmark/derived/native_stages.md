| Benchmark | Setup | Runs | Models seen (share of messages) | Median helper spawns | Notes |
|---|---|---|---|---|---|
| RoadmapBench | gstack-full | 9 | opus-5-6 100% | 9 | all six stages sent in 8/9; Codex reviewed in 4/9 (probe only 5, no Codex session 0); median Codex tokens 15,702 |
| RoadmapBench | plain-full | 19 | opus-5-6 100% | 0 |  |
| RoadmapBench | pstack-cc-full | 19 | opus-5-6 100% | 4 | poteto-agent developers spawned in 16/19 |
| RoadmapBench | tstack-full | 19 | sonnet-5-6 39%, opus-5-6 36%, fable-5-2 25% | 13 | Fable ran in 19/19, Sonnet in 19/19; graded from the job branch in 10/19 |
| SWE-Bench Pro | gstack-full | 16 | opus-5-6 100% | 6 | all six stages sent in 16/16; Codex reviewed in 13/16 (probe only 1, no Codex session 2); median Codex tokens 259,677 |
| SWE-Bench Pro | plain-full | 47 | opus-5-6 100% | 0 |  |
| SWE-Bench Pro | pstack-cc-full | 47 | opus-5-6 100% | 1 | poteto-agent developers spawned in 31/47 |
| SWE-Bench Pro | tstack-full | 47 | opus-5-6 40%, fable-5-2 38%, sonnet-5-6 22% | 9 | Fable ran in 47/47, Sonnet in 47/47; graded from the job branch in 0/47 |
