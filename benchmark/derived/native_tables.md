# Native ("as designed") arms: results

Exploratory, reported separately from the preregistered comparison. Corrected grades are primary (idle regrades that agreed twice); official grades in data/runs_native.csv. Costs are estimated API-equivalent; Codex tokens are on the owner's ChatGPT plan.

## SWE-Bench Pro: 16 tasks with all four arms graded

| Arm | Solved | Mean reward | Mean tokens (M) | Median wall (min) | Est. cost per solve | vs plain-full: solved diff (McNemar p) | mean reward diff [95% CI] |
|---|---|---|---|---|---|---|---|
| plain-full | 15/16 | 0.938 | 0.4 | 8 | $0.69 | - | - |
| gstack-full | 15/16 | 0.938 | 18.0 | 47 | $11.94 | +0 / -0 (p=1.00) | +0.000 [+0.000, +0.000] |
| pstack-cc-full | 15/16 | 0.938 | 1.1 | 10 | $1.84 | +0 / -0 (p=1.00) | +0.000 [+0.000, +0.000] |
| tstack-full | 15/16 | 0.938 | 5.5 | 29 | $8.85 | +0 / -0 (p=1.00) | +0.000 [+0.000, +0.000] |

### SWE-Bench Pro: each arm against plain-full, on the tasks where both are graded

| Arm | Paired tasks | Arm solved | Plain solved | Arm only / plain only (McNemar p) | Mean reward diff [95% CI] | Tokens vs plain | Est. cost per solve (arm / plain) |
|---|---|---|---|---|---|---|---|
| gstack-full | 16 | 15 | 15 | 0 / 0 (p=1.00) | +0.000 [+0.000, +0.000] | 45.4x | $11.94 / $0.69 |
| pstack-cc-full | 47 | 46 | 45 | 1 / 0 (p=1.00) | +0.021 [+0.000, +0.064] | 2.1x | $1.85 / $0.80 |
| tstack-full | 47 | 45 | 45 | 0 / 0 (p=1.00) | +0.000 [+0.000, +0.000] | 10.7x | $8.79 / $0.80 |

## RoadmapBench: 9 tasks with all four arms graded

| Arm | Solved | Mean reward | Mean tokens (M) | Median wall (min) | Est. cost per solve | vs plain-full: solved diff (McNemar p) | mean reward diff [95% CI] |
|---|---|---|---|---|---|---|---|
| plain-full | 8/9 | 0.967 | 2.1 | 9 | $2.61 | - | - |
| gstack-full | 5/9 | 0.858 | 30.8 | 89 | $39.01 | +0 / -3 (p=0.25) | -0.109 [-0.216, -0.030] |
| pstack-cc-full | 7/9 | 0.954 | 5.1 | 21 | $6.80 | +0 / -1 (p=1.00) | -0.012 [-0.037, +0.000] |
| tstack-full | 8/9 | 0.909 | 15.5 | 51 | $16.50 | +1 / -1 (p=1.00) | -0.058 [-0.273, +0.100] |

### RoadmapBench: each arm against plain-full, on the tasks where both are graded

| Arm | Paired tasks | Arm solved | Plain solved | Arm only / plain only (McNemar p) | Mean reward diff [95% CI] | Tokens vs plain | Est. cost per solve (arm / plain) |
|---|---|---|---|---|---|---|---|
| gstack-full | 9 | 5 | 8 | 0 / 3 (p=0.25) | -0.109 [-0.216, -0.030] | 14.8x | $39.01 / $2.61 |
| pstack-cc-full | 19 | 14 | 15 | 0 / 1 (p=1.00) | +0.007 [-0.018, +0.039] | 2.1x | $11.74 / $4.16 |
| tstack-full | 19 | 14 | 15 | 1 / 2 (p=1.00) | -0.080 [-0.205, +0.018] | 4.9x | $24.10 / $4.16 |

Tasks where the arms disagree (corrected reward):

- fal-1.3.0: plain-full 1.00, gstack-full 0.67, pstack-cc-full 1.00, tstack-full 1.00
- fyn-2.1.0: plain-full 0.70, gstack-full 0.70, pstack-cc-full 0.70, tstack-full 1.00
- ktx-0.10.0: plain-full 1.00, gstack-full 0.73, pstack-cc-full 1.00, tstack-full 1.00
- prm-5.0.0: plain-full 1.00, gstack-full 0.62, pstack-cc-full 1.00, tstack-full 1.00
- pyg-1.6.3: plain-full 1.00, gstack-full 1.00, pstack-cc-full 0.89, tstack-full 1.00
- rat-0.21.0: plain-full 1.00, gstack-full 1.00, pstack-cc-full 1.00, tstack-full 0.18

