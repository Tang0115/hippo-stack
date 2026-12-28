#!/usr/bin/env python3
"""Build the data set and statistics for the arms build_data.py leaves out: the small-model arms
(Haiku, Sonnet) and the Opus arm pstack-cc (pstack's Claude Code build).

Usage: python3 -I build_small.py [--pc DIR] [--vm DIR] [--main CSV] [--out DIR]
  --pc   PC result rows:  {bench56,rb-bench56}-{runs,grades}.jsonl, copied unchanged
  --vm   VM result rows:  same file names
  --main data/runs_main.csv written by build_data.py (the main Opus arms; used only for the Opus comparison)
  --out  directory that gets data/runs_small.csv and data/summary_small.json

Rules (same as build_data.py where they overlap):
  - a run row with endedBy == 'infra' is excluded (listed in the output);
  - a run counts when it has a grade (match on short task name + arm); solved = reward >= 1;
  - costs are ESTIMATES at API list prices from token counts (usd() from build_data.py), the runs were paid by a
    flat subscription plan; counts, rewards and times are MEASURED;
  - bootstrap: seed 20261226, 4000 resamples over tasks; McNemar is exact (binomial on discordant pairs).
Machine split (small arms of a task run on one machine):
  - RoadmapBench small arms: the VM is the machine of record; PC small-arm RB rows are excluded and listed;
  - SWE-Bench Pro small arms: tasks in VM_SWE_TASKS belong to the VM; a PC small-arm row on one of them is excluded
    and listed; a VM small-arm row on a task outside that list is kept and listed as a warning;
  - any (benchmark, task, arm) present on both machines: the VM row is kept, the duplicate is listed;
  - pstack-cc (Opus) runs are expected on the VM only; a PC pstack-cc row is kept and listed as a warning.
No network. Re-run on the final data by changing only the paths.
"""
import argparse, csv, json, os, random, sys
from collections import defaultdict
from statistics import mean

from scipy import stats as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # -I leaves the script dir off sys.path
from build_data import usd, haiku_key, tok, wilson, holm, rd, BENCH  # noqa: E402

SEED, NBOOT = 20261226, 4000
TOTAL = {'bench56': 47, 'rb-bench56': 19}
MODELS = ['haiku', 'sonnet']
# configuration families for the small models; pstack-cursor = legacy pstack-<model> arms (Cursor source tree)
FAMILIES = ['plain', 'tstack', 'pstack-cc', 'pstack-cursor', 'gstack']
FAMILY_LABEL = {'plain': 'Plain Claude Code', 'tstack': 'HippoStack (tstack)', 'pstack-cc': "pstack (Claude Code build)",
                'pstack-cursor': 'pstack (Cursor source tree)', 'gstack': 'gstack'}
ARM_OF = {(m, f): (f'pstack-{m}' if f == 'pstack-cursor' else f'{f}-{m}') for m in MODELS for f in FAMILIES}
SMALL_ARMS = list(ARM_OF.values())
OPUS_NEW = 'pstack-cc'
OPUS_MAIN = ['plain', 'pstack', 'gstack']  # read from runs_main.csv
ARMS = SMALL_ARMS + [OPUS_NEW]
FAMILY = {a: f for (m, f), a in ARM_OF.items()}
FAMILY[OPUS_NEW] = 'pstack-cc'
MODEL = {a: m for (m, f), a in ARM_OF.items()}
MODEL[OPUS_NEW] = 'opus'
# grid core = the families every model is meant to have (legacy pstack-cursor is PC-only and older, so left out)
GRID_CORE = ['plain', 'tstack', 'pstack-cc', 'gstack']
VM_SWE_TASKS = set('''navidrome-874b17b8 vuls-ca3f6b1d vuls-e1fab805 teleport-f432a71a navidrome-bf2bcb12 vuls-ef2be3d6
qutebrowser-deeb15d6 openlibrary-a48fd6ba webclients-c5a2089c qutebrowser-c09e1439 webclients-e65cc5f3
openlibrary-6e889f4a ansible-d33bedc4 teleport-eda668c3 flipt-c188284f flipt-2ca5dfb3 element-web-5dfde12c
flipt-cd18e54a openlibrary-53d376b1 webclients-715dbd4e ansible-b748edea
ansible-c1f2df47 teleport-1316e672 flipt-3d5a345f teleport-7744f72c
teleport-2b15263e openlibrary-322d7a46 webclients-08bb0991 qutebrowser-3e21c821 tutanota-f373ac38 ansible-de5858f4
qutebrowser-e70f5b03 NodeBB-8168c6c4'''.split())  # 8 first + 13 moved 08:10Z + 4 moved 14:33Z + 6 moved 17:45Z + 2 moved 21:05Z

