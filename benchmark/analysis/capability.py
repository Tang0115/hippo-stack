#!/usr/bin/env python3
"""Chapter 12 (exploratory, not preregistered): does adding a skill pack help less as the model gets stronger, and more
as tasks get bigger?

Usage: python3 -I capability.py <research_dir>
Reads  data/runs_main.csv (Opus arms), data/runs_small.csv (Haiku/Sonnet arms and Opus pstack-cc),
       data/task_complexity.csv (gold-patch size etc.; counts only).
Writes data/capability_configs.csv     one row per benchmark x model x configuration (section 2 table)
       data/capability_summary.json    pooled rates, interaction contrasts, complexity analysis
       derived/capability_tables.md    the tables as Markdown (pasted into FINAL_REPORT.md Chapter 12 at the final pass)
       charts/c12_*.{svg,png} + charts/data/c12_*.csv
Definitions
- Same model: Opus 5.6 = plain, tstack (v4g pinned to Opus, arm tstack-v4g-opus), pstack-cc, gstack, plus pstack
  (Cursor source tree) and plain-parallel; Haiku 5.5 / Sonnet 5.6 = the *-haiku / *-sonnet arms (every role pinned).
  tstack v4g/v4j/v4k (real-model mixes) have no same-model plain: shown against plain Opus as "mixed", outside pools.
- Cross-model packs (the same pack at all three models): tstack (v4g), pstack-cc, gstack. Pools use only these.
- solved = reward >= 1. Rescued = plain (same model) unsolved, pack solved; broken = plain solved, pack unsolved.
  Conditional rescue rate = rescued / pairs where plain failed; conditional break rate = broken / pairs where plain solved.
- Runs with a model-pin violation are dropped (primary view).
- Uncertainty: task-cluster bootstrap (seed 20261226, 4000 resamples of tasks; all setups and models of a resampled task
  move together, which accounts for the same task appearing in many comparisons). Exact McNemar per pack x model.
- Costs are estimated API-equivalent costs (token counts at API list prices); times and rewards are measured.
"""
import csv, json, math, os, random, sys
from collections import defaultdict
from statistics import mean, median

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
from scipy import stats as st

SEED, NBOOT = 20261226, 4000
BENCHES = ['SWE-Bench Pro', 'RoadmapBench']
MODELS = ['haiku', 'sonnet', 'opus']
MNAME = {'haiku': 'Haiku 5.5', 'sonnet': 'Sonnet 5.6', 'opus': 'Opus 5.6', 'mixed': 'mixed models'}
PACKS = ['tstack', 'pstack-cc', 'gstack']
FAM = ['plain', 'tstack', 'pstack-cc', 'gstack', 'pstack-cursor', 'plain-parallel', 'tstack-v4g', 'tstack-v4j', 'tstack-v4k']
FNAME = {'plain': 'Plain Claude Code', 'tstack': 'HippoStack (tstack v4g)', 'pstack-cc': 'pstack (Claude Code build)',
         'gstack': 'gstack', 'pstack-cursor': 'pstack (Cursor source tree)', 'plain-parallel': 'Plain + parallel agents',
         'tstack-v4g': 'HippoStack v4g (mixed models)', 'tstack-v4j': 'HippoStack v4j (mixed models)',
         'tstack-v4k': 'HippoStack v4k (mixed models)'}
COLOR = {'plain': '#257de0', 'tstack': '#008a17', 'pstack-cc': '#00b894', 'gstack': '#f2a600'}
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
MAIN_MAP = {'plain': ('opus', 'plain'), 'tstack-v4g-opus': ('opus', 'tstack'), 'pstack': ('opus', 'pstack-cursor'),
            'gstack': ('opus', 'gstack'), 'plain-parallel': ('opus', 'plain-parallel'),
            'tstack-v4g': ('mixed', 'tstack-v4g'), 'tstack-v4j': ('mixed', 'tstack-v4j'), 'tstack-v4k': ('mixed', 'tstack-v4k')}
FOOT = ('One run per task per setup. Costs are estimated API-equivalent costs (token counts at API list prices). '
        'Exploratory analysis, not preregistered.')
plt.rcParams['svg.hashsalt'] = 'hippostack'  # deterministic SVG ids (Dec 28)
plt.rcParams.update({'font.family': ['Helvetica Neue', 'Helvetica', 'Arial', 'DejaVu Sans'], 'font.size': 13,
                     'axes.edgecolor': GRID, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2,
                     'text.color': INK, 'svg.fonttype': 'none', 'axes.spines.top': False, 'axes.spines.right': False})


