#!/usr/bin/env python3
"""Per-run stage audit of the native ("as designed") runs, from the run folders' transcripts.

Usage: python3 -I stage_audit.py <runs dir> [<runs dir> ...] > native_stages.jsonl
Reads only projects/**/*.jsonl (Claude Code transcripts), codex-sessions/**/*.jsonl and run.json. Never reads container.env.
Per run: models used (assistant messages per model), Agent spawns (count, by subagent type and model), gstack stages reached
(slash commands the harness sent and the skill's own completion markers), Codex sessions and tokens, and where the graded
patch came from (capturedFrom).
"""
import glob, json, os, re, sys
from collections import Counter

STAGES = ['office-hours', 'autoplan', 'review', 'qa', 'gstack-ship', 'pstack:poteto-mode', 'tstack']


def audit(d):
    r = json.load(open(os.path.join(d, 'run.json')))
    models, spawns, stypes, cmds, markers = Counter(), 0, Counter(), Counter(), Counter()
    for f in glob.glob(os.path.join(d, 'projects', '**', '*.jsonl'), recursive=True):
        for line in open(f, errors='replace'):
            try:
                o = json.loads(line)
            except Exception:
                continue
            m = o.get('message') or {}
            if m.get('role') == 'assistant' and m.get('model') and m['model'] != '<synthetic>':
                models[m['model']] += 1
            c = m.get('content')
            if isinstance(c, str):
                for s in re.findall(r'<command-name>/([\w:.-]+)</command-name>', c):
                    cmds[s] += 1
            elif isinstance(c, list):
                for b in c:
                    if b.get('type') == 'tool_use' and b.get('name') in ('Agent', 'Task') and '/subagents/' not in f:
                        spawns += 1; i = b.get('input') or {}
                        stypes[(i.get('subagent_type') or 'general-purpose', i.get('model') or '-')] += 1
                    if b.get('type') == 'text':
                        for s in re.findall(r'<command-name>/([\w:.-]+)</command-name>', b.get('text', '')):
                            cmds[s] += 1
                    if b.get('type') == 'tool_result':
                        t = b.get('content'); t = t if isinstance(t, str) else json.dumps(t)
                        for k in re.findall(r'GSTACK_RESULT: skill=([\w-]+) status=(\w+)', t):
                            markers[f'{k[0]}:{k[1]}'] += 1
    cx_sessions, cx_tokens = 0, 0
    for f in glob.glob(os.path.join(d, 'codex-sessions', '**', '*.jsonl'), recursive=True):
        cx_sessions += 1; mx = 0
        for line in open(f, errors='replace'):
            try:
                e = json.loads(line)
            except Exception:
                continue
            p = e.get('payload') or {}
            if p.get('type') == 'token_count':
                mx = max(mx, ((p.get('info') or {}).get('total_token_usage') or {}).get('total_tokens', 0))
        cx_tokens += mx
    return {'run': os.path.basename(d), 'folder': os.path.basename(os.path.dirname(d)), 'arm': r.get('arm'),
            'endedBy': r.get('endedBy'), 'models': dict(models), 'spawns': spawns,
            'spawn_types': {f'{a}|{b}': n for (a, b), n in stypes.items()},
            'stages_sent': {s: cmds[s] for s in STAGES if cmds[s]}, 'gstack_markers': dict(markers),
            'codex_sessions': cx_sessions, 'codex_tokens': cx_tokens, 'captured_from': r.get('capturedFrom', 'checkout')}


if __name__ == '__main__':
    for root in sys.argv[1:]:
        for d in sorted(glob.glob(os.path.join(root, '*-full'))):
            if os.path.exists(os.path.join(d, 'run.json')) and os.path.exists(os.path.join(d, 'grade.json')):
                print(json.dumps(audit(d)))
