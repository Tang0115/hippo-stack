#!/usr/bin/env python3
"""Rebuild the intermediate code states of one run from its Claude Code transcripts, check the rebuild against the
run's final patch, and write a patch for each phase boundary (diagnostic; exploratory).

Usage (on the machine that holds the run dir and the task's Docker image):
  python3 -I replay_states.py <run_dir> <docker_image> <out_dir>
Reads only <run_dir>/projects/**.jsonl (main session + subagents), run.json and model.patch; never container.env.
Sources of file changes, merged in timestamp order:
  - Edit / MultiEdit / Write tool results: structuredPatch hunks, originalFile (content before the edit), content;
  - bashEditDiff on Bash tool results: hunks of tracked files a shell command changed.
Fidelity checks:
  - before each Edit, the replayed content must equal originalFile (else an unrecorded change happened: 'drift');
  - at the end, every file the final model.patch touches must equal the replayed content ('final_match').
Checkpoints (one patch each, made with git in a fresh container from the image):
  - before each Agent/Task spawn, before each Skill call, before each new user prompt (turn), at the end of each subagent,
    and the final state; consecutive identical states are merged.
Output: <out_dir>/replay.json (events, fidelity, checkpoints) and <out_dir>/cp-<k>/model.patch + run.json (gradable with
bin/grade.mjs <out_dir>/cp-<k>). No model is called; grading is local.
"""
import glob, hashlib, json, os, subprocess, sys


def ts_of(e):
    return e.get('timestamp') or ''


def load_events(run):
    files = glob.glob(os.path.join(run, 'projects', '**', '*.jsonl'), recursive=True)
    ev, marks = [], []
    for f in files:
        src = 'main' if '/subagents/' not in f else 'sub:' + os.path.basename(f)[:-6]
        last = ''
        for line in open(f, errors='ignore'):
            try:
                e = json.loads(line)
            except Exception:
                continue
            t = ts_of(e)
            last = max(last, t)
            m = e.get('message') if isinstance(e.get('message'), dict) else {}
            if src == 'main' and e.get('type') == 'user' and isinstance(m.get('content'), str) and t:
                marks.append((t, 'turn', m['content'][:120]))
            if src == 'main' and isinstance(m.get('content'), list):
                for c in m['content']:
                    if c.get('type') == 'tool_use' and c['name'] in ('Agent', 'Task'):
                        inp = c.get('input', {})
                        marks.append((t, 'spawn', f"{inp.get('subagent_type', '')}|{inp.get('model', '')}: {inp.get('description', '')}"[:160]))
                    elif c.get('type') == 'tool_use' and c['name'] == 'Skill':
                        marks.append((t, 'skill', str(c.get('input', {}).get('skill', ''))[:80]))
            r = e.get('toolUseResult')
            if not isinstance(r, dict):
                continue
            if 'structuredPatch' in r or ('content' in r and 'filePath' in r and r.get('type') in ('create', 'update')):
                ev.append(dict(t=t, src=src, kind='edit', path=r.get('filePath'), original=r.get('originalFile'),
                               patch=r.get('structuredPatch'), content=r.get('content') if r.get('type') in ('create', 'update') else None))
            bd = r.get('bashEditDiff')
            if isinstance(bd, dict):
                for fl in bd.get('files', []):
                    ev.append(dict(t=t, src=src, kind='bash', path=fl.get('filePath'), patch=fl.get('hunks'), original=None, content=None))
        if src != 'main' and last:
            marks.append((last, 'subagent-end', src))
    ev.sort(key=lambda x: x['t']); marks.sort()
    return ev, marks


def apply_hunks(text, hunks):
    lines = text.split('\n') if text else []
    off = 0
    for h in hunks or []:
        start = h['oldStart'] - 1 + off if h.get('oldLines', 0) else h['oldStart'] + off
        old = [l[1:] for l in h['lines'] if l[:1] in (' ', '-')]
        new = [l[1:] for l in h['lines'] if l[:1] in (' ', '+')]
        if lines[start:start + len(old)] != old:
            return None  # context does not match: unrecorded change before this edit
        lines[start:start + len(old)] = new
        off += len(new) - len(old)
    return '\n'.join(lines)


def docker_cat(image, path):
    p = subprocess.run(['docker', 'run', '--rm', '--entrypoint', 'cat', image, path], capture_output=True)
    return p.stdout.decode('utf-8', 'surrogateescape') if p.returncode == 0 else None


