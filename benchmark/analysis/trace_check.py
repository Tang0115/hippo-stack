#!/usr/bin/env python3
"""Trace check for the as-designed (native) arms: what actually ran in one run folder.

Usage: python3 -I trace_check.py <runDir> [<runDir> ...]
Reads only <runDir>/projects/**/*.jsonl (Claude Code transcripts, main + subagents), <runDir>/stream.jsonl,
<runDir>/run.json and <runDir>/codex-sessions/**/*.jsonl. Never reads container.env.

Prints, per run:
  - models and effort of every assistant message, split into main session and subagents;
  - every Agent spawn: subagent_type, requested model/effort, description;
  - Skill and slash-command use, gstack stage markers (GSTACK_RESULT, CODEX_MODE), Codex calls (`codex exec` in Bash);
  - Codex sessions found and their token totals;
  - tstack lane lines ("Lane: ...") written by the model itself (not file text it read).
"""
import collections, glob, json, os, re, sys


def jl(path):
    out = []
    try:
        for line in open(path, errors='replace'):
            try: out.append(json.loads(line))
            except Exception: pass
    except FileNotFoundError: pass
    return out


def check(run):
    r = {}
    try: r = json.load(open(os.path.join(run, 'run.json')))
    except Exception: pass
    print(f"\n=== {os.path.basename(run)}  endedBy={r.get('endedBy')} turns={r.get('turns')} replies={r.get('replies')} "
          f"wall={round((r.get('wallMs') or 0)/6e4,1)}m subagentFiles={r.get('subagentFiles')}")
    files = glob.glob(os.path.join(run, 'projects', '**', '*.jsonl'), recursive=True)
    main = [f for f in files if '/subagents/' not in f]; subs = [f for f in files if '/subagents/' in f]
    for label, group in (('main', main), ('subagents', subs)):
        c = collections.Counter()
        for f in group:
            for e in jl(f):
                m = e.get('message') or {}
                if e.get('type') == 'assistant' and m.get('model'):
                    c[(m.get('model'), (e.get('effort') or m.get('effort') or (e.get('message', {}).get('usage', {}) or {}).get('effort') or '?'))] += 1
        print(f"  {label}: files={len(group)} models/effort={dict(c)}")
    # effort as recorded anywhere in transcript lines
    eff = collections.Counter()
    for f in files:
        for line in open(f, errors='replace'):
            for m in re.findall(r'"effort":"([a-z]+)"', line): eff[('sub' if '/subagents/' in f else 'main', m)] += 1
    print(f"  effort fields seen: {dict(eff)}")
    spawns, skills, bash_codex, lanes, stages = [], collections.Counter(), [], collections.Counter(), collections.Counter()
    for f in files:
        for e in jl(f):
            m = e.get('message') or {}
            if e.get('type') == 'assistant':
                for c in m.get('content') or []:
                    if c.get('type') == 'tool_use':
                        i = c.get('input') or {}
                        if c['name'] in ('Agent', 'Task'):
                            spawns.append((i.get('subagent_type', 'general-purpose'), i.get('model', '-'), i.get('effort', '-'), (i.get('description') or '')[:70]))
                        elif c['name'] == 'Skill':
                            skills[i.get('skill') or i.get('command') or '?'] += 1
                        elif c['name'] == 'Bash' and re.search(r'\bcodex\b', i.get('command', '')):
                            bash_codex.append(i.get('command', '')[:140].replace('\n', ' '))
                    if c.get('type') == 'text':
                        for ln in re.findall(r'Lane: *[A-Za-z]+', c.get('text', '')): lanes[ln] += 1
            if e.get('type') == 'user':
                cont = m.get('content')
                txt = cont if isinstance(cont, str) else ' '.join((x.get('text') or (x.get('content') if isinstance(x.get('content'), str) else '') or '') for x in (cont or []) if isinstance(x, dict))
                for s in re.findall(r'CODEX_MODE: *[a-z_]+|GSTACK_RESULT[^\n"]{0,60}|<command-name>[^<]+</command-name>', txt): stages[s.strip()[:80]] += 1
    print(f"  Agent spawns ({len(spawns)}):")
    for s in spawns: print('    ', s)
    print(f"  Skill calls: {dict(skills)}")
    print(f"  stage markers: {dict(stages)}")
    print(f"  lane lines by the model: {dict(lanes)}")
    print(f"  codex calls in Bash ({len(bash_codex)}):")
    for b in bash_codex[:12]: print('    ', b)
    cs = glob.glob(os.path.join(run, 'codex-sessions', '**', '*.jsonl'), recursive=True)
    tok = collections.Counter(); cmodels = collections.Counter()
    for f in cs:
        for e in jl(f):
            p = e.get('payload') or {}
            if p.get('type') == 'token_count':
                u = ((p.get('info') or {}).get('total_token_usage') or {})
                tok['last_total'] = max(tok['last_total'], u.get('total_tokens', 0))
            if e.get('type') == 'turn_context' and p.get('model'): cmodels[p['model']] += 1
    print(f"  codex sessions: {len(cs)}  models={dict(cmodels)}  max total_tokens in one session={tok['last_total']}")


if __name__ == '__main__':
    for d in sys.argv[1:]: check(d)
