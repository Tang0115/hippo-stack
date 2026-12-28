#!/usr/bin/env python3
"""Build the research data set and statistics from the benchmark's raw result rows.

Usage: python3 -I build_data.py <res_dir> <out_dir>
  res_dir holds the benchmark's results files, copied unchanged:
    bench56-runs.jsonl, bench56-grades.jsonl                 (SWE-Bench Pro, official rows)
    rb-bench56-runs.jsonl, rb-bench56-grades.jsonl           (RoadmapBench, official rows)
    *-runs.caprerun-1225.jsonl, *-grades.caprerun-1225.jsonl (first tries that hit the time cap and were rerun)
  out_dir gets data/*.csv, data/*.json.

Official result = the row that stands under the preregistered rules (for a capped run that qualified for a rerun,
the rerun). "First try" = the original attempt for those runs. Costs are ESTIMATES at API list prices from token
counts; the runs were paid by a flat subscription plan (and, for some early runs, an organisation API key).
Only the 8 main configurations on Opus-class models are included here; small-model arms are added when complete.
"""
import csv, json, math, os, random, sys
from collections import defaultdict
from statistics import mean, median

from scipy import stats as st

ARMS = ['plain', 'plain-parallel', 'pstack', 'gstack', 'tstack-v4g', 'tstack-v4g-opus', 'tstack-v4j', 'tstack-v4k']
PUBLIC = {'plain': 'Plain Claude Code', 'plain-parallel': 'Plain + parallel agents', 'pstack': 'pstack',
          'gstack': 'gstack', 'tstack-v4g': 'HippoStack v4g', 'tstack-v4g-opus': 'HippoStack v4g-opus',
          'tstack-v4j': 'HippoStack v4j', 'tstack-v4k': 'HippoStack v4k'}
BENCH = {'bench56': 'SWE-Bench Pro', 'rb-bench56': 'RoadmapBench'}
# $ per million tokens (input, output); cache read = 0.05 x input, cache write = 1.5 x input
PRICE = {'haiku': (0.10, 0.50), 'sonnet': (2, 10), 'opus': (4, 20), 'fable': (8, 40)}
# cache-read price per million tokens, from the published price list (Fable 5.2: $0.20, not 0.05 x input).
# Dec 27: Haiku 5.5 cache read corrected from 0.005 to the list price $0.01 (0.1 x input); pricing page read Dec 27.
CACHE_READ = {'haiku': 0.01, 'sonnet': 0.10, 'opus': 0.20, 'fable': 0.20}
# Haiku 5.5 prompts over 100K tokens (cache reads and writes count): $0.50 in / $0.05 cache read / $2.50 out.
# Dec 27: est_cost_usd prices each Haiku request on its own card, from data/haiku_requests.csv (per-request token
# counts read from the run transcripts by analysis/haiku_requests.py; totals equal run.json byModel for every run).
# Runs not in that file fall back to the <=100K card. est_cost_usd_haiku_long_upper (every Haiku token at the long
# card) is kept for reference only.
HAIKU_LONG = (0.50, 2.50)


def load_haiku_exact():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'haiku_requests.csv')
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return {(r['machine'], r['folder'], r['run']): float(r['haiku_usd_exact']) for r in csv.DictReader(f)}


HAIKU_EXACT = load_haiku_exact()
FOLDER = {'bench56': 'runs56', 'rb-bench56': 'rb-runs56'}


def haiku_key(machine, b, row):
    return (machine, FOLDER[b], f"{row['short']}-{row['arm']}")
# Assumption (UNVERIFIED): Opus 5.6 and Sonnet 5.6 cost the same as Opus 5.5 and Sonnet 5.5.


# Dec 27 (PREREG addendum "corrected grades"): every failed or partial grade was regraded twice on an idle machine.
# Where both idle regrades agree, that grade is primary ('reward'); otherwise the official grade stands.
# The official grade is kept in 'reward_official'. Passes were not regraded. Source: data/corrected_grades.csv.
def load_corrected():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'corrected_grades.csv')
    if not os.path.exists(p):
        return {}
    with open(p) as f:
        return {(r['benchmark'], r['task'], r['config']): float(r['corrected_reward']) for r in csv.DictReader(f)}


CORRECTED = load_corrected()


def rd(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def usd(row, haiku_long=False, key=None):
    c = 0.0
    exact = None if haiku_long or key is None else HAIKU_EXACT.get(key)
    for model, u in (row.get('tokens', {}).get('byModel') or {}).items():
        fam = next((k for k in PRICE if k in model), None)
        if fam is None:
            continue
        if fam == 'haiku' and exact is not None:
            continue
        i, o = PRICE[fam]
        cr = CACHE_READ[fam]
        if fam == 'haiku' and haiku_long:
            i, o = HAIKU_LONG
            cr = i * .1
        c += ((u.get('input') or 0) * i + (u.get('cacheRead') or 0) * cr +
              (u.get('cacheWrite') or 0) * i * 1.5 + (u.get('output') or 0) * o) / 1e6
    return c + (exact or 0.0)


def tok(row, key):
    return sum((u.get(key) or 0) for u in (row.get('tokens', {}).get('byModel') or {}).values())


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0, c - h), min(1, c + h))