LABELS = {
    'measured': ['graded', 'solved', 'reward', 'mean_reward', 'solve_rate', 'solve_rate_95ci_wilson', 'wall_min',
                 'mean_wall_min', 'wall_min_by_machine', 'tasks_graded', 'exact_mcnemar_p', 'mean_reward_diff',
                 'mean_reward_diff_95ci_bootstrap', 'tokens_*', 'coverage'],
    'estimated': ['est_cost_usd', 'est_cost_usd_haiku_long_upper', 'est_cost_per_run', 'est_cost_per_solve',
                  'est_cost_per_solve_haiku_long_upper', 'est_cost_ratio_total'],
    'note': 'Fields starting est_ are ESTIMATES at API list prices from token counts (build_data.usd); the runs '
            'were paid by a flat subscription plan. Everything else is measured from the result rows. '
            'est_cost_usd prices each Haiku request on its own rate card (data/haiku_requests.csv); est_cost_usd_haiku_long_upper prices every Haiku token at the >100K-prompt rate, kept for reference.',
}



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

def model_mismatch(r, arm):
    """Model families in the token counts other than the arm's own (e.g. an Opus subagent in a Haiku arm)."""
    own = MODEL[arm]
    fams = set()
    for m in (r.get('tokens', {}).get('byModel') or {}):
        f = next((k for k in ('haiku', 'sonnet', 'opus', 'fable') if k in m), m)
        if f != own:
            fams.add(m)
    return sorted(fams)


def load_machine(d, b, machine, log):
    runs, grades = {}, {}
    for r in rd(f'{d}/{b}-runs.jsonl'):
        a = r.get('arm')
        if a not in ARMS:
            continue
        key = (r['short'], a)
        if r.get('endedBy') == 'infra':
            log['infra_excluded'].append({'benchmark': BENCH[b], 'task': key[0], 'config': a, 'machine': machine})
            continue
        if key in runs:
            log['same_machine_duplicate_runs'].append({'benchmark': BENCH[b], 'task': key[0], 'config': a,
                                                       'machine': machine, 'kept': 'last row in file'})
        runs[key] = r
    for g in rd(f'{d}/{b}-grades.jsonl'):
        if g.get('arm') in ARMS:
            grades[(g['short'], g['arm'])] = g
    return runs, grades


def boot_ci(d, rng):
    if not d:
        return (None, None)
    bs = sorted(mean(rng.choice(d) for _ in d) for _ in range(NBOOT))
    return (bs[int(.025 * NBOOT)], bs[int(.975 * NBOOT) - 1])


def paired(by, a, base, tasks, rng):
    """by: (task, arm) -> row. Compare arm a with base on the given tasks (all graded for both)."""
    T = [t for t in tasks if (t, a) in by and (t, base) in by]
    if not T:
        return {'tasks': 0}
    a_only = sum(1 for t in T if by[(t, a)]['solved'] and not by[(t, base)]['solved'])
    b_only = sum(1 for t in T if by[(t, base)]['solved'] and not by[(t, a)]['solved'])
    p = st.binomtest(min(a_only, b_only), a_only + b_only, .5).pvalue if a_only + b_only else 1.0
    d = [by[(t, a)]['reward'] - by[(t, base)]['reward'] for t in T]
    ca, cb = sum(by[(t, a)]['est_cost_usd'] for t in T), sum(by[(t, base)]['est_cost_usd'] for t in T)
    return {
        'tasks': len(T), 'task_list': T,
        'solved_config': sum(by[(t, a)]['solved'] for t in T), 'solved_baseline': sum(by[(t, base)]['solved'] for t in T),
        'solved_diff': sum(by[(t, a)]['solved'] for t in T) - sum(by[(t, base)]['solved'] for t in T),
        'config_solved_baseline_not': a_only, 'baseline_solved_config_not': b_only, 'exact_mcnemar_p': p,
        'mean_reward_diff': mean(d), 'mean_reward_diff_95ci_bootstrap': boot_ci(d, rng),
        'est_cost_ratio_total': ca / cb if cb else None,
        'mean_wall_min_diff': mean(by[(t, a)]['wall_min'] - by[(t, base)]['wall_min'] for t in T),
    }