def f(x):
    return float(x) if x not in ('', None) else None


def load(out):
    R = {}  # (bench, task, model, family) -> dict
    for r in csv.DictReader(open(f'{out}/data/runs_main.csv')):
        if r['graded'] != 'True' or r['config'] not in MAIN_MAP:
            continue
        m, fam = MAIN_MAP[r['config']]
        R[(r['benchmark'], r['task'], m, fam)] = dict(reward=float(r['reward']), cost=f(r['est_cost_usd']),
                                                      wall=f(r['wall_min']))
    pins = []
    for r in csv.DictReader(open(f'{out}/data/runs_small.csv')):
        if r['pin_violation'] == '1':
            pins.append((r['benchmark'], r['task'], r['config']))
            continue
        R[(r['benchmark'], r['task'], r['model'], r['family'])] = dict(reward=float(r['reward']), cost=f(r['est_cost_usd']),
                                                                         wall=f(r['wall_min']))
    cx = {(r['benchmark'], r['task']): {k: int(r[k]) for k in ('gold_lines_changed', 'gold_files', 'test_files',
                                                                 'instruction_words') if r[k] != ''}
          for r in csv.DictReader(open(f'{out}/data/task_complexity.csv'))}
    return R, pins, cx


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 4), round(c + h, 4))


def mcnemar(b, c):
    n = b + c
    return 1.0 if n == 0 else min(1.0, 2 * st.binom.cdf(min(b, c), n, 0.5))


def boot(tasks, stat, rng):
    """Task-cluster bootstrap: resample tasks with replacement; stat(list_of_tasks) -> value or None."""
    vals = []
    for _ in range(NBOOT):
        s = [rng.choice(tasks) for _ in tasks]
        v = stat(s)
        if v is not None:
            vals.append(v)
    if len(vals) < NBOOT * 0.5:
        return (None, None)
    vals.sort()
    return (round(vals[int(0.025 * len(vals))], 4), round(vals[int(0.975 * len(vals)) - 1], 4))


def solved(x):
    return 1 if x['reward'] >= 1 else 0


def pairs_for(R, b, m, fam):
    base = 'plain'
    return sorted(t for (bb, t, mm, ff) in R if bb == b and mm == m and ff == fam and (b, t, 'opus' if m == 'mixed' else m, base) in R)


def config_table(R, rng):
    rows = []
    for b in BENCHES:
        for m in MODELS + ['mixed']:
            for fam in FAM:
                runs = [(t, v) for (bb, t, mm, ff), v in R.items() if bb == b and mm == m and ff == fam]
                if not runs:
                    continue
                n = len(runs); k = sum(solved(v) for _, v in runs)
                costs = [v['cost'] for _, v in runs if v['cost'] is not None]
                row = dict(benchmark=b, model=MNAME[m], family=fam, setup=FNAME[fam], graded=n, solved=k,
                           accuracy=round(k / n, 4), accuracy_ci95=wilson(k, n),
                           mean_reward=round(mean(v['reward'] for _, v in runs), 4),
                           est_cost_per_solve=round(sum(costs) / k, 3) if k and len(costs) == n else None,
                           mean_wall_min=round(mean(v['wall'] for _, v in runs if v['wall'] is not None), 1))
                if fam != 'plain':
                    pm = 'opus' if m == 'mixed' else m
                    ts = pairs_for(R, b, m, fam)
                    P = {t: solved(R[(b, t, pm, 'plain')]) for t in ts}; C = {t: solved(R[(b, t, m, fam)]) for t in ts}
                    resc = [t for t in ts if C[t] and not P[t]]; brk = [t for t in ts if P[t] and not C[t]]
                    pf = sum(1 - P[t] for t in ts); ps = sum(P[t] for t in ts)
                    dr = lambda s: mean(R[(b, t, m, fam)]['reward'] - R[(b, t, pm, 'plain')]['reward'] for t in s)
                    row.update(vs=f'plain ({MNAME[pm]})', paired_tasks=len(ts), plain_solved_on_pairs=ps,
                               rescued=len(resc), broken=len(brk), net=len(resc) - len(brk),
                               rescue_rate_if_plain_failed=round(len(resc) / pf, 4) if pf else None, plain_failed=pf,
                               break_rate_if_plain_solved=round(len(brk) / ps, 4) if ps else None,
                               mcnemar_p_exact=round(mcnemar(len(resc), len(brk)), 4),
                               mean_reward_diff=round(dr(ts), 4) if ts else None,
                               mean_reward_diff_ci95=boot(ts, dr, rng) if len(ts) > 2 else (None, None),
                               rescued_tasks=' '.join(resc), broken_tasks=' '.join(brk))
                rows.append(row)
    return rows


