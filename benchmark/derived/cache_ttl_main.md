# Cache-write TTL sensitivity, main round (528 counted runs)

Exploratory. The headline cost estimates price every cache write at 1.5x the input rate. Claude Code's transcripts record 5-minute and 1-hour cache writes separately (`usage.cache_creation.ephemeral_5m_input_tokens` and `ephemeral_1h_input_tokens`). The two sum exactly to `tokens_cache_write` in every arm and benchmark cell. This table re-prices the main round with 5-minute writes at 1.25x and 1-hour writes at 2x input (Anthropic list prices, read 2026-12-28 04:15 UTC). The input is the unpublished transcripts, so the free offline rebuild does not regenerate this table.

Main-round split: 111.9M 5-minute and 88.5M 1-hour write tokens. Lead sessions mostly write 1-hour cache; subagents write 5-minute cache. Haiku 1-hour writes on prompts over 100K tokens are priced at the lower card here (at most +1.5% for v4g on SWE-Bench Pro). The small-model and four-hour rounds were not re-priced. Total for the 528 runs: $2,336 at 1.5x, about $2,375 TTL-aware.

| bench | config | runs | solved | est $/run | est $/solve (1.5x writes) | TTL-aware $/solve (5m 1.25x, 1h 2x) | change |
|---|---|---|---|---|---|---|---|
| RoadmapBench | gstack | 19 | 11 | 22.40 | 38.68 | 41.48 | +7.2% |
| RoadmapBench | plain | 19 | 16 | 4.58 | 5.44 | 6.06 | +11.4% |
| RoadmapBench | plain-parallel | 19 | 15 | 12.11 | 15.34 | 14.68 | -4.3% |
| RoadmapBench | pstack | 19 | 14 | 9.06 | 12.30 | 12.42 | +1.0% |
| RoadmapBench | tstack-v4g | 19 | 10 | 2.40 | 4.56 | 4.29 | -5.8% |
| RoadmapBench | tstack-v4g-opus | 19 | 14 | 6.03 | 8.19 | 8.79 | +7.3% |
| RoadmapBench | tstack-v4j | 19 | 12 | 2.67 | 4.22 | 3.88 | -8.1% |
| RoadmapBench | tstack-v4k | 19 | 15 | 7.98 | 10.11 | 9.03 | -10.7% |
| SWE-Bench Pro | gstack | 47 | 43 | 9.55 | 10.44 | 11.10 | +6.3% |
| SWE-Bench Pro | plain | 47 | 46 | 1.02 | 1.05 | 1.19 | +13.6% |
| SWE-Bench Pro | plain-parallel | 47 | 45 | 3.99 | 4.16 | 4.01 | -3.7% |
| SWE-Bench Pro | pstack | 47 | 46 | 2.20 | 2.24 | 2.31 | +3.0% |
| SWE-Bench Pro | tstack-v4g | 47 | 41 | 1.00 | 1.14 | 1.06 | -7.4% |
| SWE-Bench Pro | tstack-v4g-opus | 47 | 46 | 2.23 | 2.28 | 2.38 | +4.6% |
| SWE-Bench Pro | tstack-v4j | 47 | 41 | 1.00 | 1.14 | 1.04 | -8.6% |
| SWE-Bench Pro | tstack-v4k | 47 | 45 | 1.54 | 1.61 | 1.45 | -10.3% |
