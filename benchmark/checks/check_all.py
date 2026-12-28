#!/usr/bin/env python3
"""Deterministic offline checks for the HippoStack benchmark write-up. No network, no model calls.

Usage (from the repository root or anywhere): python3 -I benchmark/checks/check_all.py
Exit code 0 when every check passes, 1 otherwise. Each failure is printed with what was expected.

Checks
  duplicates     one row per (benchmark, task, setup) in every run-level CSV
  denominators   528 / 612 / 223 rows and the per-setup task counts the report uses
  exclusions     task lists, the 4 excluded SWE-Bench Pro tasks and ruf-0.12.0 absent, exactly 2 pin violations
  numbers        headline numbers recomputed from the CSVs, rounded as printed, and found in TECHNICAL_REPORT.md
  costs          cost per solve and totals recomputed from est_cost_usd
  charts         chart data (charts/data/*.csv) against the run-level data, and every figure used exactly once
  links          every relative link and image in the public Markdown files exists, and every #anchor resolves
  privacy        no absolute local paths, Downloads paths or e-mail addresses in public text files
"""
import csv, json, os, re, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
ROOT = os.path.dirname(BENCH)
FAIL = []
N_OK = [0]


def ok(cond, msg):
    if cond:
        N_OK[0] += 1
    else:
        FAIL.append(msg)


def rows(rel):
    with open(os.path.join(BENCH, rel)) as f:
        return list(csv.DictReader(f))


MAIN = rows('data/runs_main.csv')
SMALL = rows('data/runs_small.csv')
NAT = rows('data/runs_native.csv')
REPORT = open(os.path.join(ROOT, 'TECHNICAL_REPORT.md')).read()
SW, RB = 'SWE-Bench Pro', 'RoadmapBench'
MAIN_ARMS = ['plain', 'plain-parallel', 'pstack', 'gstack', 'tstack-v4g', 'tstack-v4g-opus', 'tstack-v4j', 'tstack-v4k']


def solved(rs, bench, cfg, ck='config', bk='benchmark'):
    return sum(int(float(r['solved'])) for r in rs if r[bk] == bench and r[ck] == cfg)


def mean_reward(rs, bench, cfg, ck='config', bk='benchmark'):
    v = [float(r['reward']) for r in rs if r[bk] == bench and r[ck] == cfg]
    return sum(v) / len(v)


def cost(rs, bench, cfg, ck='config', bk='benchmark'):
    return sum(float(r['est_cost_usd']) for r in rs if r[bk] == bench and r[ck] == cfg)


def in_report(s, what):
    ok(s in REPORT, f'numbers: "{s}" ({what}) not found in TECHNICAL_REPORT.md')


# duplicates ---------------------------------------------------------------------------------------------------
for name, rs, key in [('runs_main', MAIN, ('benchmark', 'task', 'config')), ('runs_small', SMALL, ('benchmark', 'task', 'config')),
                      ('runs_native', NAT, ('bench', 'task', 'arm'))]:
    c = Counter(tuple(r[k] for k in key) for r in rs)
    d = [k for k, n in c.items() if n > 1]
    ok(not d, f'duplicates: {name} has repeated keys {d[:5]}')

# denominators -------------------------------------------------------------------------------------------------
ok(len(MAIN) == 528, f'denominators: runs_main has {len(MAIN)} rows, expected 528')
for a in MAIN_ARMS:
    for b, n in [(SW, 47), (RB, 19)]:
        k = sum(1 for r in MAIN if r['benchmark'] == b and r['config'] == a and r['graded'] in ('1', 'True', 'true'))
        ok(k == n, f'denominators: main {a} {b} graded {k}, expected {n}')
ok(len(SMALL) == 612, f'denominators: runs_small has {len(SMALL)} rows, expected 612')
prim = [r for r in SMALL if r['pin_violation'] in ('0', '', 'False')]
ok(len(prim) == 610, f'denominators: runs_small primary view has {len(prim)} rows, expected 610')
for a in ['pstack-haiku', 'pstack-sonnet']:
    k = sum(1 for r in SMALL if r['config'] == a)
    ok(k == 9, f'denominators: {a} has {k} rows, expected 9 (stopped Cursor-tree arm)')
ok(len(NAT) == 223, f'denominators: runs_native has {len(NAT)} rows, expected 223')
nat_counts = Counter((r['bench'], r['arm']) for r in NAT)
for (b, a), n in {(SW, 'plain-full'): 47, (SW, 'pstack-cc-full'): 47, (SW, 'tstack-full'): 47, (SW, 'gstack-full'): 16,
                  (RB, 'plain-full'): 19, (RB, 'pstack-cc-full'): 19, (RB, 'tstack-full'): 19, (RB, 'gstack-full'): 9}.items():
    ok(nat_counts[(b, a)] == n, f'denominators: native {a} {b} has {nat_counts[(b, a)]}, expected {n}')