def main(run, image, out):
    os.makedirs(out, exist_ok=True)
    ev, marks = load_events(run)
    work = None
    for e in ev:
        if e['path'] and work is None:
            work = '/testbed' if e['path'].startswith('/testbed/') else '/app'
    work = work or '/app'
    ev = [e for e in ev if e['path'] and e['path'].startswith(work + '/') and '/.claude/' not in e['path'] and '/.git/' not in e['path']]
    base, state, drift, states_at = {}, {}, [], []
    for e in ev:
        p = e['path']
        if p not in state:
            b = docker_cat(image, p)
            base[p] = b
            state[p] = b if b is not None else ''
        cur = state[p]
        if e['kind'] == 'edit' and e['original'] is not None and e['original'] != cur:
            drift.append(dict(t=e['t'], path=p, src=e['src'], note='originalFile differs from replayed state'))
            cur = e['original']  # resync from the recorded pre-edit content
        if e['content'] is not None and e['kind'] == 'edit' and not e['patch']:
            nxt = e['content']
        else:
            nxt = apply_hunks(cur, e['patch'])
            if nxt is None:
                drift.append(dict(t=e['t'], path=p, src=e['src'], note='hunk context mismatch'))
                nxt = e['content'] if e['content'] is not None else cur
        state[p] = nxt
        states_at.append((e['t'], dict(state)))
    # final fidelity: apply model.patch in a fresh container and compare touched files
    mp = os.path.join(run, 'model.patch')
    fin = {}
    if os.path.exists(mp) and os.path.getsize(mp) > 0:
        paths = sorted({l[6:].strip() for l in open(mp, errors='ignore') if l.startswith('+++ b/')})
        script = ('cd %s && cat > /tmp/p.patch && (git apply /tmp/p.patch 2>/dev/null || git apply --3way /tmp/p.patch 2>/dev/null) && '
                  'for f in "$@"; do printf "@@@FILE %%s\\n" "$f"; cat "$f" 2>/dev/null; printf "\\n@@@END\\n"; done') % work
        p = subprocess.run(['docker', 'run', '--rm', '-i', '--entrypoint', 'sh', image, '-c', script, 'sh', *paths],
                           input=open(mp, 'rb').read(), capture_output=True)
        txt = p.stdout.decode('utf-8', 'surrogateescape')
        for blk in txt.split('@@@FILE ')[1:]:
            name, _, body = blk.partition('\n')
            fin[work + '/' + name] = body.rsplit('\n@@@END', 1)[0]
    final_cmp = {}
    for p_, body in fin.items():
        r = state.get(p_)
        final_cmp[p_] = 'not-recorded' if r is None else ('match' if r.rstrip('\n') == body.rstrip('\n') else 'differs')
    for p_ in state:
        if p_ not in fin and state[p_] != (base.get(p_) or ''):
            final_cmp.setdefault(p_, 'replayed-change-not-in-final')  # e.g. reverted later by an unrecorded command, or untracked
    # checkpoints
    cps, lasth = [], None
    bounds = [(t, k, d) for (t, k, d) in marks] + [('9999', 'final', 'end of run')]
    for (t, k, d) in bounds:
        snap = {}
        for (et, s) in states_at:
            if et < t:
                snap = s
            else:
                break
        h = hashlib.sha1(json.dumps(sorted((p_, c) for p_, c in snap.items() if c != (base.get(p_) or ''))).encode()).hexdigest()
        if h == lasth:
            cps[-1]['labels'].append(f'{k}: {d}')
            continue
        lasth = h
        cps.append(dict(t=t, labels=[f'{k}: {d}'], changed_files=sum(1 for p_, c in snap.items() if c != (base.get(p_) or '')), snap=snap))
    rj = json.load(open(os.path.join(run, 'run.json')))
    for i, cp in enumerate(cps):
        d = os.path.join(out, f'cp-{i:02d}')
        os.makedirs(d, exist_ok=True)
        json.dump(dict(task=rj['task'], short=rj.get('short'), arm=rj.get('arm'), checkpoint=i, labels=cp['labels'], t=cp['t']),
                  open(os.path.join(d, 'run.json'), 'w'), indent=1)
        snap = cp.pop('snap')
        files = {p_: c for p_, c in snap.items() if c != (base.get(p_) or '')}
        if not files:
            open(os.path.join(d, 'model.patch'), 'w').close(); cp['patch_bytes'] = 0; continue
        payload = json.dumps({p_[len(work) + 1:]: c for p_, c in files.items()})
        script = ('cd %s && python3 -c "import json,sys,os\nd=json.load(sys.stdin)\nfor p,c in d.items():\n os.makedirs(os.path.dirname(p) or \'.\',exist_ok=True); open(p,\'w\',encoding=\'utf-8\',errors=\'surrogateescape\').write(c)" '
                  '&& git add -A >/dev/null 2>&1 && git diff --cached --binary HEAD') % work
        p = subprocess.run(['docker', 'run', '--rm', '-i', '--entrypoint', 'sh', image, '-c', script], input=payload.encode('utf-8', 'surrogateescape'),
                           capture_output=True)
        open(os.path.join(d, 'model.patch'), 'wb').write(p.stdout)
        cp['patch_bytes'] = len(p.stdout)
        if p.returncode != 0:
            cp['error'] = p.stderr.decode(errors='ignore')[-300:]
    rep = dict(run=run, image=image, workdir=work, events=len(ev),
               events_by_source={s: sum(1 for e in ev if e['src'] == s) for s in sorted({e['src'] for e in ev})},
               edit_events=sum(1 for e in ev if e['kind'] == 'edit'), bash_events=sum(1 for e in ev if e['kind'] == 'bash'),
               drift=drift, final_compare=final_cmp,
               fidelity='ok' if not drift and fin and all(v == 'match' for v in final_cmp.values()) else 'incomplete',
               checkpoints=cps)
    json.dump(rep, open(os.path.join(out, 'replay.json'), 'w'), indent=1)
    print(json.dumps(dict(run=os.path.basename(run), events=len(ev), drift=len(drift),
                          final={k: sum(1 for v in final_cmp.values() if v == k) for k in set(final_cmp.values())},
                          fidelity=rep['fidelity'], checkpoints=len(cps))))


if __name__ == '__main__':
    main(*sys.argv[1:4])
