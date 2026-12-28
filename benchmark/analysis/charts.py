#!/usr/bin/env python3
"""Publication charts from data/summary.json, data/runs_main.csv and data/routing.json (built by build_data.py, routing.py).

Usage: python3 -I charts.py <research_dir>
Writes charts/<name>.svg, charts/<name>.png (2000 px wide) and charts/data/<name>.csv (the numbers each chart shows).
Every chart: one takeaway as its title, sample sizes in the subtitle, estimated costs labelled as estimates, axes from zero
for bars. Colours: one fixed colour per configuration (validated categorical palette, light mode); every mark also
carries a text label, so colour is never the only cue.
"""
import csv, json, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ARMS = ['plain', 'plain-parallel', 'pstack', 'gstack', 'tstack-v4g', 'tstack-v4g-opus', 'tstack-v4j', 'tstack-v4k']
NAME = {'plain': 'Plain Claude Code', 'plain-parallel': 'Plain + parallel agents', 'pstack': 'pstack', 'gstack': 'gstack',
        'tstack-v4g': 'HippoStack v4g (Haiku lead)', 'tstack-v4g-opus': 'HippoStack v4g-opus',
        'tstack-v4j': 'HippoStack v4j (Haiku lead)', 'tstack-v4k': 'HippoStack v4k (Haiku lead)'}
SHORT = {'plain': 'Plain', 'plain-parallel': 'Plain+parallel', 'pstack': 'pstack', 'gstack': 'gstack', 'tstack-v4g': 'v4g',
         'tstack-v4g-opus': 'v4g-opus', 'tstack-v4j': 'v4j', 'tstack-v4k': 'v4k'}