ok(sum(1 for r in MAIN if r['was_cap_rerun'] in ('1', 'True', 'true')) == 17, 'denominators: expected 17 cap reruns in runs_main')

# exclusions ---------------------------------------------------------------------------------------------------
sw_tasks = {r['task'] for r in MAIN if r['benchmark'] == SW}
rb_tasks = {r['task'] for r in MAIN if r['benchmark'] == RB}
ok(len(sw_tasks) == 47 and len(rb_tasks) == 19, 'exclusions: main task counts are not 47 and 19')
for name, rs, bk in [('runs_small', SMALL, 'benchmark'), ('runs_native', NAT, 'bench')]:
    ok({r['task'] for r in rs if r[bk] == SW} <= sw_tasks, f'exclusions: {name} has an SWE task outside the 47')
    ok({r['task'] for r in rs if r[bk] == RB} <= rb_tasks, f'exclusions: {name} has an RB task outside the 19')
alltasks = {r['task'] for r in MAIN + SMALL} | {r['task'] for r in NAT}
for t in ['ansible-40ade1f8', 'ansible-d72025be', 'flipt-c1728053', 'openlibrary-630221ab', 'ruf-0.12.0']:
    ok(t not in alltasks, f'exclusions: excluded task {t} appears in the data')
pins = sorted((r['task'], r['config']) for r in SMALL if r['pin_violation'] not in ('0', '', 'False'))
ok(pins == [('element-web-ecfd1736', 'pstack-cc-haiku'), ('navidrome-874b17b8', 'pstack-cc-haiku')], f'exclusions: pin violations are {pins}')

# numbers ------------------------------------------------------------------------------------------------------
for a, n in [('plain', 46), ('pstack', 46), ('tstack-v4g-opus', 46), ('plain-parallel', 45), ('tstack-v4k', 45), ('gstack', 43),
             ('tstack-v4g', 41), ('tstack-v4j', 41)]:
    ok(solved(MAIN, SW, a) == n, f'numbers: main SWE {a} solved {solved(MAIN, SW, a)}, report says {n}')
for a, n, m in [('plain', 16, '0.888'), ('plain-parallel', 15, '0.851'), ('pstack', 14, '0.861'), ('gstack', 11, '0.763'),
                ('tstack-v4g', 10, '0.778'), ('tstack-v4g-opus', 14, '0.853'), ('tstack-v4j', 12, '0.773'), ('tstack-v4k', 15, '0.876')]:
    ok(solved(MAIN, RB, a) == n, f'numbers: main RB {a} solved {solved(MAIN, RB, a)}, report says {n}')
    ok(f'{mean_reward(MAIN, RB, a):.3f}' == m, f'numbers: main RB {a} mean reward {mean_reward(MAIN, RB, a):.4f}, report says {m}')
    in_report(m, f'RB mean reward {a}')
for a, s in [('plain', '$1.02'), ('pstack', '$2.20'), ('tstack-v4g-opus', '$2.23'), ('gstack', '$9.55'), ('plain-parallel', '$3.99')]:
    ok(f'${cost(MAIN, SW, a) / 47:.2f}' == s, f'numbers: SWE $/run {a} = {cost(MAIN, SW, a) / 47:.3f}, report says {s}')
    in_report(s, f'SWE $/run {a}')
for a, s in [('plain', '$5.44'), ('tstack-v4j', '$4.22'), ('gstack', '$38.68'), ('tstack-v4g', '$4.56')]:
    v = cost(MAIN, RB, a) / solved(MAIN, RB, a)
    ok(f'${v:.2f}' == s, f'numbers: RB $/solve {a} = {v:.3f}, report says {s}')
    in_report(s, f'RB $/solve {a}')
tot = sum(float(r['est_cost_usd']) for r in MAIN)
ok(f'${tot:,.0f}' == '$2,336', f'costs: main total {tot:.2f}, report says $2,336')
in_report('$2,336', 'main total')
ft = {a: sum(float(r['first_try_cost_usd'] or 0) for r in MAIN if r['benchmark'] == RB and r['config'] == a) for a in MAIN_ARMS}
for a, s in [('plain', '$6.63'), ('gstack', '$53.15')]:
    v = (cost(MAIN, RB, a) + ft[a]) / solved(MAIN, RB, a)
    ok(f'${v:.2f}' == s, f'numbers: RB $/solve incl. first tries {a} = {v:.3f}, report says {s}')
    in_report(s, f'RB $/solve incl first tries {a}')