def arm_stats(X):
    n, k = len(X), sum(x['solved'] for x in X)
    cost = sum(x['est_cost_usd'] for x in X)
    wm = defaultdict(list)
    for x in X:
        wm[x['machine']].append(x['wall_min'])
    return {
        'graded': n, 'solved': k, 'solve_rate': k / n if n else None, 'solve_rate_95ci_wilson': wilson(k, n),
        'mean_reward': mean(x['reward'] for x in X) if n else None,
        'timeouts': sum(x['timed_out'] for x in X),
        'est_cost_per_run': cost / n if n else None, 'est_cost_per_solve': cost / k if k else None,
        'est_cost_per_solve_haiku_long_upper': sum(x['est_cost_usd_haiku_long_upper'] for x in X) / k if k else None,
        'mean_wall_min': mean(x['wall_min'] for x in X) if n else None,
        'wall_min_by_machine': {m: {'n': len(v), 'mean_wall_min': mean(v)} for m, v in sorted(wm.items())},
        'tokens_output_mean': mean(x['tokens_output'] for x in X) if n else None,
    }


def read_main(path):
    out = defaultdict(dict)
    if not os.path.exists(path):
        print(f'warning: {path} not found; Opus comparison skipped', file=sys.stderr)
        return out
    with open(path) as f:
        for r in csv.DictReader(f):
            if r['config'] not in OPUS_MAIN or r['graded'] != 'True':
                continue
            out[r['benchmark']][(r['task'], r['config'])] = {
                'reward': float(r['reward']), 'solved': int(r['solved']), 'wall_min': float(r['wall_min']),
                'est_cost_usd': float(r['est_cost_usd'])}
    return out


