DIAGNOSTIC ONLY (exploratory). RoadmapBench, all 19 tasks, with dsl-2.1.0 scored by regrade B (original patch, fixed test) instead of the official grade. Official scores are in NUMBERS.md.

| Configuration | Mean reward, official | Mean reward, dsl-2.1.0 by B | Diff vs plain, official | Diff vs plain, dsl-2.1.0 by B | Solved, official | Solved, dsl-2.1.0 by B | Est. $/solve, dsl-2.1.0 by B |
|---|---|---|---|---|---|---|---|
| plain | 0.888 | 0.941 | – | – | 16/19 | 17/19 | $5.12 |
| plain-parallel | 0.851 | 0.904 | -0.037 | -0.037 | 15/19 | 16/19 | $14.38 |
| pstack | 0.861 | 0.913 | -0.027 | -0.027 | 14/19 | 15/19 | $11.48 |
| gstack | 0.763 | 0.816 | -0.125 | -0.125 | 11/19 | 12/19 | $35.46 |
| tstack-v4g | 0.778 | 0.778 | -0.110 | -0.162 | 10/19 | 10/19 | $4.56 |
| tstack-v4g-opus | 0.853 | 0.905 | -0.036 | -0.036 | 14/19 | 15/19 | $7.64 |
| tstack-v4j | 0.773 | 0.773 | -0.116 | -0.168 | 12/19 | 12/19 | $4.22 |
| tstack-v4k | 0.876 | 0.929 | -0.012 | -0.012 | 15/19 | 16/19 | $9.48 |

Calculated by analysis/dsl_counterfactuals.py from charts/data/c5_heatmap_rb.csv, data/runs_main.csv (est_cost_usd, an estimate at API list prices) and data/dsl_counterfactuals.csv.