def holm(pvals):
    """Holm-Bonferroni adjusted p-values for a dict name -> p."""
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, prev = len(items), {}, 0
    for i, (k, p) in enumerate(items):
        adj = min(1, max(prev, (m - i) * p))
        out[k] = adj
        prev = adj
    return out


def load(res, b, suffix=''):
    runs = {}
    for r in rd(f'{res}/{b}-runs{suffix}.jsonl'):
        if r.get('endedBy') == 'infra' or r.get('arm') not in ARMS:
            continue
        runs[(r['short'], r['arm'])] = r
    grades = {}
    for g in rd(f'{res}/{b}-grades{suffix}.jsonl'):
        if g.get('arm') in ARMS:
            grades[(g['short'], g['arm'])] = g
    return runs, grades


def main(res, out):
    os.makedirs(f'{out}/data', exist_ok=True)
    rows = []
    for b in BENCH:
        runs, grades = load(res, b)
        cruns, cgrades = load(res, b, '.caprerun-1225')
        for key, r in runs.items():
            g = grades.get(key)
            first = cruns.get(key)
            fg = cgrades.get(key)
            rows.append({
                'benchmark': BENCH[b], 'task': key[0], 'config': key[1], 'config_public': PUBLIC[key[1]],
                'graded': g is not None,
                'reward': None if g is None else CORRECTED.get((BENCH[b], key[0], key[1]), g['reward']),
                'reward_official': None if g is None else g['reward'],
                'solved': None if g is None else int(CORRECTED.get((BENCH[b], key[0], key[1]), g['reward']) >= 1),
                'solved_official': None if g is None else int(g['reward'] >= 1),
                'patch_applied': None if g is None else g.get('apply'),
                'ended_by': r['endedBy'], 'timed_out': int(r['endedBy'] == 'cap'),
                'wall_min': round(r['wallMs'] / 6e4, 2),
                'active_min': None if r.get('activeMs') is None else round(r['activeMs'] / 6e4, 2),
                'est_cost_usd': round(usd(r, key=haiku_key('pc', b, r)), 4),
                'est_cost_usd_haiku_long_upper': round(usd(r, True), 4),
                'tokens_input': tok(r, 'input'), 'tokens_output': tok(r, 'output'),
                'tokens_cache_read': tok(r, 'cacheRead'), 'tokens_cache_write': tok(r, 'cacheWrite'),
                'models': ' '.join(sorted((r.get('tokens', {}).get('byModel') or {}).keys())),
                'patch_bytes': r.get('patchBytes'),
                'was_cap_rerun': int(first is not None),
                'first_try_reward': None if fg is None else fg['reward'],
                'first_try_ended_by': None if first is None else first['endedBy'],
                'first_try_cost_usd': None if first is None else round(usd(first), 4),
                'first_try_wall_min': None if first is None else round(first['wallMs'] / 6e4, 2),
            })
    rows.sort(key=lambda x: (x['benchmark'], x['task'], ARMS.index(x['config'])))
    with open(f'{out}/data/runs_main.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    summary = {'note': 'Preliminary unless status says final. Costs are estimates at API list prices.', 'benchmarks': {}}
    random.seed(20261226)
    for bname in BENCH.values():
        R = [x for x in rows if x['benchmark'] == bname and x['graded']]
        tasks = sorted({x['task'] for x in R})
        by = {(x['task'], x['config']): x for x in R}
        full = [t for t in tasks if all((t, a) in by for a in ARMS)]
        bs = {'tasks_total': len(tasks), 'tasks_graded_for_all_configs': len(full), 'configs': {}, 'paired_vs_plain': {}}
        for a in ARMS:
            X = [x for x in R if x['config'] == a]
            k, n = sum(x['solved'] for x in X), len(X)
            cost = sum(x['est_cost_usd'] for x in X)
            # cost per solve incl. the first tries of rerun runs (all money spent)
            cost_all = cost + sum(x['first_try_cost_usd'] or 0 for x in X)
            # bootstrap over tasks for cost per solve
            boot = []
            for _ in range(4000):
                s = [random.choice(X) for _ in X]
                ks = sum(y['solved'] for y in s)
                if ks:
                    boot.append(sum(y['est_cost_usd'] for y in s) / ks)
            boot.sort()
            ft = [x['first_try_reward'] if x['was_cap_rerun'] else x['reward'] for x in X]
            bs['configs'][a] = {
                'public_name': PUBLIC[a], 'graded': n, 'solved': k, 'solve_rate': k / n if n else None,
                'solve_rate_95ci_wilson': wilson(k, n),
                'mean_reward': mean(x['reward'] for x in X) if n else None,
                'first_try_solved': sum(1 for v in ft if v is not None and v >= 1),
                'first_try_mean_reward': mean(v for v in ft if v is not None) if n else None,
                'cap_reruns': sum(x['was_cap_rerun'] for x in X),
                'timeouts_official': sum(x['timed_out'] for x in X),
                'timeouts_incl_first_tries': sum(x['timed_out'] for x in X) + sum(1 for x in X if x['first_try_ended_by'] == 'cap'),
                'est_cost_per_run': cost / n if n else None,
                'est_cost_per_solve': cost / k if k else None,
                'est_cost_per_solve_haiku_long_upper': sum(x['est_cost_usd_haiku_long_upper'] for x in X) / k if k else None,
                'est_cost_per_solve_95ci_bootstrap': (boot[int(.025 * len(boot))], boot[int(.975 * len(boot))]) if boot else None,
                'est_cost_per_solve_incl_set_aside_first_tries': cost_all / k if k else None,
                'mean_wall_min': mean(x['wall_min'] for x in X) if n else None,
                'median_wall_min': median(x['wall_min'] for x in X) if n else None,
                'tokens_total_mean': mean(x['tokens_input'] + x['tokens_output'] + x['tokens_cache_read'] + x['tokens_cache_write'] for x in X) if n else None,
                'tokens_output_mean': mean(x['tokens_output'] for x in X) if n else None,
                'cache_read_share_of_input_side': (sum(x['tokens_cache_read'] for x in X) / max(1, sum(x['tokens_input'] + x['tokens_cache_read'] + x['tokens_cache_write'] for x in X))),
            }
        # paired comparisons vs plain on tasks graded for both
        pv_solve, pv_reward = {}, {}
        for a in ARMS[1:]:
            T = [t for t in tasks if (t, a) in by and (t, 'plain') in by]
            b_only = sum(1 for t in T if by[(t, 'plain')]['solved'] and not by[(t, a)]['solved'])
            a_only = sum(1 for t in T if by[(t, a)]['solved'] and not by[(t, 'plain')]['solved'])
            p_mc = st.binomtest(min(a_only, b_only), a_only + b_only, .5).pvalue if a_only + b_only else 1.0
            d = [by[(t, a)]['reward'] - by[(t, 'plain')]['reward'] for t in T]
            nz = [x for x in d if x != 0]
            p_w = st.wilcoxon(nz).pvalue if len(nz) >= 1 and any(nz) else 1.0
            boots = sorted(mean(random.choice(d) for _ in d) for _ in range(4000))
            dc = [by[(t, a)]['est_cost_usd'] - by[(t, 'plain')]['est_cost_usd'] for t in T]
            dt = [by[(t, a)]['wall_min'] - by[(t, 'plain')]['wall_min'] for t in T]
            bs['paired_vs_plain'][a] = {
                'tasks': len(T), 'config_solved_plain_not': a_only, 'plain_solved_config_not': b_only,
                'exact_mcnemar_p': p_mc, 'mean_reward_diff': mean(d), 'mean_reward_diff_95ci_bootstrap': (boots[100], boots[3899]),
                'wilcoxon_p_reward': p_w, 'mean_cost_diff_usd': mean(dc), 'mean_time_diff_min': mean(dt),
                'cost_ratio_total': sum(by[(t, a)]['est_cost_usd'] for t in T) / sum(by[(t, 'plain')]['est_cost_usd'] for t in T),
                'time_ratio_total': sum(by[(t, a)]['wall_min'] for t in T) / sum(by[(t, 'plain')]['wall_min'] for t in T),
            }
            pv_solve[a], pv_reward[a] = p_mc, p_w
        for a, p in holm(pv_solve).items():
            bs['paired_vs_plain'][a]['exact_mcnemar_p_holm'] = p
        for a, p in holm(pv_reward).items():
            bs['paired_vs_plain'][a]['wilcoxon_p_reward_holm'] = p
        # overlap and coverage
        solved_by = {t: {a for a in ARMS if (t, a) in by and by[(t, a)]['solved']} for t in tasks}
        bs['overlap'] = {
            'solved_by_all': sum(1 for t in full if len(solved_by[t]) == 8),
            'solved_by_none': sum(1 for t in tasks if not solved_by[t]),
            'solved_by_any': sum(1 for t in tasks if solved_by[t]),
            'solved_by_exactly_one': {t: sorted(s)[0] for t, s in solved_by.items() if len(s) == 1},
            'solved_by_others_not_plain': {t: sorted(s) for t, s in solved_by.items() if s and 'plain' not in s and (t, 'plain') in by},
            'pairwise_row_solved_col_not': {x: {y: sum(1 for t in tasks if (t, x) in by and (t, y) in by and by[(t, x)]['solved'] and not by[(t, y)]['solved']) for y in ARMS} for x in ARMS},
        }
        summary['benchmarks'][bname] = bs
    with open(f'{out}/data/summary.json', 'w') as f:
        json.dump(summary, f, indent=1, default=lambda o: None)
    print(f'{len(rows)} runs written to {out}/data/runs_main.csv; summary.json written')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