def comparisons(R, b, m, packs):
    """Setup-task comparisons for model m on benchmark b: list of (task, pack, plain_solved, pack_solved, d_reward)."""
    out = []
    for fam in packs:
        for t in pairs_for(R, b, m, fam):
            p, c = R[(b, t, m, 'plain')], R[(b, t, m, fam)]
            out.append((t, fam, solved(p), solved(c), c['reward'] - p['reward']))
    return out


def rates(cs):
    pf = [c for c in cs if not c[2]]; ps = [c for c in cs if c[2]]
    return dict(comparisons=len(cs), unique_tasks=len({c[0] for c in cs}), plain_failed=len(pf), plain_solved=len(ps),
                rescued=sum(c[3] for c in pf), broken=sum(1 - c[3] for c in ps),
                net=sum(c[3] for c in pf) - sum(1 - c[3] for c in ps),
                rescue_rate=round(sum(c[3] for c in pf) / len(pf), 4) if pf else None,
                break_rate=round(sum(1 - c[3] for c in ps) / len(ps), 4) if ps else None,
                mean_solved_diff=round(mean(c[3] - c[2] for c in cs), 4) if cs else None,
                mean_reward_diff=round(mean(c[4] for c in cs), 4) if cs else None)


def cluster_ci(cs, key, rng):
    by = defaultdict(list)
    for c in cs:
        by[c[0]].append(c)
    tasks = sorted(by)

    def stat(s):
        sub = [c for t in s for c in by[t]]
        return rates(sub)[key] if sub else None
    return boot(tasks, stat, rng) if len(tasks) > 2 else (None, None)


def pooled(R, rng):
    res = []
    for b in BENCHES:
        for m in MODELS:
            cs = comparisons(R, b, m, PACKS)
            if not cs:
                continue
            r = rates(cs)
            for key in ('rescue_rate', 'break_rate', 'mean_solved_diff', 'mean_reward_diff'):
                r[key + '_ci95'] = cluster_ci(cs, key, rng)
            r.update(benchmark=b, model=MNAME[m], packs=PACKS)
            res.append(r)
    return res


def interaction(R, rng):
    """Matched tasks: plain and pack graded at all three models. Effect = mean(pack - plain) per model; contrasts vs Opus."""
    res = []
    for b in BENCHES:
        for packs in [[p] for p in PACKS] + [PACKS]:
            tasks = sorted({t for (bb, t, mm, ff) in R if bb == b} )
            ok = [t for t in tasks if all((b, t, m, 'plain') in R and all((b, t, m, p) in R for p in packs) for m in MODELS)]
            if len(ok) < 3:
                res.append(dict(benchmark=b, packs=packs, matched_tasks=len(ok), note='too few matched tasks'))
                continue

            def eff(s, m, y):
                return mean((solved(R[(b, t, m, p)]) - solved(R[(b, t, m, 'plain')])) if y == 'solved'
                            else (R[(b, t, m, p)]['reward'] - R[(b, t, m, 'plain')]['reward']) for t in s for p in packs)
            row = dict(benchmark=b, packs=packs, matched_tasks=len(ok))
            for y in ('solved', 'reward'):
                for m in MODELS:
                    row[f'effect_{y}_{m}'] = round(eff(ok, m, y), 4)
                    row[f'effect_{y}_{m}_ci95'] = boot(ok, lambda s, m=m, y=y: eff(s, m, y), rng)
                for m in ('haiku', 'sonnet'):
                    fn = lambda s, m=m, y=y: eff(s, m, y) - eff(s, 'opus', y)
                    row[f'interaction_{y}_{m}_minus_opus'] = round(fn(ok), 4)
                    row[f'interaction_{y}_{m}_minus_opus_ci95'] = boot(ok, fn, rng)
                row[f'plain_{y}_by_model'] = {m: round(mean(solved(R[(b, t, m, 'plain')]) if y == 'solved'
                                                            else R[(b, t, m, 'plain')]['reward'] for t in ok), 4) for m in MODELS}
            res.append(row)
    return res


