#!/usr/bin/env python3
"""Per-request Haiku 5.5 pricing for every run that sent Haiku requests (Dec 27).

Haiku 5.5 has two rate cards, chosen per request by prompt length. The prompt length counts all input tokens,
cache reads and cache writes included; a request over 100,000 tokens pays the higher card. Source: the Claude
pricing page (platform.claude.com/docs/en/about-claude/pricing), read Dec 27, 2026:
  up to 100K: input $0.10, cache read $0.01, output $0.50 per million tokens
  over 100K:  input $0.50, cache read $0.05, output $2.50 per million tokens
Cache writes are priced at 1.5x input, as everywhere else in this study (between the 5-minute 1.25x and the 1-hour
2x rates; transcripts do not split the two).

Requests are read from the run's Claude Code transcripts (projects/**/*.jsonl, subagents included) and de-duplicated
exactly as the benchmark harness does (lib/logs.mjs): key = requestId, else message.id; the first record counts.
So the per-run Haiku token totals here must equal run.json tokens.byModel for Haiku; the 'match' field checks it.

Usage (on the machine that holds the runs): python3 -I haiku_requests.py <runs_root> [<runs_root> ...]  > out.jsonl
Each root holds one folder per run (<task>-<arm>, with run.json). Prints one JSON line per run with Haiku requests.
"""
import json, os, sys

LIMIT = 100_000
STD = {'input': 0.10, 'cacheRead': 0.01, 'output': 0.50}
LONG = {'input': 0.50, 'cacheRead': 0.05, 'output': 2.50}
OLD_CACHE_READ = 0.005  # what build_data.py used before Dec 27 (0.05 x input); the list price is $0.01


def cost(u, card):
    return (u['input'] * card['input'] + u['cacheRead'] * card['cacheRead'] + u['cacheWrite'] * card['input'] * 1.5
            + u['output'] * card['output']) / 1e6


def jsonl_files(d):
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith('.jsonl'):
                yield os.path.join(root, f)


def one(run_dir):
    proj = os.path.join(run_dir, 'projects')
    if not os.path.isdir(proj):
        return None
    seen, zero = set(), lambda: {'input': 0, 'output': 0, 'cacheRead': 0, 'cacheWrite': 0}
    tot, n, nlong = zero(), 0, 0
    exact = std_new = std_old = upper = 0.0
    for f in sorted(jsonl_files(proj)):
        with open(f, errors='replace') as fh:
            for line in fh:
                if not line.strip():
                    continue
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                m = ev.get('message') if isinstance(ev, dict) else None
                if ev.get('type') != 'assistant' or not isinstance(m, dict) or not m.get('usage'):
                    continue
                rid = ev.get('requestId') or m.get('id')
                if rid in seen:
                    continue
                seen.add(rid)
                if 'haiku' not in (m.get('model') or ''):
                    continue
                u0 = m['usage']
                u = {'input': u0.get('input_tokens') or 0, 'output': u0.get('output_tokens') or 0,
                     'cacheRead': u0.get('cache_read_input_tokens') or 0,
                     'cacheWrite': u0.get('cache_creation_input_tokens') or 0}
                for k in tot:
                    tot[k] += u[k]
                n += 1
                is_long = u['input'] + u['cacheRead'] + u['cacheWrite'] > LIMIT
                nlong += is_long
                exact += cost(u, LONG if is_long else STD)
                std_new += cost(u, STD)
                std_old += cost(u, {**STD, 'cacheRead': OLD_CACHE_READ})
                upper += cost(u, LONG)
    if not n:
        return None
    rec = {}
    try:
        with open(os.path.join(run_dir, 'run.json')) as fh:
            bm = (json.load(fh).get('tokens') or {}).get('byModel') or {}
        rec = {k: sum((v.get(k) or 0) for mm, v in bm.items() if 'haiku' in mm) for k in tot}
    except (OSError, ValueError):
        pass
    return {'folder': os.path.basename(os.path.dirname(run_dir.rstrip('/'))), 'run': os.path.basename(run_dir.rstrip('/')),
            'haiku_requests': n, 'haiku_long_requests': nlong, 'tokens': tot, 'match': rec == tot,
            'haiku_usd_exact': round(exact, 6), 'haiku_usd_std': round(std_new, 6),
            'haiku_usd_std_old_cache_read': round(std_old, 6), 'haiku_usd_all_long': round(upper, 6)}


if __name__ == '__main__':
    for root in sys.argv[1:]:
        for name in sorted(os.listdir(root)):
            d = os.path.join(root, name)
            if os.path.isfile(os.path.join(d, 'run.json')):
                r = one(d)
                if r:
                    print(json.dumps(r), flush=True)