for cfg, n, d in [('tstack-v4g', 40, 44)]:
    tun = json.load(open(os.path.join(BENCH, 'data/tuning_tasks.json')))['v4g']
    k = sum(int(float(r['solved'])) for r in MAIN if r['benchmark'] == SW and r['config'] == cfg and r['task'] not in tun)
    ok(k == n, f'numbers: v4g on the 44 non-tuning tasks {k}, report says {n}')
in_report('40 against plain\'s 43', 'v4g tuning split')

# native
nat = defaultdict(dict)
for r in NAT:
    nat[(r['bench'], r['arm'])][r['task']] = r


def ratio(b, arm, tasks=None):
    pl = nat[(b, 'plain-full')]
    ts = tasks if tasks is not None else sorted(set(pl) & set(nat[(b, arm)]))
    return sum(float(nat[(b, arm)][t]['tokens_m']) for t in ts) / sum(float(pl[t]['tokens_m']) for t in ts)


for b, arm, s in [(SW, 'gstack-full', '45.4x'), (SW, 'tstack-full', '10.7x'), (SW, 'pstack-cc-full', '2.1x'),
                  (RB, 'gstack-full', '14.8x'), (RB, 'tstack-full', '4.9x'), (RB, 'pstack-cc-full', '2.1x')]:
    ok(f'{ratio(b, arm):.1f}x' == s, f'numbers: native token ratio {b} {arm} {ratio(b, arm):.2f}, report says {s}')
    in_report(s, f'native token ratio {b} {arm}')
for b in [SW, RB]:
    common = sorted(set.intersection(*[set(nat[(b, a)]) for a in ['plain-full', 'gstack-full', 'pstack-cc-full', 'tstack-full']]))
    exp = {SW: '13.9x', RB: '7.5x'}[b]
    ok(f'{ratio(b, "tstack-full", common):.1f}x' == exp, f'numbers: native HippoStack common-set ratio {b}, report says {exp}')
    in_report(exp, f'native common-set ratio {b}')
for b, arm, s in [(SW, 'tstack-full', '$8.79'), (SW, 'plain-full', '$0.80'), (RB, 'tstack-full', '$24.10'), (RB, 'plain-full', '$4.16')]:
    ts = sorted(set(nat[(b, 'plain-full')]) & set(nat[(b, 'tstack-full')]))
    rr = [nat[(b, arm)][t] for t in ts]
    v = sum(float(r['est_cost_usd']) for r in rr) / sum(int(float(r['solved'])) for r in rr)
    ok(f'${v:.2f}' == s, f'numbers: native $/solve {b} {arm} {v:.3f}, report says {s}')
    in_report(s, f'native $/solve {b} {arm}')

# small RB Wilcoxon / audit outputs present and consistent
aud = json.load(open(os.path.join(BENCH, 'derived/audit_stats.json')))
for r in aud['small_rb_wilcoxon']:
    if r['config'].startswith('gstack-'):
        ok(f'{r["holm"]:.3f}' == '0.011', f'numbers: {r["config"]} Holm {r["holm"]:.4f}, report says 0.011')
g = aud['native_gstack_rb']
ok(abs(g['p_resample_has_no_negative'] - (6 / 9) ** 9) < 1e-12 and g['p_resample_has_no_negative'] > 0.025,
   'numbers: native gstack RB exact upper bound should be 0.000')
in_report('−0.109 (−0.216 to 0.000)', 'native gstack RB interval')

# costs --------------------------------------------------------------------------------------------------------
S = json.load(open(os.path.join(BENCH, 'data/summary.json')))['benchmarks']
txt = json.dumps(S)
ok(all(float(r['est_cost_usd']) >= 0 for r in MAIN + SMALL + NAT), 'costs: negative est_cost_usd')
for b in [SW, RB]:
    for a in MAIN_ARMS:
        v = cost(MAIN, b, a) / solved(MAIN, b, a)
        ok(f'{v:.4f}'[:-1] in txt or f'{round(v, 4)}' in txt or f'{round(v, 3)}' in txt,
           f'costs: {b} {a} cost per solve {v:.4f} not found in summary.json')

# charts -------------------------------------------------------------------------------------------------------
for b, tag in [(SW, 'swe'), (RB, 'rb')]:
    for r in rows(f'charts/data/c4_accuracy_{tag}.csv'):
        ok(int(r['solved']) == solved(MAIN, b, r['config']), f'charts: c4_accuracy_{tag} {r["config"]} solved {r["solved"]}')
