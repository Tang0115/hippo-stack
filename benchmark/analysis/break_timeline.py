#!/usr/bin/env python3
"""Compact timeline of a run for the break analysis (diagnostic; no Docker, no model calls).

Usage: python3 -I break_timeline.py <out_dir> <run_dir> [<run_dir> ...]
Reads only <run_dir>/projects/**.jsonl, run.json and grade.json (never container.env). For each run writes
<out_dir>/<run>.timeline.txt and <out_dir>/<run>.snapshots/<k>.diff, and prints one JSON summary line.
Timeline rows, in time order across the main session and all subagents:
  PHASE   turn / spawn (subagent type|model: description) / skill / subagent-end
  EDIT    file changed by Edit/MultiEdit/Write (lines +/-), or by a shell command that Claude Code diffed (bashEditDiff)
  WRITE?  shell command that probably writes files (redirect, sed -i, tee, python/node writing, git apply/checkout/stash/restore)
  TEST    test command, with the pass/fail counts found in its output
  SNAP    output of a 'git diff' (full diff, saved as a snapshot of the working tree at that moment)
  SAY     assistant text that mentions review, regress, revert, rewrite, simplify, refactor, broke, restore
"""
import glob, json, os, re, sys

TEST = re.compile(r'(pytest|go test|npm (run )?test|yarn (run )?test|jest|cargo test|tox|make test|phpunit|mocha|vitest|unittest|ansible-test|bun test|ctest|meson test|mvn |gradle)')
WRITES = re.compile(r'(>\s*[\w./-]+|\bsed -i|\btee\b|python3? .*(open\(|write)|node -e .*writeFile|git (apply|checkout|stash|restore|reset|revert|am)\b|\bpatch -p|\bperl -pi|\bmv |\bcp |\brm )')
SAYKEY = re.compile(r'(review|regress|revert|rewrite|simplif|refactor|broke|restore|undo|roll back|rollback|overwr)', re.I)
COUNTS = re.compile(r'(\d+)\s+(passed|failed|errors?|skipped|failing|passing|ok|FAIL|PASS)\b', re.I)


def short(s, n):
    return re.sub(r'\s+', ' ', str(s))[:n]


def main(out, runs):
    os.makedirs(out, exist_ok=True)
    for run in runs:
        name = os.path.basename(run.rstrip('/'))
        rows, snaps = [], []
        for f in glob.glob(os.path.join(run, 'projects', '**', '*.jsonl'), recursive=True):
            src = 'main' if '/subagents/' not in f else 'sub:' + os.path.basename(f)[6:14]
            pending = {}
            last = ''
            for line in open(f, errors='ignore'):
                try:
                    e = json.loads(line)
                except Exception:
                    continue
                t = e.get('timestamp') or ''
                last = max(last, t)
                m = e.get('message') if isinstance(e.get('message'), dict) else {}
                c = m.get('content')
                if src == 'main' and e.get('type') == 'user' and isinstance(c, str) and t:
                    rows.append((t, src, 'PHASE', 'turn: ' + short(c, 140)))
                if isinstance(c, list):
                    for x in c:
                        if x.get('type') == 'tool_use':
                            inp = x.get('input', {}) or {}
                            pending[x.get('id')] = (x['name'], inp)
                            if x['name'] in ('Agent', 'Task'):
                                rows.append((t, src, 'PHASE', f"spawn {inp.get('subagent_type', '')}|{inp.get('model', '')}: {short(inp.get('description', ''), 90)}"))
                            elif x['name'] == 'Skill':
                                rows.append((t, src, 'PHASE', f"skill {short(inp.get('skill', ''), 60)} {short(inp.get('args', ''), 60)}"))
                            elif x['name'] == 'Bash':
                                cmd = inp.get('command', '')
                                if WRITES.search(cmd) and not TEST.search(cmd):
                                    rows.append((t, src, 'WRITE?', short(cmd, 160)))
                        elif x.get('type') == 'text' and SAYKEY.search(x.get('text', '')) and e.get('type') == 'assistant':
                            rows.append((t, src, 'SAY', short(x['text'], 220)))
                        elif x.get('type') == 'tool_result':
                            nm, inp = pending.get(x.get('tool_use_id'), ('', {}))
                            body = x.get('content')
                            if isinstance(body, list):
                                body = ' '.join(b.get('text', '') for b in body if isinstance(b, dict))
                            body = body or ''
                            if nm == 'Bash':
                                cmd = inp.get('command', '')
                                if TEST.search(cmd):
                                    cnt = ', '.join(f'{a} {b}' for a, b in COUNTS.findall(body)[-4:])
                                    rows.append((t, src, 'TEST', short(cmd, 110) + ' => ' + (cnt or short(body[-120:], 120))))
                                if re.search(r'\bgit (--no-pager )?diff\b(?!.*(--stat|--name-only|--name-status|--shortstat|--numstat))', cmd) and body.count('\ndiff --git') + body.startswith('diff --git') >= 1:
                                    k = len(snaps)
                                    snaps.append(body)
                                    files = len(re.findall(r'^diff --git', body, re.M))
                                    rows.append((t, src, 'SNAP', f'#{k} {short(cmd, 90)} -> {files} files, {len(body)} bytes'))
                r = e.get('toolUseResult')
                if isinstance(r, dict):
                    if 'structuredPatch' in r or r.get('type') in ('create', 'update'):
                        add = sum(1 for h in r.get('structuredPatch') or [] for l in h.get('lines', []) if l[:1] == '+')
                        rem = sum(1 for h in r.get('structuredPatch') or [] for l in h.get('lines', []) if l[:1] == '-')
                        rows.append((t, src, 'EDIT', f"{r.get('filePath', '')} +{add}/-{rem}" + (' (write)' if r.get('type') == 'create' else '')))
                    bd = r.get('bashEditDiff')
                    if isinstance(bd, dict):
                        for fl in bd.get('files', []):
                            add = sum(1 for h in fl.get('hunks', []) for l in h.get('lines', []) if l[:1] == '+')
                            rem = sum(1 for h in fl.get('hunks', []) for l in h.get('lines', []) if l[:1] == '-')
                            rows.append((t, src, 'EDIT', f"{fl.get('filePath', '')} +{add}/-{rem} (shell)"))
            if src != 'main' and last:
                rows.append((last, src, 'PHASE', 'subagent-end'))
        rows.sort()
        g = {}
        try:
            g = json.load(open(os.path.join(run, 'grade.json')))
        except Exception:
            pass
        rj = {}
        try:
            rj = json.load(open(os.path.join(run, 'run.json')))
        except Exception:
            pass
        with open(os.path.join(out, name + '.timeline.txt'), 'w') as fh:
            fh.write(f"# {name} reward={g.get('reward')} apply={g.get('apply')} endedBy={rj.get('endedBy')} wallMs={rj.get('wallMs')} patchBytes={rj.get('patchBytes')}\n")
            for t, s, k, d in rows:
                fh.write(f'{t[11:19]} {s:12} {k:6} {d}\n')
            fh.write('# grader log tail (hidden tests: internal use only, do not quote)\n' + (g.get('logTail') or '')[-2500:] + '\n')
        if snaps:
            sd = os.path.join(out, name + '.snapshots'); os.makedirs(sd, exist_ok=True)
            for k, b in enumerate(snaps):
                open(os.path.join(sd, f'{k:02d}.diff'), 'w').write(b)
        kinds = {}
        for _, _, k, _ in rows:
            kinds[k] = kinds.get(k, 0) + 1
        print(json.dumps(dict(run=name, reward=g.get('reward'), rows=len(rows), kinds=kinds, snapshots=len(snaps))))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
