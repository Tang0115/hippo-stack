#!/usr/bin/env python3
"""Task-size indicators for the complexity analysis. Counts only: no task, solution or test content is copied.

Usage: python3 -I task_complexity.py <swe_tasks_dir> <rb_data_dir> <out_csv>
  swe_tasks_dir: SWE-bench_Pro-os/v2/tasks (one folder per instance, with solution/)
  rb_data_dir:   RoadmapBench task folders (<task>-roadmap/ with solution/changes.patch, solution/new_files/, tests/)
Columns: benchmark, task (short name as in data/runs_*.csv), gold_lines_added, gold_lines_deleted, gold_lines_changed,
gold_files, test_files, instruction_words.
- SWE-Bench Pro: the gold patch is the diff in solution/; files = 'diff --git' headers.
- RoadmapBench: changes.patch plus every file under solution/new_files (all its lines count as added, each file once).
- test_files: number of files under tests/ (hidden tests: only counted). instruction_words: length of the task text.
Gold-patch size is a rough proxy for complexity: it measures how much the reference solution changed, not how hard the
change was to find, and generated, vendored or test-fixture files inflate it.
"""
import csv, os, re, sys


def diff_counts(txt):
    a = d = 0
    files = set()
    for line in txt.splitlines():
        if line.startswith('diff --git'):
            files.add(line.split(' b/')[-1])
        elif line.startswith('+') and not line.startswith('+++'):
            a += 1
        elif line.startswith('-') and not line.startswith('---'):
            d += 1
    return a, d, len(files)


def nfiles(p):
    return sum(len(fs) for _, _, fs in os.walk(p)) if os.path.isdir(p) else 0


def words(p):
    return len(open(p, errors='ignore').read().split()) if os.path.exists(p) else ''


def main(swe, rb, out):
    rows = []
    for t in sorted(os.listdir(swe)):
        m = re.match(r'instance_[^_]+__(.+?)-([0-9a-f]{40})', t)
        if not m:
            continue
        sd = os.path.join(swe, t, 'solution')
        txt = ''.join(open(os.path.join(sd, f), errors='ignore').read() for f in sorted(os.listdir(sd))
                      if os.path.isfile(os.path.join(sd, f))) if os.path.isdir(sd) else ''
        a, d, n = diff_counts(txt)
        rows.append(['SWE-Bench Pro', f'{m.group(1)}-{m.group(2)[:8]}', a, d, a + d, n,
                     nfiles(os.path.join(swe, t, 'tests')), words(os.path.join(swe, t, 'instruction.md'))])
    for t in sorted(os.listdir(rb)):
        sd = os.path.join(rb, t, 'solution')
        if not t.endswith('-roadmap') or not os.path.isdir(sd):
            continue
        p = os.path.join(sd, 'changes.patch')
        a, d, n = diff_counts(open(p, errors='ignore').read()) if os.path.exists(p) else (0, 0, 0)
        for r, _, fs in os.walk(os.path.join(sd, 'new_files')):
            for f in fs:
                n += 1
                a += sum(1 for _ in open(os.path.join(r, f), errors='ignore'))
        rows.append(['RoadmapBench', t[:-len('-roadmap')], a, d, a + d, n,
                     nfiles(os.path.join(rb, t, 'tests')), words(os.path.join(rb, t, 'instruction.md'))])
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['benchmark', 'task', 'gold_lines_added', 'gold_lines_deleted', 'gold_lines_changed', 'gold_files',
                    'test_files', 'instruction_words'])
        w.writerows(rows)
    print(out, len(rows), 'tasks')


if __name__ == '__main__':
    main(*sys.argv[1:4])
