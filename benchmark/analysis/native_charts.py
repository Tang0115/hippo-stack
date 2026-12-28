#!/usr/bin/env python3
"""Chapter 13 charts: the as-designed (native) runs, from data/runs_native.csv (built by native.py).

Usage: python3 -I native_charts.py <research_dir>
Writes charts/c13_native_solved.{svg,png}, charts/c13_native_tokens.{svg,png} and charts/data/<name>.csv.
Same style and colours as charts.py: plain, pstack and gstack keep their colours; HippoStack uses v4g's.
"""
import csv, math, os, sys
from collections import defaultdict
from statistics import mean

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from matplotlib.ticker import MaxNLocator
from charts import COLOR, INK, INK2, GRID, save, titles, hbars, plt  # noqa: E402

ARMS = ['plain-full', 'pstack-cc-full', 'tstack-full', 'gstack-full']
NAME = {'plain-full': 'Plain Claude Code', 'pstack-cc-full': 'pstack', 'tstack-full': 'HippoStack full team',
        'gstack-full': 'gstack (Codex on)'}
COL = {'plain-full': COLOR['plain'], 'pstack-cc-full': COLOR['pstack'], 'tstack-full': COLOR['tstack-v4g'],
       'gstack-full': COLOR['gstack']}
BENCH = [('SWE-Bench Pro', 'swe'), ('RoadmapBench', 'rb')]
FOOT = ('Source: data/runs_native.csv, one run per task and setup, as their authors ship them. Exploratory; reported '
        'separately from the main comparison.')


def main(out):
    rows = list(csv.DictReader(open(f'{out}/data/runs_native.csv')))
    by = defaultdict(dict)
    for r in rows:
        by[(r['bench'], r['task'])][r['arm']] = r

    # 1. Solved, on the tasks where all four have a valid run
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2))
    data = []
    for ax, (bname, _) in zip(axes, BENCH):
        full = [k for k in by if k[0] == bname and all(a in by[k] for a in ARMS)]
        n = len(full)
        vals = [sum(int(by[k][a]['solved']) for k in full) for a in ARMS]
        hbars(ax, [NAME[a] for a in ARMS], vals, [COL[a] for a in ARMS], [f'{v} of {n}' for v in vals], xmax=n * 1.22)
        ax.set_title(f'{bname}: {n} tasks with all four graded', fontsize=13, loc='left', color=INK)
        ax.set_xlabel('tasks solved')
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        data += [[bname, NAME[a], v, n] for a, v in zip(ARMS, vals)]
    for ax in axes[1:]:
        ax.set_yticklabels([])
    titles(fig, 'Run as designed, no stack did clearly better than plain Claude Code',
           'Tasks solved on the tasks where all four setups have a valid run. gstack covers a subset: its Codex '
           'allowance ran out.', FOOT)
    save(fig, out, 'c13_native_solved', data, ['benchmark', 'setup', 'solved', 'tasks'])

    # 2. Tokens against plain, on each setup's paired tasks (log scale, dots)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4), sharex=True)
    data = []
    for ax, (bname, _) in zip(axes, BENCH):
        labels, ratios, texts = [], [], []
        for a in ARMS[1:]:
            pair = [k for k in by if k[0] == bname and a in by[k] and 'plain-full' in by[k]]
            ra = mean(float(by[k][a]['tokens_m']) for k in pair) / mean(float(by[k]['plain-full']['tokens_m']) for k in pair)
            labels.append(NAME[a]); ratios.append(ra); texts.append(f'{ra:.1f}x  ({len(pair)} tasks)')
            data.append([bname, NAME[a], round(ra, 2), len(pair)])
        y = list(range(len(labels)))[::-1]
        ax.axvline(1, color=COL['plain-full'], lw=2)
        ax.text(1.05, len(labels) - 0.45, 'plain = 1x', color=INK2, fontsize=11, va='bottom')
        ax.scatter(ratios, y, s=150, c=[COL[a] for a in ARMS[1:]], edgecolors='white', linewidths=2, zorder=3)
        for yy, v, t in zip(y, ratios, texts):
            ax.text(v * 1.18, yy, t, va='center', fontsize=12, color=INK)
        ax.set_xscale('log'); ax.set_xlim(0.8, 160)
        ax.set_xticks([1, 2, 5, 10, 20, 50]); ax.set_xticklabels(['1x', '2x', '5x', '10x', '20x', '50x'])
        ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=13, color=INK); ax.set_ylim(-0.6, len(labels) - 0.2)
        ax.tick_params(axis='y', length=0); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
        ax.set_title(bname, fontsize=13, loc='left', color=INK)
        ax.set_xlabel('mean tokens per run, against plain (log scale)')
    axes[1].set_yticklabels([])
    titles(fig, 'They used 2x to 45x the Claude tokens to get there',
           'Claude tokens per run against plain, on the tasks where both have a valid run. Codex tokens not counted.',
           FOOT + '\nEach dot has its own plain baseline: on gstack\'s 16 and 9 tasks plain used fewer tokens than on all 47 and 19.')
    save(fig, out, 'c13_native_tokens', data, ['benchmark', 'setup', 'tokens_vs_plain', 'tasks'])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
