#!/usr/bin/env python3
"""Stage-coverage table for the native runs: python3 -I stage_table.py <native_stages.jsonl> <runs_native.csv> > out.md

Counts only runs that are in runs_native.csv (valid, graded). A Codex session counts as a review when the run has more
than gstack's connection probe: the probe is one session whose prompt is "reply OK" (15,702 tokens in every case seen),
so a run "used Codex to review" when it has 2+ Codex sessions, or 1 session with more than 20,000 tokens.
"""
import csv, json, sys
from collections import defaultdict
from statistics import median

stages = {}
for l in open(sys.argv[1]):
    o = json.loads(l); b = 'RoadmapBench' if o['folder'].startswith('rb-') else 'SWE-Bench Pro'
    stages[(b, o['run'])] = o
valid = [(r['bench'], f"{r['task']}-{r['arm']}", r['arm']) for r in csv.DictReader(open(sys.argv[2]))]
G = defaultdict(list)
for b, run, arm in valid:
    if (b, run) in stages: G[(b, arm)].append(stages[(b, run)])
print('| Benchmark | Setup | Runs | Models seen (share of messages) | Median helper spawns | Notes |')
print('|---|---|---|---|---|---|')
for (b, arm), X in sorted(G.items()):
    tot = defaultdict(int)
    for x in X:
        for m, n in x['models'].items(): tot[m] += n
    s = sum(tot.values()) or 1
    models = ', '.join(f"{m.replace('claude-', '')} {100 * n / s:.0f}%" for m, n in sorted(tot.items(), key=lambda kv: -kv[1]) if n / s >= .01)
    sp = median(x['spawns'] for x in X)
    notes = []
    if arm == 'gstack-full':
        allsix = sum(all(x['stages_sent'].get(k) for k in ('office-hours', 'autoplan', 'review', 'qa', 'gstack-ship')) for x in X)
        rev = sum(x['codex_sessions'] >= 2 or x['codex_tokens'] > 20000 for x in X)
        probe = sum(1 <= x['codex_sessions'] and not (x['codex_sessions'] >= 2 or x['codex_tokens'] > 20000) for x in X)
        none = sum(x['codex_sessions'] == 0 for x in X)
        notes.append(f'all six stages sent in {allsix}/{len(X)}; Codex reviewed in {rev}/{len(X)} (probe only {probe}, no Codex session {none}); '
                     f'median Codex tokens {median(x["codex_tokens"] for x in X):,.0f}')
    if arm == 'tstack-full':
        jb = sum(x['captured_from'] != 'checkout' for x in X)
        fable = sum(any('fable' in m for m in x['models']) for x in X); son = sum(any('sonnet' in m for m in x['models']) for x in X)
        notes.append(f'Fable ran in {fable}/{len(X)}, Sonnet in {son}/{len(X)}; graded from the job branch in {jb}/{len(X)}')
    if arm == 'pstack-cc-full':
        pa = sum(any(k.startswith('pstack:poteto-agent') for k in x['spawn_types']) for x in X)
        notes.append(f'poteto-agent developers spawned in {pa}/{len(X)}')
    print(f"| {b} | {arm} | {len(X)} | {models} | {sp:g} | {'; '.join(notes)} |")
