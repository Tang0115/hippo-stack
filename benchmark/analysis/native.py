#!/usr/bin/env python3
"""Native ("as designed") arms: data set and tables, reported separately from the preregistered comparison.

Usage: python3 -P native.py --dump FILE [--corrected CSV] [--codex-check FILE] [--out DIR]
  --dump       JSONL from the VM run folders (native_dump.sh): one {"folder", "run", "grade", "codex_tokens"} per native run
               folder still in runs56/ or rb-runs56/ (the 196 usage-limit attempts were moved to invalid-limit/ first)
  --corrected  optional CSV (bench,short,arm,reward) of corrected grades (idle regrades that agreed twice)
  --codex-check optional cxchk.sh output ("<folder>/<run> hits=N endedBy=X" per graded gstack-full run); runs with
               hits > 0 (Codex hit its usage limit during the run) are left out, as limit-hit runs are
  --out        research dir; writes data/runs_native.csv and derived/native_tables.md

Rules:
  - arms: plain-full, gstack-full, pstack-cc-full, tstack-full (all on the VM);
  - a run counts when endedBy is not 'infra', its lastResult is not a usage-limit message, it has a grade.json, and (for
    gstack-full) its Codex sessions show no usage-limit hit;
  - solved = corrected reward >= 1 when a corrected grade exists, else official reward >= 1; both are kept;
  - costs are ESTIMATES at API list prices (usd() from build_data.py); Codex tokens are on the owner's ChatGPT plan and are
    reported as a count only;
  - paired comparisons vs plain-full on tasks where both are graded: exact McNemar on solved, mean reward difference with a
    task bootstrap (seed 20261226, 4000 resamples). Exploratory: not part of the preregistered primary analysis.
"""
import argparse, csv, json, os, random, re, sys
from collections import defaultdict
from statistics import mean, median

from scipy import stats as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_data import usd, rd  # noqa: E402

ARMS = ['plain-full', 'gstack-full', 'pstack-cc-full', 'tstack-full']
# Claude Code's own short limit line only: a task's own text can mention "usage limits".
LIM = re.compile(r"hit your (weekly|session|daily|usage)? ?limit|limit · resets|^Claude AI usage limit reached", re.I)


def jl(path):
    return [json.loads(l) for l in open(path) if l.strip()] if os.path.exists(path) else []


def codex_hits(path):
    hit = set()
    for l in open(path) if path else []:
        m = re.match(r'(\S+) hits=(\d+)', l)
        if m and int(m.group(2)) > 0: hit.add(m.group(1))
    return hit


def load(dump, corrected, cx_hit=frozenset()):
    rows = []
    for d in jl(dump):
        r, g = d.get('run') or {}, d.get('grade') or {}
        if d['folder'] in cx_hit:
            print(f"left out (Codex hit its usage limit during the run): {d['folder']}", file=sys.stderr); continue
        if r.get('arm') not in ARMS or not g or r.get('endedBy') == 'infra' or (len(r.get('lastResult') or '') < 300 and LIM.search(r.get('lastResult') or '')):
            continue
        folder = d['folder'].split('/')[0]; bname = 'RoadmapBench' if folder.startswith('rb-') else 'SWE-Bench Pro'
        folder = 'rb-runs56' if folder.startswith('rb-') else 'runs56'  # Codex-lane folders (runs56-cx) count as their benchmark
        off = g.get('reward'); cor = corrected.get((folder, r['short'], r['arm']), off)
        t = r['tokens']['agent']
        rows.append({'bench': bname, 'task': r['short'], 'arm': r['arm'], 'reward_official': off, 'reward': cor,
                     'solved': int((cor or 0) >= 1), 'corrected': int(cor != off), 'endedBy': r['endedBy'],
                     'wall_min': round(r['wallMs'] / 6e4, 1),
                     'tokens_m': round(sum(t.get(k, 0) for k in ('input', 'output', 'cacheRead', 'cacheWrite')) / 1e6, 2),
                     'est_cost_usd': round(usd(r), 2), 'codex_tokens': d.get('codex_tokens', ''),
                     'subagents': r.get('subagentFiles'), 'captured_from': r.get('capturedFrom', 'checkout'), 'lane': 'codex' if '-cx/' in d['folder'] else 'main', 'grade_min': round((g.get('gradeMs') or 0) / 6e4, 1), 'at': r['at']})
    return rows


def boot_diff(pairs, seed=20261226, n=4000):
    rng = random.Random(seed); d = [a - b for a, b in pairs]
    if not d: return (float('nan'),) * 3
    bs = sorted(mean(rng.choice(d) for _ in d) for _ in range(n))
    return mean(d), bs[int(.025 * n)], bs[int(.975 * n) - 1]