def complexity(R, cx, rng):
    res = {'halves': [], 'spearman': []}
    for b in BENCHES:
        allt = sorted({t for (bb, t, mm, ff) in R if bb == b and mm == 'opus' and ff == 'plain' and (b, t) in cx})  # the benchmark's task set
        for ind in ('gold_lines_changed', 'gold_files', 'test_files', 'instruction_words'):
            vals = [cx[(b, t)][ind] for t in allt if ind in cx[(b, t)]]
            if not vals:
                continue
            med = median(vals)
            for m in MODELS + ['mixed']:
                packs = PACKS if m != 'mixed' else ['tstack-v4g', 'tstack-v4j', 'tstack-v4k']
                if m == 'mixed':
                    cs = [(t, p, solved(R[(b, t, 'opus', 'plain')]), solved(R[(b, t, 'mixed', p)]),
                           R[(b, t, 'mixed', p)]['reward'] - R[(b, t, 'opus', 'plain')]['reward'])
                          for p in packs for t in pairs_for(R, b, 'mixed', p)]
                else:
                    cs = comparisons(R, b, m, packs)
                cs = [c for c in cs if (b, c[0]) in cx and ind in cx[(b, c[0])]]
                if not cs:
                    continue
                if ind == 'gold_lines_changed':
                    for half, sel in (('smaller', lambda t: cx[(b, t)][ind] <= med), ('larger', lambda t: cx[(b, t)][ind] > med)):
                        sub = [c for c in cs if sel(c[0])]
                        r = rates(sub); r.update(benchmark=b, model=MNAME[m], indicator=ind, half=half, median=med)
                        r['break_rate_ci95'] = cluster_ci(sub, 'break_rate', rng) if sub else (None, None)
                        res['halves'].append(r)
                by = defaultdict(list)
                for c in cs:
                    by[c[0]].append(c[3] - c[2])
                ts = sorted(by)
                if len(ts) >= 5:
                    x = [cx[(b, t)][ind] for t in ts]; y = [mean(by[t]) for t in ts]
                    rho = st.spearmanr(x, y).statistic if len(set(x)) > 1 and len(set(y)) > 1 else None

                    def stat(s):
                        xs = [cx[(b, t)][ind] for t in s]; ys = [mean(by[t]) for t in s]
                        if len(set(xs)) < 2 or len(set(ys)) < 2:
                            return None
                        return st.spearmanr(xs, ys).statistic
                    res['spearman'].append(dict(benchmark=b, model=MNAME[m], indicator=ind, tasks=len(ts),
                                                rho=None if rho is None or rho != rho else round(rho, 3), rho_ci95=boot(ts, stat, rng)))
    # across benchmarks: per-task size indicator correlations (how well the proxies agree)
    res['indicator_agreement'] = []
    for b in BENCHES:
        allt = sorted({t for (bb, t, mm, ff) in R if bb == b and mm == 'opus' and ff == 'plain' and (b, t) in cx})
        for a_, b_ in (('gold_lines_changed', 'gold_files'), ('gold_lines_changed', 'test_files'),
                       ('gold_lines_changed', 'instruction_words')):
            xs = [cx[(b, t)][a_] for t in allt if b_ in cx[(b, t)]]; ys = [cx[(b, t)][b_] for t in allt if b_ in cx[(b, t)]]
            rho = st.spearmanr(xs, ys).statistic if len(set(xs)) > 1 and len(set(ys)) > 1 else None
            res['indicator_agreement'].append(dict(benchmark=b, a=a_, b=b_, tasks=len(xs),
                                                   rho=None if rho is None or rho != rho else round(rho, 3)))
    return res


# ---------- charts ----------
def save(fig, out, name, rows, header):
    os.makedirs(f'{out}/charts/data', exist_ok=True)
    fig.savefig(f'{out}/charts/{name}.svg', bbox_inches='tight', metadata={'Date': None})
    fig.savefig(f'{out}/charts/{name}.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    with open(f'{out}/charts/data/{name}.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)


def titles(fig, title, sub, foot, y=1.0):
    fig.text(0.01, y + 0.05, title, fontsize=17, weight='bold', ha='left', va='bottom')
    fig.text(0.01, y + 0.005, sub, fontsize=12, color=INK2, ha='left', va='bottom')
    fig.text(0.01, -0.07, foot, fontsize=10, color=INK2, ha='left', va='top', wrap=True)


