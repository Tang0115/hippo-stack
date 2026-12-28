#!/usr/bin/env python3
"""DIAGNOSTIC ONLY (exploratory, not preregistered, never an official score): dsl-2.1.0 counterfactual regrades.

Usage: python3 -I dsl_counterfactuals.py <research_dir>

Writes
  data/dsl_counterfactuals.csv              config, original_reward, gate_reverted_reward, fixed_test_reward, notes
  charts/c6_dsl_counterfactuals.svg / .png  grid: patches x three conditions, 0/1 per cell (style of charts.py)
  charts/data/c6_dsl_counterfactuals.csv    the numbers the chart shows
  derived/dsl_regrade_b_effect.md           RoadmapBench means vs plain if dsl-2.1.0 were scored by regrade B (diagnostic)

Conditions
  original  the official grade: original patch, original hidden test. Read from data/runs_main.csv (reward, or
            first_try_reward for the set-aside first try) and checked against the values transcribed below.
  A         gate line undone: the patch with only its change to the `QueryDsl::distinct_on` feature gate in
            diesel/src/query_dsl/mod.rs reverted (postgres_backend back to postgres), original hidden test.
            Gate-revert script v2 (drops hunks that are left with context lines only). Only patches that change the
            gate line are regraded; the v4g and v4j patches do not change it, so A does not apply to them.
  B         fixed test: the original patch against a copy of the hidden test that calls
            `DistinctOnDsl::distinct_on(users::table, ...)` in fully qualified form (14 changed lines).
  Controls  plain's patch passed unchanged through the A pipeline (checks the pipeline adds no pass);
            gold and empty patches under B (checks the fixed test still separates right from wrong).

Source of the A and B values: the regrade records of 2026-12-26 (working copies outside research/; to be copied in
before publication, like the other analysis reports). They are transcribed here, not computed.
"""
import csv, os, sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)  # -I leaves the script dir off sys.path; appended (numbers.py was renamed make_numbers.py in the public tree)
from charts import NAME, COLOR, INK, INK2, GRID, SEQ, save, titles  # noqa: E402  (same palette and conventions)

TASK = 'dsl-2.1.0'
NA = None  # not applicable / not run

# (row id, config in runs_main.csv, use first try?, expected original, A, B, notes)
ROWS = [
    ('plain', 'plain', False, 0, 1, 1, 'Opus-written patch; changes the gate line'),
    ('plain-parallel', 'plain-parallel', False, 0, 1, 1,
     'Opus-written patch; changes the gate line. A: revert script v1 left an all-context hunk, git apply rejected the '
     'patch and the patch --fuzz fallback half-applied it (harness fault, score 0 not used); v2 regrade after git apply '
     '--check passed'),
    ('pstack', 'pstack', False, 0, 1, 1, 'Opus-written patch; changes the gate line'),
    ('gstack', 'gstack', False, 0, 1, 1, 'Opus-written patch (official cap rerun); changes the gate line'),
    ('tstack-v4g', 'tstack-v4g', False, 1, NA, 1, 'Haiku-written patch; does not change the gate line, so A does not apply'),
    ('tstack-v4g-opus', 'tstack-v4g-opus', False, 0, 1, 1, 'Opus-written patch (official cap rerun); changes the gate line'),
    ('tstack-v4g-opus (first try)', 'tstack-v4g-opus', True, 0, 1, 1,
     'Set-aside capped first try, not an official score; Opus-written; changes the gate line. A: same v1 script fault '
     'as plain-parallel; v2 regrade after git apply --check passed'),
    ('tstack-v4j', 'tstack-v4j', False, 1, NA, 1, 'Sonnet-written patch; does not change the gate line, so A does not apply'),
    ('tstack-v4k', 'tstack-v4k', False, 0, 1, 1, 'Opus-written patch (Opus developer); changes the gate line'),
]
CONTROLS = [
    ('control: plain patch unchanged', NA, 0, NA, 'plain\'s original patch passed through the A pipeline without the revert'),
    ('control: gold patch', 1, NA, 1, 'reference solution; original = preregistered grader check'),
    ('control: empty patch', 0, NA, 0, 'no change; original = preregistered grader check'),
]
COLS = ['Official score\noriginal patch, original test', 'Diagnostic A\ngate line undone, original test',
        'Diagnostic B\noriginal patch, fixed test']