for r in rows('charts/data/c9_outcomes_rb.csv'):
    v = [float(x['reward']) for x in MAIN if x['benchmark'] == RB and x['config'] == r['config']]
    exp = [sum(x >= 1 for x in v), sum(.75 <= x < 1 for x in v), sum(0 < x < .75 for x in v), sum(x == 0 for x in v)]
    got = [int(r[k]) for k in ('fully_solved', 'near_miss', 'partial', 'zero')]
    ok(exp == got, f'charts: c9_outcomes_rb {r["config"]} bands {got}, data gives {exp}')
for r in rows('charts/data/c13_native_tokens.csv'):
    b = r['benchmark']
    arm = {'pstack': 'pstack-cc-full', 'HippoStack full team': 'tstack-full', 'gstack (Codex on)': 'gstack-full'}[r['setup']]
    ok(abs(ratio(b, arm) - float(r['tokens_vs_plain'])) < 0.006, f'charts: c13_native_tokens {b} {r["setup"]}')
charts = sorted(f[:-4] for f in os.listdir(os.path.join(BENCH, 'charts')) if f.endswith('.png'))
ok(len(charts) == 30, f'charts: {len(charts)} chart PNGs, expected 30')
for c in charts:
    n = REPORT.count(f'(benchmark/charts/{c}.png)')
    ok(n == 1, f'charts: {c}.png is embedded {n} times in the report, expected once')
    ok(os.path.exists(os.path.join(BENCH, 'charts', c + '.svg')), f'charts: {c}.svg missing')
for i in ['00-cover'] + [f'{k:02d}' for k in range(1, 16)]:
    n = REPORT.count(f'(assets/images/{i}.png)')
    ok(n == 1, f'charts: illustration {i}.png used {n} times, expected once')

# links --------------------------------------------------------------------------------------------------------


def slug(h):
    h = re.sub(r'[`*_]', '', h.strip().lower())
    h = re.sub(r'[^\w\- ]', '', h)
    return h.replace(' ', '-')


md_files = [os.path.join(ROOT, 'README.md'), os.path.join(ROOT, 'TECHNICAL_REPORT.md')]
for d, _, fs in os.walk(BENCH):
    md_files += [os.path.join(d, f) for f in fs if f.endswith('.md')]
for p in md_files:
    text = open(p).read()
    anchors = {slug(m) for m in re.findall(r'^#+\s+(.*)$', text, re.M)}
    links = [m.group(1) for m in re.finditer(r'!?\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)', text)]
    links += re.findall(r'<img[^>]+src="([^"]+)"', text)
    for url in links:
        if re.match(r'^[a-z]+:', url):
            continue
        path, _, frag = url.partition('#')
        if path:
            tgt = os.path.normpath(os.path.join(os.path.dirname(p), path))
            ok(os.path.exists(tgt), f'links: {os.path.relpath(p, ROOT)} -> {url} does not exist')
            if frag and tgt.endswith('.md') and os.path.exists(tgt):
                tanchors = {slug(x) for x in re.findall(r'^#+\s+(.*)$', open(tgt).read(), re.M)}
                ok(frag in tanchors, f'links: {os.path.relpath(p, ROOT)} -> {url} anchor missing')
        elif frag:
            ok(frag in anchors, f'links: {os.path.relpath(p, ROOT)} -> #{frag} anchor missing')

# privacy ------------------------------------------------------------------------------------------------------
pat = re.compile(r'/Users/|/home/[a-z]|/private/tmp|Downloads/|[A-Za-z0-9._%+-]+@(?!anthropic\.com)[A-Za-z0-9.-]+\.(com|org|net|io)\b')
for d, _, fs in os.walk(ROOT):
    if '/.git' in d or 'node_modules' in d:
        continue
    for f in fs:
        if not f.endswith(('.md', '.csv', '.json', '.jsonl', '.py', '.mjs', '.sh', '.txt', '.tsv', '.cff', '.yml', '.svg')):
            continue
        p = os.path.join(d, f)
        if p == os.path.abspath(__file__):
            continue
        for i, line in enumerate(open(p, errors='replace'), 1):
            m = pat.search(line)
            if m and 'noreply@' not in line and 'example' not in line:
                FAIL.append(f'privacy: {os.path.relpath(p, ROOT)}:{i} contains "{m.group(0)}"')
                break

print(f'{N_OK[0]} checks passed, {len(FAIL)} failed')
for f in FAIL:
    print('FAIL', f)
sys.exit(1 if FAIL else 0)
