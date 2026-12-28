#!/usr/bin/env python3
"""Audit statistics added on Dec 28 2026, computed offline from the published run-level CSVs.

Usage: python3 -I audit_stats.py <benchmark_dir>
Writes derived/audit_stats.md and derived/audit_stats.json.

Everything here is recomputed from data/runs_main.csv, data/runs_small.csv and data/runs_native.csv. It covers the
checks the Dec 28 results audit asked for that the original scripts did not report:

  1. The preregistered SWE-Bench Pro rule (bench/PREREG.md, "Analysis (fixed now)"): paired bootstrap over tasks,
     10,000 resamples, HippoStack version minus each of plain, pstack and gstack; "a difference is claimed only if
     its interval excludes 0". The same document's power note says gaps under about 15 points are "no clear
     difference". Both are reported. Seed 20261228 (numpy default_rng); the original 4,000-resample runs used 20261226.
  2. RoadmapBench preregistered rule: mean reward difference against plain, with the 0.1 band ("differences under
     ~0.1 mean reward are reported as no clear difference"), plus the same 10,000-resample bootstrap.
  3. Newcombe paired 95% intervals (method 10, Wilson-based) for solve-rate differences against plain. Unlike the
     percentile bootstrap, these do not collapse to zero width when no task is discordant.
  4. Small models on RoadmapBench: Wilcoxon signed-rank on reward against same-model plain (zeros dropped, scipy's
     exact method), Holm over the 6 RoadmapBench small-model arms. Same test as the main round.
  5. Cost per solve with the 17 set-aside first tries added back (main round).
  6. HippoStack v4g on the 44 SWE-Bench Pro tasks that were not used to tune it (preregistered split).
  7. Four-hour round: token ratios against plain on each task set, and the exact upper bound of gstack's
     RoadmapBench bootstrap interval.
  8. Routing: an oracle that picks the model before starting (upper bound; needs a predictor nobody has).

Exploratory unless item 1, 2 or 6 says it is the preregistered rule.
"""
import csv, json, math, os, sys
from collections import defaultdict

import numpy as np
from scipy import stats as st

HS = ['tstack-v4g', 'tstack-v4g-opus', 'tstack-v4j', 'tstack-v4k']
MAIN = ['plain', 'plain-parallel', 'pstack', 'gstack'] + HS
SMALL_RB = ['tstack-haiku', 'pstack-cc-haiku', 'gstack-haiku', 'tstack-sonnet', 'pstack-cc-sonnet', 'gstack-sonnet']
B = 10_000
SEED = 20261228