def official(runs, config, first_try):
    r = next(x for x in runs if x['benchmark'] == 'RoadmapBench' and x['task'] == TASK and x['config'] == config)
    v = r['first_try_reward'] if first_try else r['reward']
    return int(float(v))


def label(row_id):
    base = row_id.split(' (')[0]
    return NAME.get(base, base) + (' (first try)' if row_id.endswith('(first try)') else '')


def main(out):
    runs = list(csv.DictReader(open(f'{out}/data/runs_main.csv')))
    table = []
    for rid, cfg, ft, exp, a, b, note in ROWS:
        got = official(runs, cfg, ft)
        assert got == exp, f'{rid}: runs_main.csv says {got}, transcription says {exp}'
        table.append([rid, got, a, b, note])
    table += [[rid, o, a, b, note] for rid, o, a, b, note in CONTROLS]
    fmt = lambda v: '' if v is None else v
    os.makedirs(f'{out}/data', exist_ok=True)
    with open(f'{out}/data/dsl_counterfactuals.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['config', 'original_reward', 'gate_reverted_reward', 'fixed_test_reward', 'notes'])
        w.writerows([[r[0], fmt(r[1]), fmt(r[2]), fmt(r[3]), r[4]] for r in table])

    # chart: one row per patch, three condition columns; controls below a rule
    n = len(table)
    gap = 0.6
    fig, ax = plt.subplots(figsize=(11.5, 0.5 * n + 2.2))
    ypos = []
    for i in range(n):
        y = n - 1 - i + (gap if i < len(ROWS) else 0)
        ypos.append(y)
    for i, r in enumerate(table):
        y = ypos[i]
        for j, v in enumerate(r[1:4]):
            x = j + (0.15 if j else 0)  # small gap between the official column and the diagnostic columns
            if v is None:
                fill, txt, tc, ec = '#ffffff', 'not applicable' if i < len(ROWS) else 'not run', INK2, GRID
            elif v >= 1:
                fill, txt, tc, ec = SEQ[5], '1  pass', 'white', 'none'
            else:
                fill, txt, tc, ec = '#d9d9d9', '0  fail', INK, 'none'
            ax.add_patch(plt.Rectangle((x, y), 0.94, 0.84, facecolor=fill, edgecolor=ec, linewidth=1))
            ax.text(x + 0.47, y + 0.42, txt, ha='center', va='center', fontsize=11.5, color=tc)
        # row label with the configuration's colour swatch (grey for controls)
        rid = r[0]
        sw = COLOR.get(rid.split(' (')[0], '#b3b3b3')
        ax.add_patch(plt.Rectangle((-0.16, y + 0.27), 0.09, 0.3, facecolor=sw, edgecolor='none', clip_on=False))
        ax.text(-0.22, y + 0.42, label(rid) if i < len(ROWS) else rid.replace('control: ', 'Control: '),
                ha='right', va='center', fontsize=12, color=INK if i < len(ROWS) else INK2)
    ax.axhline(len(CONTROLS) + gap / 2, xmin=0, xmax=1, color=GRID, linewidth=1.2)
    top = ypos[0] + 0.84
    for j, c in enumerate(COLS):
        x = j + (0.15 if j else 0)
        ax.text(x + 0.47, top + 0.15, c, ha='center', va='bottom', fontsize=11.5, color=INK, linespacing=1.25)
    ax.text(0.47, top + 1.4, 'OFFICIAL', ha='center', va='bottom', fontsize=10.5, color=INK2, weight='bold')
    ax.text(1.15 + 0.97, top + 1.4, 'DIAGNOSTIC (exploratory, never an official score)', ha='center', va='bottom',
            fontsize=10.5, color=INK2, weight='bold')
    ax.set_xlim(0, 3.15)
    ax.set_ylim(0, top + 1.9)
    ax.axis('off')
    titles(fig, 'dsl-2.1.0 diagnostic: all 7 Opus-written patches scored 0, and all 7 pass both regrades',
           'RoadmapBench task dsl-2.1.0 · 9 patches (8 official runs + 1 set-aside first try) and 3 controls · '
           'cell = reward, 1 = every hidden test passes (first-try row: set-aside grade, not official)',
           'A: only the patch\'s change to the QueryDsl::distinct_on feature gate undone (postgres_backend back to postgres); '
           'revert script v2. B: hidden-test copy that calls DistinctOnDsl::distinct_on\n'
           'in fully qualified form (14 changed lines). v4g and v4j never changed the gate line, so A does not apply. '
           'Official scores are unchanged. 15 exploratory repeats (5 each, plain / v4g / v4g-opus): see data/dsl_repeats.csv.')
    save(fig, out, 'c6_dsl_counterfactuals', [[r[0], fmt(r[1]), fmt(r[2]), fmt(r[3])] for r in table],
         ['config', 'original_reward', 'gate_reverted_reward', 'fixed_test_reward'])

    # diagnostic effect on the RoadmapBench comparison if dsl-2.1.0 were scored by regrade B
    heat = list(csv.DictReader(open(f'{out}/charts/data/c5_heatmap_rb.csv')))
    arms = [k for k in heat[0] if k != 'task']
    b = {r[0]: r[3] for r in table[:len(ROWS)] if '(first try)' not in r[0]}
    cost = {}
    for r in runs:
        if r['benchmark'] == 'RoadmapBench' and r['graded'] == 'True':
            cost[r['config']] = cost.get(r['config'], 0) + float(r['est_cost_usd'])
    lines = ['DIAGNOSTIC ONLY (exploratory). RoadmapBench, all 19 tasks, with dsl-2.1.0 scored by regrade B '
             '(original patch, fixed test) instead of the official grade. Official scores are in NUMBERS.md.', '',
             '| Configuration | Mean reward, official | Mean reward, dsl-2.1.0 by B | Diff vs plain, official | Diff vs plain, dsl-2.1.0 by B | Solved, official | Solved, dsl-2.1.0 by B | Est. $/solve, dsl-2.1.0 by B |',
             '|---|---|---|---|---|---|---|---|']
    def stats(use_b):
        m, s = {}, {}
        for a in arms:
            v = [float(r[a]) if not (use_b and r['task'] == TASK) else float(b[a]) for r in heat]
            m[a], s[a] = sum(v) / len(v), sum(1 for x in v if x >= 1)
        return m, s
    m0, s0 = stats(False)
    m1, s1 = stats(True)
    for a in arms:
        d0 = '–' if a == 'plain' else f'{m0[a] - m0["plain"]:+.3f}'
        d1 = '–' if a == 'plain' else f'{m1[a] - m1["plain"]:+.3f}'
        lines.append(f'| {a} | {m0[a]:.3f} | {m1[a]:.3f} | {d0} | {d1} | {s0[a]}/19 | {s1[a]}/19 | ${cost[a] / s1[a]:.2f} |')
    lines += ['', 'Calculated by analysis/dsl_counterfactuals.py from charts/data/c5_heatmap_rb.csv, data/runs_main.csv '
              '(est_cost_usd, an estimate at API list prices) and data/dsl_counterfactuals.csv.']
    os.makedirs(f'{out}/derived', exist_ok=True)
    open(f'{out}/derived/dsl_regrade_b_effect.md', 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('written: data/dsl_counterfactuals.csv, charts/c6_dsl_counterfactuals.{svg,png}, '
          'charts/data/c6_dsl_counterfactuals.csv, derived/dsl_regrade_b_effect.md')


if __name__ == '__main__':
    main(sys.argv[1])
