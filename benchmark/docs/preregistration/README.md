# Preregistrations and deviation logs

These files are copied unchanged from the benchmark machines. They were written during the experiment, before the runs they describe unless an entry says otherwise, and they have not been edited since. Where they disagree with the technical report, the report explains why. The report never changes what a preregistration said.

| File | Written | Covers | Source | md5 |
|---|---|---|---|---|
| `PREREG-swe-bench-pro.md` | 17 Dec 2026, before any result on these tasks | SWE-Bench Pro HARD-51 task list, exclusions, arms (Opus 5.5 rounds), caps, the analysis plan (paired bootstrap, 10,000 resamples, claim only if the interval excludes 0) | PC `bench/PREREG.md` | 74eda31fa584ece97d61e41c306e6436 |
| `PREREG-PC.md` | 19 Dec 2026 | Round 2 on the PC, new versions; "analysis the same as in PREREG.md" | PC `bench/PREREG-PC.md` | 43410f42c32bef292af4b9deea3b4682 |
| `PREREG-roadmapbench.md` | 20 Dec 2026, before any RoadmapBench run | Task selection rule, primary measure (mean reward), the 0.1 band | PC `rb-bench/PREREG-RB.md` (identical copy in `rb-bench56/`) | 80006ff2da8aa6daddfd736bdce400c8 |
| `PREREG-56.md` | 21 Dec 2026, with dated addenda through 27 Dec 18:30Z | The Opus 5.6 rounds: versions and file hashes, every added arm, cap-rerun rules, task moves to the VM, the corrected-grade rule, the four-hour round and its stopping rule | PC `bench56/PREREG-56.md`, the master copy | 9f720770eeb1719d89eee069afb41e66 |
| `DEVIATIONS-swe-bench-pro-rounds-1-2.md` | 17 to 21 Dec 2026 | Deviations in the Opus 5.5 SWE-Bench Pro rounds | PC `bench/DEVIATIONS.md` | 8d9eb7ffa727812f2ac83dbc64a6b36c |
| `DEVIATIONS-roadmapbench.md` | 20 to 26 Dec 2026 | RoadmapBench deviations, including the dropped task and the 5.5 pilot | PC `rb-bench56/DEVIATIONS-RB.md` | f94952e56337af062de06a54196048be |
| `DEVIATIONS-56.md` | 21 to 27 Dec 2026 | Opus 5.6 deviations up to 27 Dec 18:25 CST, including both model-pin violations | PC `bench56/DEVIATIONS-56.md`, the master copy | 9bd648f5fcb7779ba2235bc34846ff11 |
| `DEVIATIONS-56.vm-copy.md` | 27 Dec 2026 | The cloud VM's partial copy. Its last entry (27 Dec 23:25Z, the end of the four-hour round and how the stopping rule was applied) exists only here | VM `bench56/DEVIATIONS-56.md` | ac3efcb982839b91674c7f694050261a |

Notes:

- An earlier research folder held the VM's partial copies of `PREREG-56.md` and `DEVIATIONS-56.md`. They lack the original Opus 5.6 preregistration and every addendum before 26 Dec 08:10Z. The PC copies above are complete and contain everything in the VM copies except the one deviation entry noted.
- Some entries mention billing arrangements (a subscription, an organisation API key, a promotional credit). No key, token or account identifier appears in these files.
- The statistics used in the report beyond these plans (McNemar, Wilcoxon, Holm, a 4,000-resample bootstrap) were chosen afterwards. Report Appendix B lists every such change.
- Some counts in the deviation logs were later corrected against the archived run folders. For example, the 196 weekly-limit attempts split 154 SWE-Bench Pro and 42 RoadmapBench, not 152 and 44. The logs are left as written, and the report gives the corrected counts.