def charts(out, cfg, pool, halves, status):
    C = {(r['benchmark'], r['model'], r['family']): r for r in cfg}
    fams = ['plain'] + PACKS
    # 1. accuracy by model and pack
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.6), sharey=True)
    rows = []
    for ax, b in zip(axs, BENCHES):
        w = 0.2
        for j, fam in enumerate(fams):
            for i, m in enumerate(MODELS):
                r = C.get((b, MNAME[m], fam))
                if not r:
                    continue
                x = i + (j - 1.5) * w; v = r['accuracy'] * 100; lo, hi = (100 * c for c in r['accuracy_ci95'])
                ax.bar(x, v, width=w * 0.92, color=COLOR[fam], edgecolor='white', linewidth=2, label=FNAME[fam] if i == 0 else None)
                ax.errorbar(x, v, yerr=[[v - lo], [hi - v]], fmt='none', ecolor=INK2, elinewidth=1.1, capsize=3)
                ax.text(x, hi + 2, f"{r['solved']}/{r['graded']}", ha='center', fontsize=9, color=INK, rotation=90, va='bottom')
                rows.append([b, MNAME[m], fam, r['solved'], r['graded'], r['accuracy'], *r['accuracy_ci95']])
        ax.set_xticks(range(3)); ax.set_xticklabels([MNAME[m] for m in MODELS], fontsize=13, color=INK)
        ax.set_ylim(0, 135); ax.set_yticks(range(0, 101, 25)); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
        ax.set_title(b, fontsize=14, loc='left', color=INK); ax.tick_params(axis='x', length=0)
    axs[0].set_ylabel('Tasks fully solved, % (95% interval)')
    axs[0].legend(frameon=False, fontsize=11, loc='upper left', ncol=2)
    titles(fig, 'Solve rate by model and skill pack', f'Bars: share of tasks solved; label: solved/graded. {status}',
           FOOT + ' Model-pin violations excluded.')
    save(fig, out, 'c12_accuracy_by_model', rows, ['benchmark', 'model', 'setup', 'solved', 'graded', 'accuracy', 'ci_low', 'ci_high'])

    # 2. change vs plain (mean solved difference, percentage points), per pack + pooled, grouped by model
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.6), sharey=True)
    rows = []
    P = {(p['benchmark'], p['model']): p for p in pool}
    for ax, b in zip(axs, BENCHES):
        for i, m in enumerate(MODELS):
            for j, fam in enumerate(PACKS + ['pooled']):
                if fam == 'pooled':
                    p = P.get((b, MNAME[m]))
                    if not p:
                        continue
                    v = 100 * p['mean_solved_diff']; ci = p['mean_solved_diff_ci95']; col = INK; n = p['comparisons']
                else:
                    r = C.get((b, MNAME[m], fam))
                    if not r or not r.get('paired_tasks'):
                        continue
                    v = 100 * r['net'] / r['paired_tasks']; ci = (None, None); col = COLOR[fam]; n = r['paired_tasks']
                x = i + (j - 1.5) * 0.2
                ax.scatter([x], [v], s=90 if fam == 'pooled' else 60, color=col, marker='D' if fam == 'pooled' else 'o',
                           edgecolors='white', linewidths=1.5, zorder=3, label=(FNAME.get(fam, 'Pooled (3 packs)') if i == 0 else None))
                if ci[0] is not None:
                    ax.errorbar(x, v, yerr=[[v - 100 * ci[0]], [100 * ci[1] - v]], fmt='none', ecolor=INK2, elinewidth=1.3, capsize=4)
                ax.annotate(f'{v:+.0f}\nn={n}', (x, v), xytext=(10, 0) if fam == 'pooled' else (0, 9), textcoords='offset points',
                            ha='left' if fam == 'pooled' else 'center', va='center' if fam == 'pooled' else 'bottom',
                            fontsize=8.5, color=INK, linespacing=0.95)
                rows.append([b, MNAME[m], fam, round(v, 2), n, *(ci if ci[0] is not None else ('', ''))])
        ax.axhline(0, color=INK2, linewidth=1)
        ax.set_xticks(range(3)); ax.set_xticklabels([MNAME[m] for m in MODELS], fontsize=13, color=INK)
        ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.set_title(b, fontsize=14, loc='left', color=INK)
        ax.tick_params(axis='x', length=0)
    axs[0].set_ylabel('Solved minus plain, percentage points of paired tasks')
    axs[0].legend(frameon=False, fontsize=10, loc='lower left')
    titles(fig, 'Change in solve rate when a skill pack is added, by model',
           f'Each point: (tasks rescued minus tasks broken) / paired tasks, against plain on the same model. {status}',
           FOOT + ' Pooled interval: task-cluster bootstrap, 95%.')
    save(fig, out, 'c12_delta_vs_plain', rows, ['benchmark', 'model', 'setup', 'pp_vs_plain', 'n', 'ci_low', 'ci_high'])

    # 3. rescues vs breaks (pooled), with conditional rates
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.2), sharey=True)
    rows = []
    for ax, b in zip(axs, BENCHES):
        for i, m in enumerate(MODELS):
            p = P.get((b, MNAME[m]))
            if not p:
                continue
            ax.bar(i - 0.18, p['rescued'], width=0.34, color='#008a17', edgecolor='white', linewidth=2, label='Rescued' if i == 0 else None)
            ax.bar(i + 0.18, p['broken'], width=0.34, color='#ec4647', edgecolor='white', linewidth=2, label='Broken' if i == 0 else None)
            rr = '–' if p['rescue_rate'] is None else f"{100 * p['rescue_rate']:.0f}%"
            br = '–' if p['break_rate'] is None else f"{100 * p['break_rate']:.0f}%"
            ax.text(i - 0.18, p['rescued'] + 0.3, f"{p['rescued']}/{p['plain_failed']}\n({rr})", ha='center', fontsize=10, va='bottom')
            ax.text(i + 0.18, p['broken'] + 0.3, f"{p['broken']}/{p['plain_solved']}\n({br})", ha='center', fontsize=10, va='bottom')
            rows.append([b, MNAME[m], p['rescued'], p['plain_failed'], p['broken'], p['plain_solved'], p['comparisons'], p['unique_tasks']])
        ax.set_xticks(range(3)); ax.set_xticklabels([MNAME[m] for m in MODELS], fontsize=13, color=INK)
        ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True); ax.set_title(b, fontsize=14, loc='left', color=INK)
        ax.tick_params(axis='x', length=0); ax.margins(y=0.25)
    axs[0].set_ylabel('Setup-task comparisons'); axs[0].legend(frameon=False, fontsize=11)
    titles(fig, 'Rescues and breaks when a skill pack is added, by model',
           'Label: rescued / chances to rescue (plain failed); broken / chances to break (plain solved). Pooled over tstack, pstack-cc, gstack. ' + status,
           FOOT + ' Opus has few chances to be rescued because plain Opus already solves most tasks (ceiling).')
    save(fig, out, 'c12_rescue_break', rows, ['benchmark', 'model', 'rescued', 'plain_failed', 'broken', 'plain_solved', 'comparisons', 'unique_tasks'])

    # 4. break rate vs task size
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.2), sharey=True)
    rows = []
    mk = {'haiku': 'o', 'sonnet': 's', 'opus': 'D'}
    for ax, b in zip(axs, BENCHES):
        for m in MODELS:
            hs = [h for h in halves if h['benchmark'] == b and h['model'] == MNAME[m] and h['indicator'] == 'gold_lines_changed']
            xs, ys = [], []
            for k, half in enumerate(('smaller', 'larger')):
                h = next((h for h in hs if h['half'] == half), None)
                if not h or h['break_rate'] is None:
                    continue
                xs.append(k); ys.append(100 * h['break_rate'])
                ax.annotate(f"{MNAME[m].split()[0]} {h['broken']}/{h['plain_solved']}", (k, 100 * h['break_rate']),
                            xytext=(-12, 0) if k == 0 else (12, 0), textcoords='offset points', ha='right' if k == 0 else 'left',
                            va='center', fontsize=10)
                rows.append([b, MNAME[m], half, h['broken'], h['plain_solved'], h['break_rate'], h['median']])
            ax.plot(xs, ys, marker=mk[m], color=INK2 if m != 'opus' else INK, linewidth=1.6, markersize=8)
        med = next((h['median'] for h in halves if h['benchmark'] == b), '')
        ax.set_xticks([0, 1]); ax.set_xticklabels([f'Smaller half\n(≤ {med:.0f} gold lines)', f'Larger half\n(> {med:.0f})'], color=INK)
        ax.set_xlim(-0.6, 1.6); ax.yaxis.grid(True, color=GRID); ax.set_axisbelow(True)
        ax.set_title(b, fontsize=14, loc='left', color=INK)
    axs[0].set_ylabel('Break rate: % of plain-solved tasks the pack broke')
    titles(fig, 'Do skill packs break more on bigger tasks?',
           'Tasks split at the median gold-patch size (lines added + deleted in the reference solution). ' + status,
           FOOT + ' Gold-patch size is a rough proxy for complexity.')
    save(fig, out, 'c12_break_vs_size', rows, ['benchmark', 'model', 'half', 'broken', 'plain_solved', 'break_rate', 'median_gold_lines'])

    # 5. cost vs correctness
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.6))
    rows = []
    for ax, b in zip(axs, BENCHES):
        for fam in fams:
            for m in MODELS:
                r = C.get((b, MNAME[m], fam))
                if not r or not r['est_cost_per_solve']:
                    continue
                ax.scatter(r['est_cost_per_solve'], 100 * r['accuracy'], s=110, color=COLOR[fam], marker=mk[m],
                           edgecolors='white', linewidths=1.5, zorder=4 if fam == 'plain' else 3)
                rows.append([b, MNAME[m], fam, r['est_cost_per_solve'], r['accuracy'], r['graded']])
        ax.set_xscale('log')
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'${v:g}'))
        ax.set_xlabel('Estimated API-equivalent cost per solved task, $ (log scale)')
        ax.yaxis.grid(True, color=GRID); ax.xaxis.grid(True, color=GRID); ax.set_axisbelow(True)
        ax.set_title(b, fontsize=14, loc='left', color=INK); ax.set_ylim(0, 105)
    axs[0].set_ylabel('Tasks fully solved, %')
    from matplotlib.lines import Line2D
    h1 = [Line2D([], [], marker='o', linestyle='', markersize=10, color=COLOR[x], label=FNAME[x]) for x in fams]
    h2 = [Line2D([], [], marker=mk[m], linestyle='', markersize=10, color=INK2, label=MNAME[m]) for m in MODELS]
    l1 = axs[0].legend(handles=h1, frameon=False, fontsize=10, loc='lower left', title='Setup (colour)', title_fontsize=10)
    axs[0].add_artist(l1)
    axs[0].legend(handles=h2, frameon=False, fontsize=10, loc='lower right', title='Model (shape)', title_fontsize=10)
    titles(fig, 'Cost against correctness for every model and setup',
           'Up and to the left is better. Marker shape: model (circle Haiku, square Sonnet, diamond Opus); colour: setup. ' + status, FOOT)
    save(fig, out, 'c12_cost_vs_correct', rows, ['benchmark', 'model', 'setup', 'est_cost_per_solve', 'accuracy', 'graded'])