def main():
    rp = os.path.dirname(HERE)
    ap = argparse.ArgumentParser()
    ap.add_argument('--pc', required=True)
    ap.add_argument('--vm', required=True)
    ap.add_argument('--main', default=f'{rp}/data/runs_main.csv')
    ap.add_argument('--out', default=rp)
    args = ap.parse_args()
    os.makedirs(f'{args.out}/data', exist_ok=True)

    log = {k: [] for k in ('infra_excluded', 'pc_rb_small_excluded', 'pc_small_on_vm_task_excluded',
                           'cross_machine_duplicates', 'same_machine_duplicate_runs', 'runs_without_grade',
                           'vm_small_on_non_vm_task', 'pstack_cc_opus_on_pc', 'other_model_tokens_in_run')}
    rows = []
    for b in BENCH:
        pr, pg = load_machine(args.pc, b, 'pc', log)
        vr, vg = load_machine(args.vm, b, 'vm', log)
        keep = {}
        for key, r in pr.items():
            t, a = key
            e = {'benchmark': BENCH[b], 'task': t, 'config': a, 'graded': key in pg}
            if a in SMALL_ARMS and b == 'rb-bench56':
                log['pc_rb_small_excluded'].append(e)
                continue
            if key in vr:
                log['cross_machine_duplicates'].append(dict(e, vm_graded=key in vg, kept='vm'))
                continue
            if a in SMALL_ARMS and b == 'bench56' and t in VM_SWE_TASKS:
                log['pc_small_on_vm_task_excluded'].append(e)
                continue
            if a == OPUS_NEW:
                log['pstack_cc_opus_on_pc'].append(e)
            keep[key] = ('pc', r, pg.get(key))
        for key, r in vr.items():
            if key[1] in SMALL_ARMS and b == 'bench56' and key[0] not in VM_SWE_TASKS:
                log['vm_small_on_non_vm_task'].append({'benchmark': BENCH[b], 'task': key[0], 'config': key[1]})
            keep[key] = ('vm', r, vg.get(key))
        for (t, a), (machine, r, g) in keep.items():
            if g is None:
                log['runs_without_grade'].append({'benchmark': BENCH[b], 'task': t, 'config': a, 'machine': machine,
                                                  'ended_by': r.get('endedBy')})
                continue
            mm = model_mismatch(r, a)
            if mm:
                log['other_model_tokens_in_run'].append({'benchmark': BENCH[b], 'task': t, 'config': a,
                                                         'machine': machine, 'models': mm})
            rows.append({
                'benchmark': BENCH[b], 'task': t, 'config': a, 'model': MODEL[a], 'family': FAMILY[a],
                'family_public': FAMILY_LABEL[FAMILY[a]], 'machine': machine,
                'reward': CORRECTED.get((BENCH[b], t, a), g['reward']), 'reward_official': g['reward'],
                'solved': int(CORRECTED.get((BENCH[b], t, a), g['reward']) >= 1), 'solved_official': int(g['reward'] >= 1),
                'patch_applied': g.get('apply'),
                'ended_by': r['endedBy'], 'timed_out': int(r['endedBy'] == 'cap'),
                'wall_min': round(r['wallMs'] / 6e4, 2),
                'active_min': None if r.get('activeMs') is None else round(r['activeMs'] / 6e4, 2),
                'est_cost_usd': round(usd(r, key=haiku_key(machine, b, r)), 4), 'est_cost_usd_haiku_long_upper': round(usd(r, True), 4),
                'tokens_input': tok(r, 'input'), 'tokens_output': tok(r, 'output'),
                'tokens_cache_read': tok(r, 'cacheRead'), 'tokens_cache_write': tok(r, 'cacheWrite'),
                'models': ' '.join(sorted((r.get('tokens', {}).get('byModel') or {}).keys())),
                'patch_bytes': r.get('patchBytes'),
                # Dec 26 deviation: a pinned arm whose run used another model is not a valid instance of the arm.
                'pin_violation': int(bool(mm) or any(v.startswith('model ') and '<synthetic>' not in v
                                                     for v in (r.get('violations') or []))),
            })
    rows.sort(key=lambda x: (x['benchmark'], x['task'], ARMS.index(x['config'])))
    fields = list(rows[0].keys()) if rows else ['benchmark', 'task', 'config']
    with open(f'{args.out}/data/runs_small.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    rng = random.Random(SEED)
    main_rows = read_main(args.main)
    summary = {'note': 'Preliminary while coverage.partial is true. est_ fields are estimates at API list prices.',
               'labels': LABELS, 'inputs': {'pc': args.pc, 'vm': args.vm, 'main': args.main},
               'data_log': log, 'pin_violation_runs': [{k: x[k] for k in ('benchmark', 'task', 'config', 'machine', 'models')} for x in rows if x['pin_violation']]}
    # Primary view excludes runs with a model-pin violation (DEVIATIONS, Dec 26); the sensitivity view keeps them.
    for variant, use in (('benchmarks', lambda x: not x['pin_violation']),
                         ('sensitivity_including_pin_violations', lambda x: True)):
        rng = random.Random(SEED)
        summary[variant] = {}
        for b, bname in BENCH.items():
            R = [x for x in rows if x['benchmark'] == bname and use(x)]
            by = {(x['task'], x['config']): x for x in R}
            tasks = sorted({x['task'] for x in R})
            bs = {'configs': {}, 'coverage': {}, 'paired_vs_plain_same_model': {}, 'opus_pstack_cc': {}, 'grid': {}}
            for a in ARMS:
                s = arm_stats([x for x in R if x['config'] == a])
                s.update(model=MODEL[a], family=FAMILY[a], family_public=FAMILY_LABEL[FAMILY[a]])
                bs['configs'][a] = s
            cov = {a: bs['configs'][a]['graded'] for a in ARMS}
            bs['coverage'] = {'tasks_total': TOTAL[b], 'tasks_graded': cov,
                              'arms_with_zero_rows': [a for a in ARMS if cov[a] == 0],
                              'partial': any(v < TOTAL[b] for v in cov.values())}

            # small models: each configuration vs that model's plain baseline, matched tasks
            pv = {}
            for m in MODELS:
                base = ARM_OF[(m, 'plain')]
                for f in FAMILIES[1:]:
                    a = ARM_OF[(m, f)]
                    res = paired(by, a, base, tasks, rng)
                    bs['paired_vs_plain_same_model'][a] = dict(res, baseline=base)
                    if res['tasks']:
                        pv[a] = res['exact_mcnemar_p']
            for a, p in holm(pv).items():
                bs['paired_vs_plain_same_model'][a]['exact_mcnemar_p_holm'] = p
            bs['paired_vs_plain_same_model_holm_family'] = sorted(pv)

            # Opus: pstack-cc vs pstack (Cursor source tree) vs plain, on tasks graded for all three
            M = dict(main_rows.get(bname, {}))
            M.update({k: v for k, v in by.items() if k[1] == OPUS_NEW})
            T3 = [t for t in sorted({k[0] for k in M}) if all((t, a) in M for a in (OPUS_NEW, 'pstack', 'plain'))]
            pv = {}
            for name, a, base in (('pstack-cc_vs_plain', OPUS_NEW, 'plain'), ('pstack-cc_vs_pstack', OPUS_NEW, 'pstack'),
                                  ('pstack_vs_plain', 'pstack', 'plain')):
                res = paired(M, a, base, T3, rng)
                bs['opus_pstack_cc'][name] = dict(res, config=a, baseline=base)
                if res['tasks']:
                    pv[name] = res['exact_mcnemar_p']
            for name, p in holm(pv).items():
                bs['opus_pstack_cc'][name]['exact_mcnemar_p_holm'] = p
            bs['opus_pstack_cc']['matched_tasks'] = len(T3)
            bs['opus_pstack_cc']['note'] = ('pstack and plain are the main Opus arms from runs_main.csv (PC); pstack-cc '
                                            'is from the VM. All three comparisons use the same task set.')

            # model x configuration grid (solve rate on matched tasks) for a heatmap
            core = [ARM_OF[(m, f)] for m in MODELS for f in GRID_CORE]
            Tg = [t for t in tasks if all((t, a) in by for a in core)]
            grid = {'rows': MODELS + ['opus'], 'cols': GRID_CORE + ['pstack-cursor'],
                    'matched_across_small_models': {'tasks': len(Tg), 'task_list': Tg, 'cells': {}},
                    'matched_per_model': {}}
            for m in MODELS:
                arms_m = [ARM_OF[(m, f)] for f in GRID_CORE]
                Tm = [t for t in tasks if all((t, a) in by for a in arms_m)]
                grid['matched_across_small_models']['cells'][m] = {
                    f: (sum(by[(t, ARM_OF[(m, f)])]['solved'] for t in Tg) / len(Tg) if Tg else None) for f in GRID_CORE}
                cells = {f: (sum(by[(t, ARM_OF[(m, f)])]['solved'] for t in Tm) / len(Tm) if Tm else None) for f in GRID_CORE}
                Tc = [t for t in Tm if (t, ARM_OF[(m, 'pstack-cursor')]) in by]
                cells['pstack-cursor'] = {'tasks': len(Tc), 'solve_rate': sum(by[(t, ARM_OF[(m, 'pstack-cursor')])]['solved'] for t in Tc) / len(Tc) if Tc else None,
                                          'plain_solve_rate_same_tasks': sum(by[(t, ARM_OF[(m, 'plain')])]['solved'] for t in Tc) / len(Tc) if Tc else None}
                grid['matched_per_model'][m] = {'tasks': len(Tm), 'cells': cells}
            opus_map = {'plain': 'plain', 'pstack-cc': OPUS_NEW, 'gstack': 'gstack', 'pstack-cursor': 'pstack'}
            To = [t for t in sorted({k[0] for k in M}) if all((t, a) in M for a in opus_map.values())]
            grid['matched_per_model']['opus'] = {
                'tasks': len(To),
                'cells': {f: (sum(M[(t, a)]['solved'] for t in To) / len(To) if To else None) for f, a in opus_map.items()},
                'note': 'tstack cell left empty: the Opus tstack arms are versioned (v4g..v4k) and reported by build_data.py.'}
            bs['grid'] = grid
            summary[variant][bname] = bs

    with open(f'{args.out}/data/summary_small.json', 'w') as f:
        json.dump(summary, f, indent=1, default=lambda o: None)
    print(f'{len(rows)} graded runs written to {args.out}/data/runs_small.csv; summary_small.json written')
    for k, v in log.items():
        if v:
            print(f'  {k}: {len(v)}')


if __name__ == '__main__':
    main()
