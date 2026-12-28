#!/usr/bin/env python3
"""Per-configuration overhead summary from the full-run overhead rows (one JSON object per run).

EXPLORATORY. Not part of either preregistration. Phase labels come from a regex/heuristic classifier of tool calls
(see the overhead method notes, heuristics H1-H23); treat shares as approximate.

Usage: python3 -I overhead_summary.py <overhead_dir> <runs_main.csv> [out.csv]

<overhead_dir> holds swe.jsonl and rb.jsonl (counted runs) and swecap.jsonl / rbcap.jsonl (set-aside first tries,
ignored here). Only the 8 main configurations are summarised; small-model rows are skipped. A row is used only if its
(benchmark, task, config) is graded in runs_main.csv and its reward matches the graded reward, so the summary covers
the same runs as NUMBERS.md. Mismatches are counted and printed.

Price convention: the overhead rows price tokens with the overhead script's table (cache read = 0.05 x input for
every family, so Fable cache reads at $0.40/M). NUMBERS.md prices Fable cache reads at the listed $0.20/M. So $ here
are NOT the official estimates; only the lead/subagent split and phase shares are used from them.
"""
import os, csv, json, sys
from collections import defaultdict

ARMS = ['plain', 'plain-parallel', 'pstack', 'gstack', 'tstack-v4g', 'tstack-v4g-opus', 'tstack-v4j', 'tstack-v4k']
FILES = {'SWE-Bench Pro': 'swe.jsonl', 'RoadmapBench': 'rb.jsonl'}


WALL = {}
# Dec 28 audit fix: overhead rows are matched to counted runs by identical wallMs, not by reward (corrected grades
# changed rewards, so reward stopped being an identity key). RAW_DIR holds the unpublished raw result rows.
RAW_DIR = os.environ.get('RAW_DIR', 'raw')
def load_wall():
    B = {'SWE-Bench Pro': 'bench56', 'RoadmapBench': 'rb-bench56'}
    for bench, b in B.items():
        for l in open(os.path.join(RAW_DIR, f'{b}-runs.jsonl')):
            if not l.strip(): continue
            r = json.loads(l)
            if r.get('endedBy') == 'infra': continue
            WALL[(bench, r['short'], r['arm'])] = r.get('wallMs')
def main(odir, runs_csv, out_csv=None):
    load_wall()
    graded = {}
    for r in csv.DictReader(open(runs_csv)):
        if r['graded'] == 'True':
            graded[(r['benchmark'], r['task'], r['config'])] = float(r['reward'])
    out = []
    for bench, fn in FILES.items():
        acc = defaultdict(lambda: defaultdict(float))
        skipped = defaultdict(int)
        for line in open(f'{odir}/{fn}'):
            x = json.loads(line)
            arm = x.get('arm')
            if arm not in ARMS:
                continue
            key = (bench, x['short'], arm)
            if key not in graded or WALL.get(key) != x['wallMs']:
                skipped[arm] += 1
                continue
            a = acc[arm]
            wall = x['wallMs']
            lead = x['lead']
            a['n'] += 1
            a['wall_ms'] += wall
            a['lead_subagent_wait_ms'] += lead['wallByActivity'].get('subagentWait', 0)
            a['lead_idle_ms'] += lead['wallByActivity'].get('idle', 0)
            a['agent_ms'] += x['agentTime']['totalMs']
            bp = x['agentTime']['byPhase']
            for ph in ('planning', 'process', 'testing', 'build', 'review', 'setup', 'exploration', 'implementation',
                       'corrections', 'delegation'):
                a['agent_' + ph + '_ms'] += bp.get(ph, 0)
            a['usd_total'] += x['usd']['total'] or 0
            a['usd_lead'] += x['usd'].get('lead') or 0
            a['usd_sub'] += x['usd'].get('subagents') or 0
            a['spawns'] += x['delegation']['spawns']
            a['cross_extra_reads'] += x['duplicates']['crossAgentExtraReads']
            a['same_rereads'] += x['duplicates']['sameAgentRereads']
            a['test_reruns'] += x['duplicates']['testReruns']
            a['reviews'] += x['reviews']['n']
            a['reviews_changed_nothing'] += x['reviews']['changedNothing']
            a['min_wall_pct'] = min(a.get('min_wall_pct', 1e9), x['accounted']['wallPct'])
            a['min_usd_pct'] = min(a.get('min_usd_pct', 1e9), x['accounted']['usdPct'])
        for arm in ARMS:
            a = acc[arm]
            n = a['n'] or 1
            am = a['agent_ms'] or 1
            ut = a['usd_total'] or 1
            out.append({
                'benchmark': bench, 'config': arm, 'runs': int(a['n']), 'skipped_rows': skipped[arm],
                'mean_wall_min': round(a['wall_ms'] / n / 60000, 1),
                'lead_waiting_on_subagents_pct_of_wall': round(100 * a['lead_subagent_wait_ms'] / (a['wall_ms'] or 1), 1),
                'lead_idle_pct_of_wall': round(100 * a['lead_idle_ms'] / (a['wall_ms'] or 1), 1),
                'agent_time_over_wall': round(a['agent_ms'] / (a['wall_ms'] or 1), 2),
                **{f'agent_{ph}_pct': round(100 * a['agent_' + ph + '_ms'] / am, 1) for ph in (
                    'planning', 'process', 'testing', 'build', 'review', 'setup', 'exploration', 'implementation',
                    'corrections', 'delegation')},
                'subagent_share_of_cost_pct': round(100 * a['usd_sub'] / ut, 1),
                'mean_spawns': round(a['spawns'] / n, 2),
                'mean_cross_agent_extra_reads': round(a['cross_extra_reads'] / n, 1),
                'mean_same_agent_rereads': round(a['same_rereads'] / n, 1),
                'mean_duplicate_test_runs': round(a['test_reruns'] / n, 2),
                'reviews': int(a['reviews']), 'reviews_followed_by_no_source_edit': int(a['reviews_changed_nothing']),
                'min_wall_accounted_pct': a.get('min_wall_pct'), 'min_usd_accounted_pct': a.get('min_usd_pct'),
            })
    cols = list(out[0].keys())
    print('| ' + ' | '.join(cols) + ' |')
    print('|' + '---|' * len(cols))
    for r in out:
        print('| ' + ' | '.join(str(r[c]) for c in cols) + ' |')
    if out_csv:
        with open(out_csv, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