def md_tables(cfg, pool, inter, comp, pins, status):
    L = [f'# Chapter 12 tables (generated by analysis/capability.py)', '', f'**{status}**', '',
         'Exploratory analysis (not preregistered). Model-pin violations excluded: ' + ', '.join(f'{t} {c}' for _, t, c in pins) + '.', '']
    for b in BENCHES:
        L += [f'## {b}: every setup', '',
              '| Model | Setup | Solved / graded | Accuracy (95%) | Mean hidden-test pass | Est. $/solve | Mean wall min | vs plain: rescued / broken (net) | Rescue rate if plain failed | Break rate if plain solved | McNemar p |',
              '|---|---|---|---|---|---|---|---|---|---|---|']
        for r in cfg:
            if r['benchmark'] != b:
                continue
            ci = r['accuracy_ci95']
            vs = (f"{r['rescued']} / {r['broken']} ({r['net']:+d}) on {r['paired_tasks']}" if 'rescued' in r else '–')
            rr = (f"{r['rescued']}/{r['plain_failed']}" if 'rescued' in r else '–')
            br = (f"{r['broken']}/{r['plain_solved_on_pairs']}" if 'rescued' in r else '–')
            L.append(f"| {r['model']} | {r['setup']} | {r['solved']}/{r['graded']} | {100 * r['accuracy']:.0f}% ({100 * ci[0]:.0f}–{100 * ci[1]:.0f}) | "
                     f"{100 * r['mean_reward']:.0f}% | {r['est_cost_per_solve'] if r['est_cost_per_solve'] is not None else '–'} | {r['mean_wall_min']} | {vs} | {rr} | {br} | {r.get('mcnemar_p_exact', '–')} |")
        L.append('')
    L += ['## Pooled over the three cross-model packs (tstack, pstack-cc, gstack)', '',
          '"Comparisons" counts setup-task pairs (one task counts up to three times); "unique tasks" counts tasks.', '',
          '| Benchmark | Model | Comparisons | Unique tasks | Rescued / plain failed | Break / plain solved | Net | Mean solved change (95%) |', '|---|---|---|---|---|---|---|---|']
    for p in pool:
        ci = p['mean_solved_diff_ci95']
        L.append(f"| {p['benchmark']} | {p['model']} | {p['comparisons']} | {p['unique_tasks']} | {p['rescued']}/{p['plain_failed']} | "
                 f"{p['broken']}/{p['plain_solved']} | {p['net']:+d} | {100 * p['mean_solved_diff']:+.1f} pp "
                 f"({'–' if ci[0] is None else f'{100 * ci[0]:+.1f} to {100 * ci[1]:+.1f}'}) |")
    L += ['', '## Interaction: does the pack effect change with the model? (matched tasks only)', '',
          '| Benchmark | Packs | Matched tasks | Effect Haiku | Effect Sonnet | Effect Opus | Haiku − Opus (95%) | Sonnet − Opus (95%) |', '|---|---|---|---|---|---|---|---|']
    for r in inter:
        if 'effect_solved_opus' not in r:
            L.append(f"| {r['benchmark']} | {'+'.join(r['packs'])} | {r['matched_tasks']} | – | – | – | – | – |"); continue
        g = lambda k: f"{100 * r[k]:+.1f}"
        c = lambda k: ('–' if r[k][0] is None else f"{100 * r[k][0]:+.1f} to {100 * r[k][1]:+.1f}")
        L.append(f"| {r['benchmark']} | {'+'.join(r['packs'])} | {r['matched_tasks']} | {g('effect_solved_haiku')} | {g('effect_solved_sonnet')} | "
                 f"{g('effect_solved_opus')} | {g('interaction_solved_haiku_minus_opus')} ({c('interaction_solved_haiku_minus_opus_ci95')}) | "
                 f"{g('interaction_solved_sonnet_minus_opus')} ({c('interaction_solved_sonnet_minus_opus_ci95')}) |")
    L += ['', 'Effects are percentage points of solved tasks (pack minus plain, same model). Reward-based effects are in data/capability_summary.json.', '',
          '## Task size: smaller vs larger half (gold-patch lines)', '',
          '| Benchmark | Model | Half | Comparisons | Rescued / plain failed | Broken / plain solved | Break rate (95%) |', '|---|---|---|---|---|---|---|']
    for h in comp['halves']:
        ci = h['break_rate_ci95']
        L.append(f"| {h['benchmark']} | {h['model']} | {h['half']} (median {h['median']:.0f}) | {h['comparisons']} | {h['rescued']}/{h['plain_failed']} | "
                 f"{h['broken']}/{h['plain_solved']} | {'–' if h['break_rate'] is None else f'{100 * h['break_rate']:.0f}%'}"
                 f" ({'–' if ci[0] is None else f'{100 * ci[0]:.0f}–{100 * ci[1]:.0f}'}) |")
    L += ['', '## Task size: rank correlation between size and per-task pack effect', '',
          '| Benchmark | Model | Indicator | Tasks | Spearman rho (95%) |', '|---|---|---|---|---|']
    for s in comp['spearman']:
        ci = s['rho_ci95']
        L.append(f"| {s['benchmark']} | {s['model']} | {s['indicator']} | {s['tasks']} | {s['rho']} ({'–' if ci[0] is None else f'{ci[0]:.2f} to {ci[1]:.2f}'}) |")
    L += ['', '## How well the size indicators agree (Spearman, all tasks of each benchmark)', '', '| Benchmark | A | B | rho |', '|---|---|---|---|']
    for a in comp['indicator_agreement']:
        L.append(f"| {a['benchmark']} | {a['a']} | {a['b']} | {a['rho']} |")
    return '\n'.join(L) + '\n'


def main(out, status='PRELIMINARY'):
    rng = random.Random(SEED)
    R, pins, cx = load(out)
    cfg = config_table(R, rng); pool = pooled(R, rng); inter = interaction(R, rng); comp = complexity(R, cx, rng)
    keys = sorted({k for r in cfg for k in r}, key=lambda k: list(cfg[-1]).index(k) if k in cfg[-1] else 99)
    with open(f'{out}/data/capability_configs.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(cfg)
    json.dump(dict(note=__doc__.split('Definitions')[1].strip(), status=status, pin_violations_excluded=pins,
                   pooled=pool, interaction=inter, complexity=comp), open(f'{out}/data/capability_summary.json', 'w'), indent=1)
    os.makedirs(f'{out}/derived', exist_ok=True)
    open(f'{out}/derived/capability_tables.md', 'w').write(md_tables(cfg, pool, inter, comp, pins, status))
    charts(out, cfg, pool, comp['halves'], status)
    print('capability: configs', len(cfg), 'pooled', len(pool), 'interaction', len(inter), 'charts written')


if __name__ == '__main__':
    main(sys.argv[1], *(sys.argv[2:3]))
