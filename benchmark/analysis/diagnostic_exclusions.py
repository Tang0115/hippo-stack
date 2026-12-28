#!/usr/bin/env python3
"""DIAGNOSTIC ONLY (not official, not preregistered): RoadmapBench mean paired reward difference vs plain Claude Code,
recomputed with the tasks whose grading the analysis found defective removed one at a time.

Official scores stay as in NUMBERS.md. This only shows how much the flawed tasks move the comparison.

Usage: python3 -I diagnostic_exclusions.py <research_dir>
Reads charts/data/c5_heatmap_rb.csv (reward per task and configuration; empty = not yet graded).
"""
import csv, sys

EXCLUSIONS = [(), ('dsl-2.1.0',), ('dsl-2.1.0', 'plr-1.0.0'), ('dsl-2.1.0', 'plr-1.0.0', 'mko-3.0.0')]


def main(out):
    rows = list(csv.DictReader(open(f'{out}/charts/data/c5_heatmap_rb.csv')))
    arms = [k for k in rows[0] if k not in ('task', 'plain')]
    print('| Tasks removed | ' + ' | '.join(arms) + ' |')
    print('|' + '---|' * (len(arms) + 1))
    for excl in EXCLUSIONS:
        cells = []
        for a in arms:
            d = [float(r[a]) - float(r['plain']) for r in rows if r['task'] not in excl and r[a] and r['plain']]
            cells.append(f'{sum(d) / len(d):+.3f} (n={len(d)})')
        print(f"| {', '.join(excl) or 'none (official set)'} | " + ' | '.join(cells) + ' |')


if __name__ == '__main__':
    main(sys.argv[1])
