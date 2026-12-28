#!/usr/bin/env node
// Grade a captured patch in a FRESH container (Scale's patch_replay), with the task's own verifier.
//   node bin/grade.mjs <runDir>                       -> writes <runDir>/grade.json
//   node bin/grade.mjs --check <instance_id> gold|empty -> grader sanity check
import { readFileSync, writeFileSync, existsSync, mkdtempSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { taskInfo, docker, startContainer, stopContainer, short } from '../lib/task.mjs';

// solveDir (sanity check only): run the task's own solution/solve.sh instead of applying a patch.
export function grade(id, patchFile, outFile, solveDir = null) {
  const t = taskInfo(id);
  const name = `rb-grade-${short(id)}-${Math.random().toString(36).slice(2, 7)}`.toLowerCase();
  const t0 = Date.now();
  const c = startContainer(name, t.image);
  const res = { task: id, patch: patchFile, at: new Date().toISOString() };
  try {
    docker(['cp', t.testsDir, `${name}:/tests`]);
    const size = existsSync(patchFile) ? readFileSync(patchFile).length : 0;
    if (solveDir) {
      docker(['cp', solveDir, `${name}:/solution`]);
      const out = docker(['exec', '-w', c.workdir, name, 'bash', '-c', 'bash /solution/solve.sh >/tmp/apply.log 2>&1 && echo rc=solve || echo rc=solve-fail'], { timeout: 3600e3 });
      res.apply = out.trim();
    } else if (size > 0) {
      docker(['cp', patchFile, `${name}:/tmp/replay.patch`]);
      const out = docker(['exec', '-w', c.workdir, name, 'sh', '-c',
        'git apply --verbose /tmp/replay.patch >/tmp/apply.log 2>&1 && echo rc=0 || (git apply --3way /tmp/replay.patch >>/tmp/apply.log 2>&1 && echo rc=3way) || (patch --fuzz=3 -p1 -i /tmp/replay.patch >>/tmp/apply.log 2>&1 && echo rc=fuzz) || echo rc=fail']);
      res.apply = out.trim();
    } else res.apply = 'empty';
    let log = '';
    try {
      log = docker(['exec', '-w', c.workdir, name, 'bash', '-c', 'mkdir -p /logs/verifier; timeout 3000 bash /tests/test.sh 2>&1 | tail -60'], { timeout: 3100e3 });
    } catch (e) { log = (e.stdout || '') + (e.stderr || ''); }
    let reward = null;
    try { reward = Number(docker(['exec', name, 'cat', '/logs/verifier/reward.txt']).trim()); } catch {}
    res.reward = reward; res.gradeMs = Date.now() - t0; res.logTail = log.slice(-4000);
  } finally { stopContainer(name); }
  writeFileSync(outFile, JSON.stringify(res, null, 2) + '\n');
  return res;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  if (process.argv[2] === '--check') {
    const [, , , id, which] = process.argv;
    const t = taskInfo(id);
    const tmp = mkdtempSync(join(tmpdir(), 'swebp-check-'));
    const pf = join(tmp, 'p.patch');
    writeFileSync(pf, which === 'gold' ? readFileSync(existsSync(join(t.dir, 'solution/gold_patch.diff')) ? join(t.dir, 'solution/gold_patch.diff') : join(t.dir, 'solution/changes.patch')) : '');
    const r = grade(id, pf, join(tmp, 'grade.json'), which === 'gold' && existsSync(join(t.dir, 'solution/solve.sh')) ? join(t.dir, 'solution') : null);
    console.log(short(id), which, 'reward', r.reward, r.apply, `${(r.gradeMs / 6e4).toFixed(1)}m`);
  } else {
    const dir = process.argv[2];
    const row = JSON.parse(readFileSync(join(dir, 'run.json'), 'utf8'));
    const r = grade(row.task, join(dir, 'model.patch'), join(dir, 'grade.json'));
    console.log(row.short, row.arm, 'reward', r.reward, r.apply, `${(r.gradeMs / 6e4).toFixed(1)}m`);
  }
}