def tables(rows):
    out = ['# Native ("as designed") arms: results', '',
           'Exploratory, reported separately from the preregistered comparison. Corrected grades are primary (idle regrades '
           'that agreed twice); official grades in data/runs_native.csv. Costs are estimated API-equivalent; Codex tokens '
           'are on the owner\'s ChatGPT plan.', '']
    for bname in ('SWE-Bench Pro', 'RoadmapBench'):
        R = defaultdict(dict)
        for r in rows:
            if r['bench'] == bname: R[r['task']][r['arm']] = r
        full = sorted(t for t in R if all(a in R[t] for a in ARMS))
        out += [f'## {bname}: {len(full)} tasks with all four arms graded', '',
                '| Arm | Solved | Mean reward | Mean tokens (M) | Median wall (min) | Est. cost per solve | vs plain-full: solved diff (McNemar p) | mean reward diff [95% CI] |',
                '|---|---|---|---|---|---|---|---|']
        for a in ARMS:
            s = sum(R[t][a]['solved'] for t in full); mr = mean(R[t][a]['reward'] or 0 for t in full) if full else 0
            tk = mean(R[t][a]['tokens_m'] for t in full) if full else 0; wm = median(R[t][a]['wall_min'] for t in full) if full else 0
            cost = sum(R[t][a]['est_cost_usd'] for t in full); cps = f'${cost / s:.2f}' if s else '-'
            if a == 'plain-full':
                cmp1 = cmp2 = '-'
            else:
                b_ = sum(R[t][a]['solved'] and not R[t]['plain-full']['solved'] for t in full)
                c_ = sum(R[t]['plain-full']['solved'] and not R[t][a]['solved'] for t in full)
                p = st.binomtest(min(b_, c_), b_ + c_, .5).pvalue if b_ + c_ else 1.0
                cmp1 = f'+{b_} / -{c_} (p={p:.2f})'
                m, lo, hi = boot_diff([(R[t][a]['reward'] or 0, R[t]['plain-full']['reward'] or 0) for t in full])
                cmp2 = f'{m:+.3f} [{lo:+.3f}, {hi:+.3f}]'
            out.append(f'| {a} | {s}/{len(full)} | {mr:.3f} | {tk:.1f} | {wm:.0f} | {cps} | {cmp1} | {cmp2} |')
        # Pairwise (stopping rule, PREREG Dec 27 18:30Z): each arm against plain-full on every task where both are graded.
        out += ['', f'### {bname}: each arm against plain-full, on the tasks where both are graded', '',
                '| Arm | Paired tasks | Arm solved | Plain solved | Arm only / plain only (McNemar p) | Mean reward diff [95% CI] | Tokens vs plain | Est. cost per solve (arm / plain) |',
                '|---|---|---|---|---|---|---|---|']
        for a in ARMS[1:]:
            P = sorted(t for t in R if a in R[t] and 'plain-full' in R[t])
            if not P:
                continue
            sa = sum(R[t][a]['solved'] for t in P); sp = sum(R[t]['plain-full']['solved'] for t in P)
            b_ = sum(R[t][a]['solved'] and not R[t]['plain-full']['solved'] for t in P)
            c_ = sum(R[t]['plain-full']['solved'] and not R[t][a]['solved'] for t in P)
            p = st.binomtest(min(b_, c_), b_ + c_, .5).pvalue if b_ + c_ else 1.0
            m, lo, hi = boot_diff([(R[t][a]['reward'] or 0, R[t]['plain-full']['reward'] or 0) for t in P])
            ta = sum(R[t][a]['tokens_m'] for t in P); tp = sum(R[t]['plain-full']['tokens_m'] for t in P)
            ca = sum(R[t][a]['est_cost_usd'] for t in P); cp = sum(R[t]['plain-full']['est_cost_usd'] for t in P)
            out.append(f"| {a} | {len(P)} | {sa} | {sp} | {b_} / {c_} (p={p:.2f}) | {m:+.3f} [{lo:+.3f}, {hi:+.3f}] | "
                       f"{ta / tp if tp else float('nan'):.1f}x | {'$%.2f' % (ca / sa) if sa else '-'} / {'$%.2f' % (cp / sp) if sp else '-'} |")
        dis = [t for t in full if len({R[t][a]['solved'] for a in ARMS}) > 1]
        if dis:
            out += ['', 'Tasks where the arms disagree (corrected reward):', '']
            out += [f'- {t}: ' + ', '.join(f"{a} {R[t][a]['reward']:.2f}" for a in ARMS) for t in dis]
        out.append('')
    return '\n'.join(out) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump', required=True); ap.add_argument('--corrected'); ap.add_argument('--codex-check'); ap.add_argument('--out', default='.')
    a = ap.parse_args()
    corrected = {}
    if a.corrected:
        for r in csv.DictReader(open(a.corrected)):
            corrected[(r['bench'], r['short'], r['arm'])] = float(r['reward'])
    rows = load(a.dump, corrected, codex_hits(a.codex_check))
    os.makedirs(f'{a.out}/data', exist_ok=True); os.makedirs(f'{a.out}/derived', exist_ok=True)
    with open(f'{a.out}/data/runs_native.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ['bench'])
        w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r['bench'], r['task'], r['arm'])))
    open(f'{a.out}/derived/native_tables.md', 'w').write(tables(rows))
    print(f'{len(rows)} native rows; wrote data/runs_native.csv and derived/native_tables.md')


if __name__ == '__main__':
    main()