def rows(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def by_task(rs, bench, cfg, key='reward', cfgkey='config', benchkey='benchmark'):
    return {r['task']: float(r[key]) for r in rs if r[benchkey] == bench and r[cfgkey] == cfg}


def boot(diff, rng, b=B):
    d = np.asarray(diff, float)
    idx = rng.integers(0, len(d), size=(b, len(d)))
    m = d[idx].mean(axis=1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def wilson(k, n, z=1.959964):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h


def newcombe_paired(a, b, c, d):
    """95% CI for p1 - p2 with p1 = (a+b)/n (arm) and p2 = (a+c)/n (plain); Newcombe 1998 method 10."""
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n)
    l2, u2 = wilson(a + c, n)
    den = (a + b) * (c + d) * (a + c) * (b + d)
    # Newcombe's phi with his continuity correction: max(AD - BC - N/2, 0) when AD > BC, else AD - BC.
    num = max(a * d - b * c - n / 2, 0) if a * d > b * c else a * d - b * c
    phi = num / math.sqrt(den) if den > 0 else 0.0
    delta = p1 - p2
    lo = delta - math.sqrt(max(0.0, (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    hi = delta + math.sqrt(max(0.0, (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return delta, lo, hi


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = run
    return out


def main(bd):
    rng = np.random.default_rng(SEED)
    M = rows(f'{bd}/data/runs_main.csv')
    S = [r for r in rows(f'{bd}/data/runs_small.csv') if r.get('pin_violation', '0') in ('0', '', 'False')]
    N = rows(f'{bd}/data/runs_native.csv')
    out, md = {}, ['# Audit statistics (Dec 28 2026)', '',
                   'Written by `analysis/audit_stats.py` from the published CSVs. Exploratory unless a section says it is '
                   'the preregistered rule. Bootstrap: 10,000 task resamples, numpy seed 20261228.', '']

    # 1. preregistered SWE rule
    md += ['## 1. Preregistered SWE-Bench Pro rule: HippoStack version minus each comparator, solved tasks', '',
           '| Version | vs | Diff (pts) | 95% bootstrap | Interval excludes 0? | Gap of 15 points or more? |', '|---|---|---|---|---|---|']
    out['prereg_swe'] = []
    for v in HS:
        tv = by_task(M, 'SWE-Bench Pro', v, 'solved')
        for o in ['plain', 'pstack', 'gstack']:
            to = by_task(M, 'SWE-Bench Pro', o, 'solved')
            ts = sorted(set(tv) & set(to))
            d = [tv[t] - to[t] for t in ts]
            lo, hi = boot(d, rng)
            m = float(np.mean(d))
            ex = lo > 0 or hi < 0
            out['prereg_swe'].append(dict(version=v, vs=o, n=len(ts), diff=m, ci=[lo, hi], excludes0=ex))
            md.append(f'| {v} | {o} | {100*m:+.1f} | {100*lo:+.1f} to {100*hi:+.1f} | {"yes" if ex else "no"} | {"yes" if abs(m) >= .15 else "no"} |')
    md += ['', 'The same preregistration says gaps under about 15 points are reported as "no clear difference", so a '
           'difference whose interval excludes 0 but is under 15 points meets one sentence of the rule and not the other.', '']

    # 2. RB rule
    md += ['## 2. Preregistered RoadmapBench rule: mean reward against plain, 0.1 band', '',
           '| Configuration | Diff | 95% bootstrap | Under 0.1? |', '|---|---|---|---|']
    out['prereg_rb'] = []
    tp = by_task(M, 'RoadmapBench', 'plain')
    for c in MAIN[1:]:
        tc = by_task(M, 'RoadmapBench', c)
        d = [tc[t] - tp[t] for t in sorted(tp)]
        lo, hi = boot(d, rng)
        m = float(np.mean(d))
        out['prereg_rb'].append(dict(config=c, diff=m, ci=[lo, hi], under_band=abs(m) < 0.1))
        md.append(f'| {c} | {m:+.3f} | {lo:+.3f} to {hi:+.3f} | {"yes" if abs(m) < 0.1 else "no"} |')
    md.append('')

    # 3. Newcombe
    md += ['## 3. Newcombe paired 95% intervals for solve-rate differences against plain (points)', '',
           '| Benchmark | Configuration | Arm only / plain only | Diff | 95% interval |', '|---|---|---|---|---|']
    out['newcombe'] = []
    for bench in ['SWE-Bench Pro', 'RoadmapBench']:
        tp = by_task(M, bench, 'plain', 'solved')
        for c in MAIN[1:]:
            tc = by_task(M, bench, c, 'solved')
            a = sum(1 for t in tp if tc[t] and tp[t]); b = sum(1 for t in tp if tc[t] and not tp[t])
            cc = sum(1 for t in tp if not tc[t] and tp[t]); d = len(tp) - a - b - cc
            dl, lo, hi = newcombe_paired(a, b, cc, d)
            out['newcombe'].append(dict(benchmark=bench, config=c, b=b, c=cc, diff=dl, ci=[lo, hi]))
            md.append(f'| {bench} | {c} | {b} / {cc} | {100*dl:+.1f} | {100*lo:+.1f} to {100*hi:+.1f} |')
    md += ['', 'A tie in solved tasks (pstack and v4g-opus on SWE-Bench Pro) is compatible with differences of about 8 '
           'points either way. It is a tie in counts, not evidence of equivalence.', '']

    # 4. small RB Wilcoxon
    md += ['## 4. Small models, RoadmapBench mean reward against same-model plain (Wilcoxon, Holm over 6 arms)', '',
           '| Arm | Tasks | Mean diff | Wilcoxon p | Holm |', '|---|---|---|---|---|']
    res = []
    for c in SMALL_RB:
        base = 'plain-' + c.split('-')[-1]
        tc, tb = by_task(S, 'RoadmapBench', c), by_task(S, 'RoadmapBench', base)
        ts = sorted(set(tc) & set(tb))
        d = [tc[t] - tb[t] for t in ts]
        nz = [x for x in d if abs(x) > 1e-12]
        p = float(st.wilcoxon(nz).pvalue) if nz else 1.0
        res.append((c, len(ts), float(np.mean(d)), p))
    hp = holm([r[3] for r in res])
    out['small_rb_wilcoxon'] = []
    for (c, n, m, p), h in zip(res, hp):
        out['small_rb_wilcoxon'].append(dict(config=c, n=n, diff=m, p=p, holm=h))
        md.append(f'| {c} | {n} | {m:+.3f} | {p:.4f} | {h:.3f} |')
    md.append('')

    # 5. cost per solve incl. first tries
    md += ['## 5. Main round, estimated cost per solve with the set-aside first tries added back', '',
           '| Benchmark | Configuration | Solved | Counted runs $ | + first tries $ | $/solve | $/solve incl. first tries |',
           '|---|---|---|---|---|---|---|']
    out['cps_first_tries'] = []
    for bench in ['SWE-Bench Pro', 'RoadmapBench']:
        for c in MAIN:
            rs = [r for r in M if r['benchmark'] == bench and r['config'] == c]
            k = sum(int(float(r['solved'])) for r in rs)
            cost = sum(float(r['est_cost_usd']) for r in rs)
            ft = sum(float(r['first_try_cost_usd'] or 0) for r in rs)
            out['cps_first_tries'].append(dict(benchmark=bench, config=c, solved=k, cost=cost, first_try_cost=ft))
            md.append(f'| {bench} | {c} | {k} | {cost:.2f} | {ft:.2f} | {cost/k:.2f} | {(cost+ft)/k:.2f} |')
    md.append('')

    # 6. v4g tuning split
    tasks = sorted({r['task'] for r in M if r['benchmark'] == 'SWE-Bench Pro'})
    md += ['## 6. Preregistered v4g split: the tuning tasks against the other SWE-Bench Pro tasks', '']
    tuning = json.load(open(f'{bd}/data/tuning_tasks.json'))['v4g'] if os.path.exists(f'{bd}/data/tuning_tasks.json') else None
    if tuning:
        rest = [t for t in tasks if t not in tuning]
        md += ['| Configuration | Solved on the ' + str(len(rest)) + ' other tasks | Solved on the ' + str(len(tuning)) + ' tuning tasks |', '|---|---|---|']
        out['v4g_split'] = {}
        for c in MAIN:
            s = by_task(M, 'SWE-Bench Pro', c, 'solved')
            a, b2 = int(sum(s[t] for t in rest)), int(sum(s[t] for t in tuning))
            out['v4g_split'][c] = [a, b2]
            md.append(f'| {c} | {a} | {b2} |')
        md.append('')
    else:
        md += ['data/tuning_tasks.json missing; split not computed.', '']

    # 7. native
    md += ['## 7. Four-hour round: Claude tokens against plain on each task set (ratio of sums; Codex excluded)', '',
           '| Benchmark | Task set | Tasks | Plain mean tokens (M) | gstack | pstack | HippoStack |', '|---|---|---|---|---|---|---|']
    nat = defaultdict(dict)
    for r in N:
        nat[(r['bench'], r['arm'])][r['task']] = r
    out['native_tokens'] = []
    for bench in ['SWE-Bench Pro', 'RoadmapBench']:
        pl = nat[(bench, 'plain-full')]
        common = sorted(set(pl) & set(nat[(bench, 'gstack-full')]) & set(nat[(bench, 'pstack-cc-full')]) & set(nat[(bench, 'tstack-full')]))
        for label, ts in [('four-way common', common), ('all tasks with a pair', None)]:
            row = {}
            for arm in ['gstack-full', 'pstack-cc-full', 'tstack-full']:
                tt = ts if ts is not None else sorted(set(pl) & set(nat[(bench, arm)]))
                row[arm] = (sum(float(nat[(bench, arm)][t]['tokens_m']) for t in tt) / sum(float(pl[t]['tokens_m']) for t in tt), len(tt))
            tt0 = ts if ts is not None else sorted(pl)
            pm = sum(float(pl[t]['tokens_m']) for t in tt0) / len(tt0)
            out['native_tokens'].append(dict(benchmark=bench, set=label, n=len(tt0), plain_mean_m=pm,
                                             ratios={k: v[0] for k, v in row.items()}, n_by_arm={k: v[1] for k, v in row.items()}))
            cells = ' | '.join(f'{row[a][0]:.2f}x (n={row[a][1]})' for a in ['gstack-full', 'pstack-cc-full', 'tstack-full'])
            md.append(f'| {bench} | {label} | {len(tt0)} | {pm:.3f} | {cells} |')
    g = nat[('RoadmapBench', 'gstack-full')]; pl = nat[('RoadmapBench', 'plain-full')]
    ts = sorted(set(g) & set(pl))
    d = [float(g[t]['reward']) - float(pl[t]['reward']) for t in ts]
    neg = sum(1 for x in d if x < 0)
    p_none = ((len(d) - neg) / len(d)) ** len(d) if d else 0
    out['native_gstack_rb'] = dict(n=len(d), diff=float(np.mean(d)), negative_tasks=neg, p_resample_has_no_negative=p_none)
    md += ['', f'gstack against plain on RoadmapBench ({len(d)} tasks): mean reward difference {np.mean(d):+.3f}. '
           f'{neg} tasks differ, all negative. A resample contains none of them with probability ({len(d)-neg}/{len(d)})^{len(d)} '
           f'= {100*p_none:.1f}%. That is above 2.5%, so the exact upper end of the 95% percentile interval is 0.000. '
           'The -0.030 printed earlier came from one seed.', '']

    # 8. routing pre-start oracle
    md += ['## 8. Routing: an oracle that chooses the model before starting (upper bound)', '',
           'Cost and time take the cheap arm\'s recorded run where it solved and plain\'s recorded run where it did not. '
           'Nobody has this predictor; it shows where the value of routing would have to come from.', '',
           '| Benchmark | Cheap arm | Solved | Est. $ | Min per task | Plain alone: solved, $, min |', '|---|---|---|---|---|---|']
    out['routing_prestart'] = []
    for bench in ['SWE-Bench Pro', 'RoadmapBench']:
        P = {r['task']: r for r in M if r['benchmark'] == bench and r['config'] == 'plain'}
        for cheap in ['tstack-v4g', 'tstack-v4j']:
            C = {r['task']: r for r in M if r['benchmark'] == bench and r['config'] == cheap}
            k = cost = mins = 0.0
            for t in P:
                use = C[t] if float(C[t]['solved']) >= 1 else P[t]
                k += float(use['solved']); cost += float(use['est_cost_usd']); mins += float(use['wall_min'])
            pk = sum(float(r['solved']) for r in P.values()); pc = sum(float(r['est_cost_usd']) for r in P.values())
            pmn = sum(float(r['wall_min']) for r in P.values()) / len(P)
            out['routing_prestart'].append(dict(benchmark=bench, cheap=cheap, solved=k, cost=cost, min_per_task=mins / len(P)))
            md.append(f'| {bench} | {cheap} | {int(k)}/{len(P)} | {cost:.2f} | {mins/len(P):.1f} | {int(pk)}, {pc:.2f}, {pmn:.1f} |')
    md.append('')

    os.makedirs(f'{bd}/derived', exist_ok=True)
    open(f'{bd}/derived/audit_stats.md', 'w').write('\n'.join(md) + '\n')
    json.dump(out, open(f'{bd}/derived/audit_stats.json', 'w'), indent=1)
    print('audit_stats written')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '..')