COLOR = dict(zip(ARMS, ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17', '#6a4ce2', '#ec4647']))
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
SEQ = ['#cce3fd', '#9dc8f7', '#6aabf1', '#338ced', '#2370cd', '#1757ac', '#0e3d7e']
BENCH = {'swe': 'SWE-Bench Pro', 'rb': 'RoadmapBench'}

plt.rcParams['svg.hashsalt'] = 'hippostack'  # deterministic SVG ids (Dec 28)
plt.rcParams.update({'font.family': ['Helvetica Neue', 'Helvetica', 'Arial', 'DejaVu Sans'], 'font.size': 13,
                     'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'svg.fonttype': 'none', 'axes.spines.top': False, 'axes.spines.right': False})


def save(fig, out, name, rows, header):
    os.makedirs(f'{out}/charts/data', exist_ok=True)
    fig.savefig(f'{out}/charts/{name}.svg', bbox_inches='tight', metadata={'Date': None})
    fig.savefig(f'{out}/charts/{name}.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    with open(f'{out}/charts/data/{name}.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def titles(fig, title, sub, foot):
    fig.text(0.01, 1.04, title, fontsize=17, weight='bold', ha='left', va='bottom')
    fig.text(0.01, 1.0, sub, fontsize=12, color=INK2, ha='left', va='bottom')
    fig.text(0.01, -0.06, foot, fontsize=10, color=INK2, ha='left', va='top')


def hbars(ax, labels, vals, colors, texts, err=None, xmax=None):
    y = list(range(len(labels)))[::-1]
    ax.barh(y, vals, color=colors, height=0.62, edgecolor='white', linewidth=2)
    if err:
        lo = [v - e[0] for v, e in zip(vals, err)]
        hi = [e[1] - v for v, e in zip(vals, err)]
        ax.errorbar(vals, y, xerr=[lo, hi], fmt='none', ecolor=INK2, elinewidth=1.4, capsize=4)
    for yy, v, t, e in zip(y, vals, texts, err or [None] * len(vals)):
        x = (e[1] if e else v)
        ax.text(x + (xmax or max(vals)) * 0.015, yy, t, va='center', fontsize=12, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=13, color=INK)
    ax.set_xlim(0, xmax or max(vals) * 1.25)
    ax.xaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', length=0)


def main(out):
    S = json.load(open(f'{out}/data/summary.json'))['benchmarks']
    runs = list(csv.DictReader(open(f'{out}/data/runs_main.csv')))
    R = json.load(open(f'{out}/data/routing.json'))['cases']
    foot = 'Source: benchmark result rows (one run per task per configuration). Costs are estimates at API list prices from token counts; runs were paid by a flat subscription.'
    for key, bname in BENCH.items():
        B = S[bname]
        C = B['configs']
        labels = [NAME[a] for a in ARMS]
        cols = [COLOR[a] for a in ARMS]
        n = {a: C[a]['graded'] for a in ARMS}
        nmin = min(n.values())
        nsub = f'{bname} · {B["tasks_total"]} tasks · ' + (f'every configuration graded on all {B["tasks_total"]}' if nmin == B['tasks_total']
                                                           else f'some setups n={nmin}: reruns pending at time of writing')
        # 1. accuracy
        if key == 'rb':
            fig, axs = plt.subplots(1, 2, figsize=(14, 5.4), sharey=True)
            mr = [C[a]['mean_reward'] * 100 for a in ARMS]
            hbars(axs[0], labels, mr, cols, [f'{v:.0f}%  (n={n[a]})' for v, a in zip(mr, ARMS)], xmax=118)
            axs[0].set_xlabel('Mean share of hidden tests passed (preregistered primary measure)')
            sr = [C[a]['solve_rate'] * 100 for a in ARMS]
            ci = [tuple(100 * x for x in C[a]['solve_rate_95ci_wilson']) for a in ARMS]
            hbars(axs[1], labels, sr, cols, [f'{C[a]["solved"]}/{n[a]}' for a in ARMS], err=ci, xmax=118)
            axs[1].set_xlabel('Tasks fully solved, % (95% interval)')
            titles(fig, 'On RoadmapBench, no setup beats plain Claude Code on either measure',
                   nsub, foot + ' Paired tests vs plain, Holm-corrected: no difference is significant.')
            save(fig, out, f'c4_accuracy_{key}', [[a, C[a]['mean_reward'], C[a]['solved'], n[a], *C[a]['solve_rate_95ci_wilson']] for a in ARMS],
                 ['config', 'mean_reward', 'solved', 'graded', 'solve_rate_ci_low', 'solve_rate_ci_high'])
        else:
            fig, ax = plt.subplots(figsize=(10, 5.4))
            sr = [C[a]['solve_rate'] * 100 for a in ARMS]
            ci = [tuple(100 * x for x in C[a]['solve_rate_95ci_wilson']) for a in ARMS]
            hbars(ax, labels, sr, cols, [f'{C[a]["solved"]}/{n[a]}' for a in ARMS], err=ci, xmax=118)
            ax.set_xlabel('Tasks solved, % (95% interval)')
            titles(fig, 'On SWE-Bench Pro, plain Claude Code ties for the most solved; no setup beats it',
                   nsub, foot + ' Paired tests vs plain, Holm-corrected: no difference is significant.')
            save(fig, out, f'c4_accuracy_{key}', [[a, C[a]['solved'], n[a], *C[a]['solve_rate_95ci_wilson']] for a in ARMS],
                 ['config', 'solved', 'graded', 'ci_low', 'ci_high'])
        # 2. cost per solve
        fig, ax = plt.subplots(figsize=(10, 5.4))
        cps = [C[a]['est_cost_per_solve'] for a in ARMS]
        ci = [tuple(C[a]['est_cost_per_solve_95ci_bootstrap']) for a in ARMS]
        xmax = max(c[1] for c in ci) * 1.18
        hbars(ax, labels, cps, cols, [f'${v:.2f}' for v in cps], err=ci, xmax=xmax)
        ax.set_xlabel('Estimated cost per solved task, US$ (95% bootstrap interval over tasks)')
        cheapest = min(ARMS, key=lambda a: C[a]['est_cost_per_solve'])
        others = [a for a in ARMS if a != cheapest]
        second = 'plain' if cheapest != 'plain' else min(others, key=lambda a: C[a]['est_cost_per_solve'])
        ov = C[cheapest]['est_cost_per_solve_95ci_bootstrap'][1] >= C[second]['est_cost_per_solve_95ci_bootstrap'][0]
        titles(fig, f'Cost per solved task: {NAME[cheapest].split(" (")[0]} is cheapest' + (f' (interval overlaps {NAME[second].split(" (")[0]})' if ov else '') + f'; gstack costs {C["gstack"]["est_cost_per_solve"] / C["plain"]["est_cost_per_solve"]:.0f}x plain',
               nsub + ' · all attempts\' cost divided by tasks solved', foot)
        save(fig, out, f'c4_cost_per_solve_{key}', [[a, C[a]['est_cost_per_solve'], *C[a]['est_cost_per_solve_95ci_bootstrap'], C[a]['est_cost_per_run']] for a in ARMS],
             ['config', 'est_cost_per_solve_usd', 'ci_low', 'ci_high', 'est_cost_per_run_usd'])
        # 3. time
        fig, ax = plt.subplots(figsize=(10, 5.4))
        med = [C[a]['median_wall_min'] for a in ARMS]
        mn = [C[a]['mean_wall_min'] for a in ARMS]
        hbars(ax, labels, med, cols, [f'median {m:.0f} · mean {v:.0f}' for m, v in zip(med, mn)], xmax=max(mn) * 1.45)
        y = list(range(len(ARMS)))[::-1]
        ax.scatter(mn, y, marker='D', s=46, color=INK, zorder=3, label='mean')
        ax.legend(loc='lower right', frameon=False, fontsize=11)
        ax.set_xlabel('Minutes per run (bar = median, diamond = mean); cap ' + ('90' if key == 'swe' else '120') + ' min')
        titles(fig, f'Plain Claude Code is the fastest; gstack takes about {C["gstack"]["mean_wall_min"] / C["plain"]["mean_wall_min"]:.0f}x as long',
               nsub, 'Source: benchmark result rows. Wall-clock time of the agent session (setup and grading excluded). Several runs shared the machine at once.')
        save(fig, out, f'c4_time_{key}', [[a, C[a]['median_wall_min'], C[a]['mean_wall_min'], C[a]['timeouts_official']] for a in ARMS],
             ['config', 'median_min', 'mean_min', 'timeouts'])
        # 4. scatter cost vs accuracy
        fig, ax = plt.subplots(figsize=(10, 6))
        xmax = max(C[a]['est_cost_per_run'] for a in ARMS)
        groups = []  # points that sit on top of each other share one label
        for a in ARMS:
            x, yv = C[a]['est_cost_per_run'], (C[a]['mean_reward'] if key == 'rb' else C[a]['solve_rate']) * 100
            ax.scatter(x, yv, s=150, color=COLOR[a], edgecolor='white', linewidth=2, zorder=3)
            g = next((g for g in groups if abs(g['x'] - x) < 0.04 * xmax and abs(g['y'] - yv) < 0.8), None)
            if g: g['arms'].append(a)
            else: groups.append({'x': x, 'y': yv, 'arms': [a]})
        for g in groups:
            ax.annotate(', '.join(SHORT[a] for a in g['arms']), (g['x'], g['y']), xytext=(8, 6), textcoords='offset points', fontsize=12)
        ax.set_xlim(0, max(C[a]['est_cost_per_run'] for a in ARMS) * 1.15)
        lo = 60 if key == 'rb' else 80
        ax.set_ylim(lo, 100)
        ax.set_xlabel('Estimated cost per run, US$')
        ax.set_ylabel(('Mean share of hidden tests passed, %' if key == 'rb' else 'Tasks solved, %') + f' (axis starts at {lo}%)')
        ax.grid(True, color=GRID)
        ax.set_axisbelow(True)
        titles(fig, 'Spending more per run did not buy more correct work', nsub, foot)
        save(fig, out, f'c4_scatter_{key}', [[a, C[a]['est_cost_per_run'], C[a]['mean_reward'], C[a]['solve_rate']] for a in ARMS],
             ['config', 'est_cost_per_run_usd', 'mean_reward', 'solve_rate'])
        # 5. trade-off vs plain (paired)
        P = B['paired_vs_plain']
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.axhline(0, color=INK2, linewidth=1)
        ax.axvline(1, color=INK2, linewidth=1)
        import math
        pts = [(a, P[a]['cost_ratio_total'], P[a]['config_solved_plain_not'] - P[a]['plain_solved_config_not']) for a in ARMS[1:]]
        for a, x, yv in pts:
            ax.scatter(x, yv, s=150, color=COLOR[a], edgecolor='white', linewidth=2, zorder=3)
        # points that sit on top of each other share one label; a label goes left when another point at the same y is
        # close on its right, so labels never run into a neighbour
        groups = []
        for a, x, yv in sorted(pts, key=lambda t: t[1]):
            g = next((g for g in groups if g['y'] == yv and abs(math.log2(x) - math.log2(g['x'])) < 0.15), None)
            if g: g['arms'].append(a)
            else: groups.append({'x': x, 'y': yv, 'arms': [a]})
        for g in groups:
            right = [h for h in groups if h is not g and h['y'] == g['y'] and 0 < math.log2(h['x']) - math.log2(g['x']) < 1.0]
            lab = ', '.join(f'{SHORT[a]} (+{P[a]["config_solved_plain_not"]}/-{P[a]["plain_solved_config_not"]})' for a in g['arms'])
            dy = 10 if g['y'] == 0 else 0  # keep a label on the zero line off the line
            ax.annotate(lab, (g['x'], g['y']), xytext=(-12 if right else 12, dy), textcoords='offset points', fontsize=12,
                        ha='right' if right else 'left', va='bottom' if dy else 'center')
        ax.set_xscale('log', base=2)
        ax.set_xticks([0.5, 1, 2, 4, 8])
        ax.set_xticklabels(['half', 'same', '2x', '4x', '8x'])
        ax.set_xlim(0.35, 12)
        ax.set_ylim(-8, 3)
        ax.text(0.37, 2.3, 'cheaper and better than plain', fontsize=11, color=INK2)
        ax.text(1.05, -7.6, 'dearer and worse than plain', fontsize=11, color=INK2)
        ax.set_xlabel('Estimated total cost relative to plain Claude Code (same tasks)')
        ax.set_ylabel('Tasks solved minus plain\'s (same tasks)')
        ax.grid(True, color=GRID)
        ax.set_axisbelow(True)
        titles(fig, 'Nothing landed in the "cheaper and better than plain" corner', nsub + ' · labels: tasks only this setup solved / only plain solved',
               foot)
        save(fig, out, f'c4_tradeoff_{key}', [[a, P[a]['cost_ratio_total'], P[a]['config_solved_plain_not'], P[a]['plain_solved_config_not'], P[a]['exact_mcnemar_p'], P[a]['exact_mcnemar_p_holm']] for a in ARMS[1:]],
             ['config', 'cost_ratio_vs_plain', 'solved_plain_not', 'plain_solved_not', 'mcnemar_p', 'mcnemar_p_holm'])
        # Ch5 heatmap
        X = [r for r in runs if r['benchmark'] == bname]
        tasks = sorted({r['task'] for r in X})
        val = {(r['task'], r['config']): (float(r['reward']) if r['graded'] == 'True' else None) for r in X}
        if key == 'swe':
            tasks = [t for t in tasks if not all(val.get((t, a)) == 1 for a in ARMS)]
        cmap = LinearSegmentedColormap.from_list('seq', ['#f3f3f3'] + SEQ)
        fig, ax = plt.subplots(figsize=(11, 0.42 * len(tasks) + 1.8))
        for i, t in enumerate(tasks):
            for j, a in enumerate(ARMS):
                v = val.get((t, a))
                ax.add_patch(plt.Rectangle((j, len(tasks) - 1 - i), 0.94, 0.88, color='#ffffff' if v is None else cmap(v), ec=GRID if v is None else 'none'))
                txt = 'pending' if v is None else ('✓' if v >= 1 else ('0' if v == 0 else f'{v:.2f}'))
                ax.text(j + 0.47, len(tasks) - 1 - i + 0.44, txt, ha='center', va='center', fontsize=10.5,
                        color='white' if (v is not None and v >= 0.6) else INK)
        ax.set_xlim(0, len(ARMS))
        ax.set_ylim(0, len(tasks))
        ax.set_xticks([j + 0.47 for j in range(len(ARMS))])
        ax.set_xticklabels([SHORT[a] for a in ARMS], rotation=0, fontsize=12)
        ax.xaxis.tick_top()
        ax.set_yticks([len(tasks) - 1 - i + 0.44 for i in range(len(tasks))])
        ax.set_yticklabels(tasks, fontsize=11)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        sub = (f'{bname} · the {len(tasks)} of {B["tasks_total"]} tasks where at least one setup failed (the other {B["tasks_total"] - len(tasks)} were solved by all)' if key == 'swe'
               else f'{bname} · all {len(tasks)} tasks · cell = share of hidden tests passed (✓ = all)')
        titles(fig, 'Task by task: plain Claude Code misses almost nothing the others get' if key == 'swe' else 'Task by task: one task (dsl-2.1.0) went against plain, and its grading is disputed',
               sub, 'Source: benchmark grades. Official scores; diagnostic regrades are shown separately.')
        save(fig, out, f'c5_heatmap_{key}', [[t] + [val.get((t, a)) for a in ARMS] for t in tasks], ['task'] + ARMS)
        # Ch5 pairwise
        M = B['overlap']['pairwise_row_solved_col_not']
        fig, ax = plt.subplots(figsize=(9.5, 7.5))
        mx = max(M[x][y] for x in ARMS for y in ARMS)
        for i, x in enumerate(ARMS):
            for j, y in enumerate(ARMS):
                v = M[x][y]
                c = '#ffffff' if x == y else cmap(0.15 + 0.85 * v / max(1, mx))
                ax.add_patch(plt.Rectangle((j, 7 - i), 0.94, 0.9, color=c, ec=GRID if x == y else 'none'))
                ax.text(j + 0.47, 7 - i + 0.45, '–' if x == y else str(v), ha='center', va='center', fontsize=13,
                        color='white' if (x != y and v / max(1, mx) > 0.5) else INK)
        ax.set_xlim(0, 8)
        ax.set_ylim(0, 8)
        ax.set_xticks([j + 0.47 for j in range(8)])
        ax.set_xticklabels([SHORT[a] for a in ARMS], fontsize=11.5)
        ax.xaxis.tick_top()
        ax.set_yticks([7 - i + 0.45 for i in range(8)])
        ax.set_yticklabels([SHORT[a] for a in ARMS], fontsize=11.5)
        ax.tick_params(length=0)
        for s in ax.spines.values():
            s.set_visible(False)
        titles(fig, 'The "Plain" column is almost all zeros: others rarely solve what plain misses',
               f'{bname} · cell = tasks the ROW setup solved that the COLUMN setup did not (tasks graded for both)', 'Source: benchmark grades (official).')
        save(fig, out, f'c5_pairwise_{key}', [[x] + [M[x][y] for y in ARMS] for x in ARMS], ['row_solved_col_not'] + ARMS)
        # Ch9 outcome distribution (RoadmapBench only)
        if key == 'rb':
            cats = [('Fully solved (100%)', lambda v: v >= 1, SEQ[6]), ('Near miss (75% to <100%)', lambda v: .75 <= v < 1, SEQ[4]),
                    ('Partial (>0% to <75%)', lambda v: 0 < v < .75, SEQ[2]), ('Zero (0%)', lambda v: v == 0, '#d0d0d0')]
            fig, ax = plt.subplots(figsize=(11, 5.6))
            yy = list(range(8))[::-1]
            rows9 = []
            for a, yv in zip(ARMS, yy):
                vs = [val[(t, a)] for t in tasks if val.get((t, a)) is not None]
                left = 0
                counts = []
                for lab, f, c in cats:
                    k = sum(1 for v in vs if f(v))
                    counts.append(k)
                    if k:
                        ax.barh(yv, k, left=left, color=c, height=0.62, edgecolor='white', linewidth=2)
                        ax.text(left + k / 2, yv, str(k), ha='center', va='center', fontsize=12, color='white' if c in (SEQ[6], SEQ[4]) else INK)
                    left += k
                ax.text(left + 0.2, yv, f'n={len(vs)}', va='center', fontsize=11, color=INK2)
                rows9.append([a] + counts + [len(vs)])
            ax.set_yticks(yy)
            ax.set_yticklabels([NAME[a] for a in ARMS], fontsize=13)
            ax.set_xlim(0, 21.5)
            ax.set_xticks(range(0, 21, 2))
            ax.set_xlabel('Tasks')
            ax.tick_params(axis='y', length=0)
            handles = [plt.Rectangle((0, 0), 1, 1, color=c) for _, _, c in cats]
            ax.legend(handles, [l for l, _, _ in cats], ncol=4, loc='upper center', bbox_to_anchor=(0.5, -0.12), frameon=False, fontsize=11)
            titles(fig, 'gstack has the most near misses; v4g and v4j (Haiku or Sonnet writing the code) leave the most half-done',
                   'RoadmapBench · share of hidden tests passed per task. A share of tests is not a share of the work: tests differ in size.',
                   'Source: benchmark grades (official). plr-1.0.0 cannot be passed by any patch (environment defect), so every setup has at least one Zero.')
            save(fig, out, 'c9_outcomes_rb', rows9, ['config', 'fully_solved', 'near_miss', 'partial', 'zero', 'graded'])
    # Ch5 coverage
    fig, ax = plt.subplots(figsize=(10, 4.6))
    rowsc = []
    labs, vals, txt = [], [], []
    for key, bname in BENCH.items():
        B = S[bname]
        # matched tasks: only tasks with a graded plain run (so a pending plain run cannot look like a gain)
        X = [r for r in runs if r['benchmark'] == bname and r['graded'] == 'True']
        pt = {r['task'] for r in X if r['config'] == 'plain'}
        plain = sum(1 for r in X if r['config'] == 'plain' and r['solved'] == '1')
        anyk = len({r['task'] for r in X if r['task'] in pt and r['solved'] == '1'})
        tot = len(pt)
        for lab, v in ((f'{bname}: plain alone', plain), (f'{bname}: all 8 combined (perfect picker)', anyk)):
            labs.append(lab)
            vals.append(100 * v / tot)
            txt.append(f'{v}/{tot}')
            rowsc.append([bname, lab, v, tot])
    yy = list(range(len(labs)))[::-1]
    ax.barh(yy, vals, color=[SEQ[5], SEQ[2], SEQ[5], SEQ[2]], height=0.6, edgecolor='white', linewidth=2)
    for y, v, t in zip(yy, vals, txt):
        ax.text(v + 1, y, t, va='center', fontsize=12)
    ax.set_yticks(yy)
    ax.set_yticklabels(labs, fontsize=12.5)
    ax.set_xlim(0, 112)
    ax.set_xlabel('Tasks solved, %')
    ax.tick_params(axis='y', length=0)
    gains = {b: v for b, v in zip(BENCH.values(), [rowsc[1][2] - rowsc[0][2], rowsc[3][2] - rowsc[2][2]])}
    titles(fig, f'A perfect task picker over all 8 setups adds {gains["SWE-Bench Pro"]} task(s) on SWE-Bench Pro and {gains["RoadmapBench"]} on RoadmapBench (dsl-2.1.0, disputed)',
           'Upper bound: for every task, assume we knew in advance which setup would solve it. Only tasks with a graded plain run.', 'Source: benchmark grades (official).')
    save(fig, out, 'c5_coverage', rowsc, ['benchmark', 'what', 'solved', 'tasks'])
    # Ch10 routing
    for cheap in ('tstack-v4g',):
        rowsr = []
        fig, axs = plt.subplots(1, 3, figsize=(15, 5.2), sharey=True)
        strategies = [('Plain alone', None), ('Perfect signal (sees hidden tests)', 'oracle'), ('Escalate on time cap', 'cap'),
                      ('Cap or report admits gaps', 'cap_or_gaps'), ('Never escalate', 'never')]
        for bi, (case, title) in enumerate(((f'RoadmapBench | start {cheap} -> plain | all tasks', 'RoadmapBench'),)):
            c = R[case]
            labsr = [s for s, _ in strategies]
            solved = [c['plain_alone']['solved'] if k is None else c[k]['solved'] for _, k in strategies]
            cost = [c['plain_alone']['cost'] if k is None else c[k]['cost'] for _, k in strategies]
            mins = [c['plain_alone']['min_per_task'] if k is None else c[k]['min_per_task_serial'] for _, k in strategies]
            colr = [COLOR['plain']] + [COLOR[cheap]] * 4
            hbars(axs[0], labsr, solved, colr, [f'{v}/{c["tasks"]}' for v in solved], xmax=c['tasks'] * 1.3)
            axs[0].set_xlabel('Tasks solved')
            hbars(axs[1], labsr, cost, colr, [f'${v:.0f}' for v in cost], xmax=max(cost) * 1.3)
            axs[1].set_xlabel('Estimated total cost, US$')
            hbars(axs[2], labsr, mins, colr, [f'{v:.0f} min' for v in mins], xmax=max(mins) * 1.35)
            axs[2].set_xlabel('Minutes per task (serial)')
            for s, a, b, d in zip(labsr, solved, cost, mins):
                rowsr.append([title, s, a, c['tasks'], b, d])
        pa, orc = c['plain_alone'], c['oracle']
        lose = sorted(pa['solved'] - c[k]['solved'] for k in ('cap', 'cap_or_gaps'))
        nd = R[f'RoadmapBench | start {cheap} -> plain | without dsl-2.1.0']
        nd_pct = 100 * (nd['oracle']['cost'] / nd['plain_alone']['cost'] - 1)
        titles(fig, f'Cheap first, plain if needed: a perfect signal adds {orc["solved"] - pa["solved"]} task for '
                    f'{"less" if orc["cost"] < pa["cost"] else "more"} money and more time; real signals lose {lose[0]} to {lose[1]}',
               f'RoadmapBench · start with HippoStack v4g (Haiku lead), rerun with plain Claude Code when the signal fires · {c["tasks"]} tasks graded for both',
               f'Simulated from recorded runs (exploratory, not preregistered). Without the disputed dsl-2.1.0 task the perfect signal solves '
               f'{nd["oracle"]["solved"]}/{nd["tasks"]}, ' + ('the same as' if nd['oracle']['solved'] == nd['plain_alone']['solved'] else 'against')
               + f' plain alone ({nd["plain_alone"]["solved"]}/{nd["tasks"]}), for {abs(nd_pct):.0f}% {"more" if nd_pct >= 0 else "less"}.')
        save(fig, out, 'c10_routing_rb', rowsr, ['benchmark', 'strategy', 'solved', 'tasks', 'est_cost_usd', 'min_per_task'])
    # Ch10 confusion matrices
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
    rowsm = []
    for ax, (case, sig, title) in zip(axs, ((f'RoadmapBench | start tstack-v4g -> plain | all tasks', 'cap', 'RoadmapBench, signal: time cap'),
                                           (f'RoadmapBench | start tstack-v4g -> plain | all tasks', 'cap_or_gaps', 'RoadmapBench, signal: cap or admits gaps'),
                                           (f'SWE-Bench Pro | start tstack-v4g -> plain | all tasks', 'cap_or_gaps', 'SWE-Bench Pro, signal: cap or admits gaps'))):
        x = R[case][sig]
        grid = [[x['true_pos'], x['false_neg']], [x['false_pos'], x['true_neg']]]
        labs2 = [['failed,\nescalated', 'failed,\nNOT escalated'], ['solved,\nescalated anyway', 'solved,\nnot escalated']]
        for i in range(2):
            for j in range(2):
                good = (i == j)
                ax.add_patch(plt.Rectangle((j, 1 - i), 0.96, 0.94, color=SEQ[1] if good else '#f3d6d6'))
                ax.text(j + 0.48, 1 - i + 0.55, str(grid[i][j]), ha='center', va='center', fontsize=22, weight='bold')
                ax.text(j + 0.48, 1 - i + 0.2, labs2[i][j], ha='center', va='center', fontsize=10.5, color=INK2, linespacing=1.1)
        ax.set_xlim(0, 2)
        ax.set_ylim(0, 2)
        ax.axis('off')
        ax.set_title(title, fontsize=12.5, loc='left')
        rowsm.append([title, x['true_pos'], x['false_neg'], x['false_pos'], x['true_neg'], x['precision'], x['recall']])
    titles(fig, 'Most failures never asked for help; on SWE-Bench Pro every escalation was for finished work',
           'Cheap run = HippoStack v4g (Haiku lead). Rows: did the cheap run actually pass the hidden tests? Columns: did the signal escalate?',
           '"Admits gaps" = the final report matches a phrase list (see analysis/routing.py). Exploratory analysis of recorded runs.')
    save(fig, out, 'c10_confusion', rowsm, ['case', 'failed_escalated', 'failed_missed', 'solved_escalated', 'solved_not_escalated', 'precision', 'recall'])
    print('charts written to', f'{out}/charts')


if __name__ == '__main__':
    main(sys.argv[1])
