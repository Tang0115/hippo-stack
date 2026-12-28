#!/usr/bin/env python3
"""Cheap-first routing simulation from recorded runs (exploratory analysis, not part of the preregistered evaluation).

Usage: python3 -I routing.py <res_dir> <out_dir>   (reads <out_dir>/data/runs_main.csv written by build_data.py and the
raw runs rows in <res_dir> for each run's final report text). Writes <out_dir>/data/routing.json.

Strategy simulated: run the cheap configuration; if the escalation signal fires, run plain Claude Code from scratch
(sequential restart; the recorded plain run stands in for it). Time is serial (cheap + plain). Signals:
  oracle      - the hidden tests say the cheap run failed (not available in practice; an upper bound)
  cap         - the cheap run hit the time cap
  cap_or_gaps - cap, or the cheap run's final report contains a phrase admitting unfinished work (REGEX below)
  always / never - the two extremes
Sensitivity variants drop tasks whose grading is disputed (dsl-2.1.0: one feature-gate line decides the score; see the
dsl report) or broken (plr-1.0.0: no patch can score).
"""
import csv, json, re, sys

REGEX = re.compile(r"\b(not (yet )?(done|finished|complete|implemented|working)|incomplete|unfinished|could not|couldn't|"
                   r"unable to|(tests?|build) (still )?fail|failing tests?|remaining work|left to do|not (fully )?verified)\b", re.I)


def main(res, out):
    rows = list(csv.DictReader(open(f'{out}/data/runs_main.csv')))
    report = {}
    for b, name in (('bench56', 'SWE-Bench Pro'), ('rb-bench56', 'RoadmapBench')):
        for l in open(f'{res}/{b}-runs.jsonl'):
            r = json.loads(l)
            report[(name, r['short'], r['arm'])] = r.get('lastResult') or ''
    by = {(x['benchmark'], x['task'], x['config']): x for x in rows if x['graded'] == 'True'}
    result = {'method': __doc__.strip(), 'regex': REGEX.pattern, 'cases': {}}
    for bench in ('SWE-Bench Pro', 'RoadmapBench'):
        for cheap in ('tstack-v4g', 'tstack-v4j'):
            for variant, drop in (('all tasks', set()), ('without dsl-2.1.0', {'dsl-2.1.0'}),
                                  ('without dsl-2.1.0 and plr-1.0.0', {'dsl-2.1.0', 'plr-1.0.0'})):
                if bench == 'SWE-Bench Pro' and variant != 'all tasks':
                    continue
                T = sorted({t for (bb, t, a) in by if bb == bench and a == cheap and (bb, t, 'plain') in by} - drop)
                case = {'tasks': len(T), 'plain_alone': {
                    'solved': sum(int(by[(bench, t, 'plain')]['solved']) for t in T),
                    'cost': sum(float(by[(bench, t, 'plain')]['est_cost_usd']) for t in T),
                    'min_per_task': sum(float(by[(bench, t, 'plain')]['wall_min']) for t in T) / len(T)}}
                case['cheap_alone'] = {'solved': sum(int(by[(bench, t, cheap)]['solved']) for t in T),
                                       'cost': sum(float(by[(bench, t, cheap)]['est_cost_usd']) for t in T)}
                sig = {
                    'oracle': lambda c, t: c['solved'] == '0',
                    'never': lambda c, t: False,
                    'always': lambda c, t: True,
                    'cap': lambda c, t: c['ended_by'] == 'cap',
                    'cap_or_gaps': lambda c, t: c['ended_by'] == 'cap' or bool(REGEX.search(report.get((bench, t, cheap), ''))),
                }
                for sname, f in sig.items():
                    tp = fp = fn = tn = solved = 0
                    cost = mins = 0.0
                    for t in T:
                        c, p = by[(bench, t, cheap)], by[(bench, t, 'plain')]
                        fail = c['solved'] == '0'
                        esc = f(c, t)
                        cost += float(c['est_cost_usd'])
                        mins += float(c['wall_min'])
                        if esc:
                            cost += float(p['est_cost_usd'])
                            mins += float(p['wall_min'])
                        tp += esc and fail
                        fp += esc and not fail
                        fn += (not esc) and fail
                        tn += (not esc) and not fail
                        solved += (c['solved'] == '1') or (esc and p['solved'] == '1')
                    case[sname] = {'escalated': tp + fp, 'solved': solved, 'cost': cost, 'cost_per_solve': cost / solved if solved else None,
                                   'min_per_task_serial': mins / len(T), 'true_pos': tp, 'false_pos': fp, 'false_neg': fn, 'true_neg': tn,
                                   'precision': tp / (tp + fp) if tp + fp else None, 'recall': tp / (tp + fn) if tp + fn else None}
                # report reliability: does the cheap run's final report claim success while it failed?
                result['cases'][f'{bench} | start {cheap} -> plain | {variant}'] = case
    json.dump(result, open(f'{out}/data/routing.json', 'w'), indent=1)
    for k, c in result['cases'].items():
        print(k, '| plain', c['plain_alone']['solved'], '/', c['tasks'], f"${c['plain_alone']['cost']:.2f}")
        for s in ('oracle', 'cap', 'cap_or_gaps', 'never'):
            x = c[s]
            print(f"   {s:12} esc {x['escalated']:2} solved {x['solved']:2} ${x['cost']:.2f} {x['min_per_task_serial']:.0f}min TP{x['true_pos']} FP{x['false_pos']} FN{x['false_neg']} prec {x['precision']} rec {x['recall']}")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
