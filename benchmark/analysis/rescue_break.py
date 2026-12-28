"""Rescued / broken tasks per configuration, paired against plain Claude Code on the SAME model.

rescued = plain (same model) not solved, configuration solved; broken = plain solved, configuration not solved.
"Solved" = reward >= 1 (the official pass). For RoadmapBench the partial-credit change is also reported.

Inputs:
  --main  data/runs_main.csv                (Opus counted runs; final)
  --grades FILE ...                          grade dumps ('##bench56' / '##rb-bench56' headers, then grades.jsonl lines),
                                             one per machine; later lines win for the same (task, config)
  --complexity cx.json                       gold-patch size per task (lines added + deleted), for the complexity split
  --out DIR                                  research dir; writes data/rescue_break.csv and data/rescue_break_summary.json

Model families: Opus 5.6 = plain, plain-parallel, pstack, pstack-cc, gstack, tstack-v4g-opus (all pinned to Opus).
Haiku 5.5 / Sonnet 5.6 = the *-haiku / *-sonnet arms (every role pinned). tstack-v4g, v4j, v4k use several real models
(Fable, Opus, Sonnet, Haiku); they have no same-model plain, so they are reported against plain Opus and marked "mixed".
Runs with a model-pin violation (see build_small.py) are dropped from the primary view.
Run with python3 -I.
"""
import argparse, csv, json, os, re, statistics

PIN_VIOLATIONS = {('SWE-Bench Pro', 'navidrome-874b17b8', 'pstack-cc-haiku'),   # 18 requests served by claude-opus-5
                  ('SWE-Bench Pro', 'element-web-ecfd1736', 'pstack-cc-haiku')}  # 58 requests served by claude-opus-5
BENCH = {'bench56': 'SWE-Bench Pro', 'rb-bench56': 'RoadmapBench'}
OPUS = ['plain-parallel', 'pstack', 'pstack-cc', 'gstack', 'tstack-v4g-opus']
MIXED = ['tstack-v4g', 'tstack-v4j', 'tstack-v4k']
SMALL = ['tstack', 'pstack-cc', 'pstack', 'gstack']   # pstack-<m> = Cursor source tree (superseded by pstack-cc-<m>)


def short_of(key):
    kind, name = key.split(':', 1)
    if kind == 'rb':
        return 'RoadmapBench', name.replace('-roadmap', '')
    m = re.match(r'instance_[^_]+__(.+?)-([0-9a-f]{40})', name)
    repo = m.group(1).split('__')[-1]
    return 'SWE-Bench Pro', f'{repo}-{m.group(2)[:8]}'


def load(args):
    R = {}  # (bench, task, config) -> reward
    for r in csv.DictReader(open(args.main)):
        if r['graded'] == 'True':
            R[(r['benchmark'], r['task'], r['config'])] = float(r['reward'])
    # Dec 27: the final build reads data/runs_small.csv (machine split, pin violations and corrected grades applied
    # by build_small.py) instead of raw grade dumps.
    if args.small:
        for r in csv.DictReader(open(args.small)):
            if r['pin_violation'] == '0':
                R[(r['benchmark'], r['task'], r['config'])] = float(r['reward'])
    for f in args.grades or []:
        b = None
        for line in open(f):
            line = line.strip()
            if line.startswith('##'):
                b = BENCH[line[2:]]
                continue
            if not line:
                continue
            g = json.loads(line)
            if g['arm'].endswith(('-haiku', '-sonnet')):
                R[(b, g['short'], g['arm'])] = float(g['reward'])
            elif g['arm'] == 'pstack-cc':
                R[(b, g['short'], 'pstack-cc')] = float(g['reward'])
    for k in PIN_VIOLATIONS:
        R.pop(k, None)
    return R


def pairs():
    for c in OPUS:
        yield 'Opus 5.6', c, c, 'plain'
    for c in MIXED:
        yield 'mixed (vs plain Opus)', c, c, 'plain'
    for m, mm in [('haiku', 'Haiku 5.5'), ('sonnet', 'Sonnet 5.6')]:
        for c in SMALL:
            yield mm, (c + '-cursor-tree' if c == 'pstack' else c), f'{c}-{m}', f'plain-{m}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--main', required=True); ap.add_argument('--grades', nargs='+'); ap.add_argument('--small')
    ap.add_argument('--complexity', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    R = load(a)
    cx = {}
    for k, v in json.load(open(a.complexity)).items():
        b, t = short_of(k)
        cx[(b, t)] = v['add'] + v['dele']
    med = {b: statistics.median([v for (bb, _), v in cx.items() if bb == b and any(k[0] == b and k[1] == _ for k in R)])
           for b in BENCH.values()}
    rows, summ = [], []
    for model, label, arm, base in pairs():
        for b in BENCH.values():
            tasks = sorted({t for (bb, t, c) in R if bb == b and c == arm and (bb, t, base) in R})
            if not tasks:
                continue
            res = {'model': model, 'config': label, 'arm': arm, 'baseline': base, 'benchmark': b, 'paired_tasks': len(tasks)}
            for half in ('all', 'smaller', 'larger'):
                ts = [t for t in tasks if half == 'all' or ((cx.get((b, t), 0) <= med[b]) == (half == 'smaller'))]
                resc = [t for t in ts if R[(b, t, arm)] >= 1 > R[(b, t, base)]]
                brk = [t for t in ts if R[(b, t, base)] >= 1 > R[(b, t, arm)]]
                res[half] = {'n': len(ts), 'rescued': len(resc), 'broken': len(brk), 'net': len(resc) - len(brk),
                             'plain_solved': sum(R[(b, t, base)] >= 1 for t in ts),
                             'config_solved': sum(R[(b, t, arm)] >= 1 for t in ts),
                             'reward_diff_sum': round(sum(R[(b, t, arm)] - R[(b, t, base)] for t in ts), 3),
                             'rescued_tasks': resc, 'broken_tasks': brk}
            for t in tasks:
                o = ('rescued' if R[(b, t, arm)] >= 1 > R[(b, t, base)] else
                     'broken' if R[(b, t, base)] >= 1 > R[(b, t, arm)] else 'same')
                rows.append({'benchmark': b, 'task': t, 'model': model, 'config': label, 'arm': arm, 'baseline': base,
                             'config_reward': R[(b, t, arm)], 'baseline_reward': R[(b, t, base)], 'outcome': o,
                             'gold_lines_changed': cx.get((b, t), ''),
                             'size_half': 'smaller' if cx.get((b, t), 0) <= med[b] else 'larger'})
            summ.append(res)
    os.makedirs(os.path.join(a.out, 'data'), exist_ok=True)
    with open(os.path.join(a.out, 'data', 'rescue_break.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    json.dump({'note': 'Paired against plain on the same model. solved = reward >= 1. Complexity halves split at the '
                       'median gold-patch size (lines added + deleted) of the graded tasks in each benchmark.',
               'median_gold_lines': med, 'pairs': summ},
              open(os.path.join(a.out, 'data', 'rescue_break_summary.json'), 'w'), indent=1)
    for s in summ:
        x = s['all']
        print(f"{s['benchmark'][:3]} {s['model'][:10]:10} {s['config']:20} n={x['n']:2} plain {x['plain_solved']:2} "
              f"cfg {x['config_solved']:2} rescued {x['rescued']} broken {x['broken']} net {x['net']:+d} "
              f"dR {x['reward_diff_sum']:+.2f} | small-half net {s['smaller']['net']:+d} large-half net {s['larger']['net']:+d}")


if __name__ == '__main__':
    main()
