#!/usr/bin/env node
// Run every (task, arm) once, then grade each in a fresh container. Resumable: finished runs are skipped.
//   node bin/run-all.mjs [--agents 3] [--graders 1] [--arms plain,pstack,gstack,tstack] [--only <short>,...] [--last gstack]
// --last <arm>: that arm's runs go after all others (order within each group unchanged).
// Runs still going from an earlier scheduler (their container is up) are adopted, not restarted.
// Auth: the subscription token; once it hits its usage limit, the API key in ~/.config/stack-bench/api-key
// (only if ~/.config/stack-bench/api-ok exists, written after a test call), until that runs out too.
import { existsSync, readFileSync, appendFileSync, mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { hardTasks, short, RUNS } from '../lib/task.mjs';
import { spawn } from 'node:child_process';
// Grading blocks on docker for minutes: run it in its own process so the agent loops keep streaming.
// Each run in its own process too: its docker copies block for seconds at a time.
const API_OK = join(homedir(), '.config/stack-bench/api-ok');
const runProc = (id, arm) => new Promise((res, rej) => { const c = spawn(process.execPath, [join(ROOT, 'bin/run.mjs'), id, arm], { stdio: ['ignore', 'ignore', 'pipe'], env: { ...process.env, BENCH_AUTH: auth } }); let err = ''; c.stderr.on('data', d => err += d); c.on('close', code => { try { res(JSON.parse(readFileSync(join(RUNS, `${short(id)}-${arm}`, 'run.json'), 'utf8'))); } catch { rej(new Error(`run exited ${code}: ${err.slice(-400)}`)); } }); });
const gradeProc = dir => new Promise(res => { const c = spawn(process.execPath, [join(ROOT, 'bin/grade.mjs'), dir], { stdio: 'ignore' }); c.on('close', () => res(JSON.parse(readFileSync(join(dir, 'grade.json'), 'utf8')))); });

const ROOT = new URL('..', import.meta.url).pathname;
const RES = join(ROOT, 'results');
mkdirSync(RES, { recursive: true });
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
let auth = arg('--start-auth', 'subscription'); // 'api' = spend the Console credit first; 'credits' = a second account's credits first
let apiSpent = process.argv.includes('--api-spent');
const AGENTS = Number(arg('--agents', 3)), GRADERS = Number(arg('--graders', 1));
// Dec 25: AGENTS_CAP_FILE (optional) holds how many runs may go at once, read before each start, so the
// guard can lower or raise it without stopping runs in progress. --agents stays the most slots.
const CAPF = process.env.AGENTS_CAP_FILE;
const capNow = () => { if (!CAPF) return AGENTS; try { const n = parseInt(readFileSync(CAPF, 'utf8'), 10); return n > 0 ? Math.min(n, AGENTS) : AGENTS; } catch { return AGENTS; } };
const ARMS = arg('--arms', 'plain,pstack,gstack,tstack').split(',');
const ONLY = arg('--only', null)?.split(',');
const log = m => { const l = `[${new Date().toISOString()}] ${m}`; console.log(l); appendFileSync(join(RES, 'run-all.log'), l + '\n'); };

// Fixed order (seeded shuffle): tasks shuffled, each task's arms back to back in shuffled order.
function rng(seed) { return () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff); }
const r = rng(20261217);
const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const tasks = shuffle(hardTasks()).filter(id => !ONLY || ONLY.includes(short(id)));
let jobs = tasks.flatMap(id => shuffle(ARMS).map(arm => ({ id, arm, dir: join(RUNS, `${short(id)}-${arm}`) })));
const LAST = arg('--last', null);
if (LAST) jobs = [...jobs.filter(j => j.arm !== LAST), ...jobs.filter(j => j.arm === LAST)];

const finished = j => { try { return ['done', 'cap', 'stalled'].includes(JSON.parse(readFileSync(join(j.dir, 'run.json'))).endedBy); } catch { return false; } };
const graded = j => existsSync(join(j.dir, 'grade.json'));

const live = new Set((() => { try { return execFileSync('docker', ['ps', '--format', '{{.Names}}'], { encoding: 'utf8' }).split('\n'); } catch { return []; } })());
const cname = j => `swebp-${short(j.id)}-${j.arm}`.toLowerCase().replace(/[^a-z0-9_.-]/g, '-');
// Rows the scheduler logs only after a run: add any finished run missing from runs.jsonl (e.g. adopted ones).
const logged = () => new Set((existsSync(join(RES, 'runs.jsonl')) ? readFileSync(join(RES, 'runs.jsonl'), 'utf8') : '').split('\n').filter(Boolean).map(l => { const r = JSON.parse(l); return `${r.short} ${r.arm} ${r.at}`; }));
const reconcile = j => { const row = JSON.parse(readFileSync(join(j.dir, 'run.json'), 'utf8')); if (!logged().has(`${row.short} ${row.arm} ${row.at}`)) appendFileSync(join(RES, 'runs.jsonl'), JSON.stringify(row) + '\n'); return row; };
// Dec 25: a run's process dies with the scheduler that spawned it (systemd stops the whole unit), so a live
// container of an unfinished run is only a sleeping shell: remove it and rerun the run, never adopt it.
const stale = jobs.filter(j => live.has(cname(j)) && !finished(j));
for (const j of stale) { try { execFileSync('docker', ['rm', '-f', cname(j)]); } catch {} log(`stale container ${cname(j)} removed (its run process died with the old scheduler): rerun`); }
const adopted = [];
const runQ = jobs.filter(j => !finished(j) && !adopted.includes(j));
const gradeQ = jobs.filter(j => finished(j) && !graded(j));
for (const j of gradeQ) reconcile(j);
log(`adopting ${adopted.length} runs already going: ${adopted.map(j => short(j.id) + ' ' + j.arm).join(', ')}`);
async function adoptLoop() {
  while (adopted.length) {
    await new Promise(r => setTimeout(r, 30e3));
    for (const j of [...adopted]) {
      const up = (() => { try { return execFileSync('docker', ['ps', '-q', '--filter', `name=^${cname(j)}$`], { encoding: 'utf8' }).trim(); } catch { return ''; } })();
      if (up) continue;
      adopted.splice(adopted.indexOf(j), 1);
      if (finished(j)) { const row = reconcile(j); log(`adopted run finished ${row.short} ${j.arm}: ${row.endedBy}`); gradeQ.push(j); }
      else { log(`adopted run ${short(j.id)} ${j.arm} ended unfinished: rerun`); runQ.push(j); }
    }
  }
}
log(`auth: ${auth} first`);
log(`${jobs.length} jobs: ${runQ.length} to run, ${gradeQ.length} to grade; agents ${AGENTS}, graders ${GRADERS}`);

let running = 0, grading = 0, pausedUntil = 0;
const tries = new Map();
const SUB_RESET = 1797757200e3; // weekly subscription reset, Sun Dec 20 03:00 CST (from the API's rate-limit events)
async function agentLoop() {
  while (runQ.length || adopted.length) {
    if (!runQ.length) { await new Promise(r => setTimeout(r, 30e3)); continue; }
    if (Date.now() < pausedUntil) { await new Promise(r => setTimeout(r, 30e3)); continue; }
    if (running >= capNow()) { await new Promise(r => setTimeout(r, 30e3)); continue; }
    const j = runQ.shift();
    running++;
    log(`start ${short(j.id)} ${j.arm}`);
    try {
      const row = await runProc(j.id, j.arm);
      appendFileSync(join(RES, 'runs.jsonl'), JSON.stringify(row) + '\n');
      const tok = row.tokens.agent, sum = tok.input + tok.output + tok.cacheRead + tok.cacheWrite;
      log(`done ${row.short} ${j.arm}: ${row.endedBy} ${(sum / 1e6).toFixed(1)}M ${(row.wallMs / 6e4).toFixed(0)}m patch ${row.patchBytes}B${row.violations.length ? ' VIOLATIONS' : ''}${row.leaks.length ? ' LEAKS' : ''}`);
      if (['done', 'cap', 'stalled'].includes(row.endedBy)) gradeQ.push(j);
      else {
        const n = (tries.get(j.dir) || 0) + 1; tries.set(j.dir, n);
        if (row.endedBy === 'infra') {
          const limit = /limit|credit|billing|balance/i.test(row.lastResult || '');
          // Judge by how this run was billed, not the current setting: runs started before a switch end after it.
          const ranOn = row.auth || 'subscription';
          // Order (owner, Dec 21): credits account, then the org API key, then the plan.
          if (limit && ranOn === 'credits') { if (!apiSpent && existsSync(API_OK)) { if (auth !== 'api') { auth = 'api'; log('credits used up: switching to the org API key'); } } else if (auth !== 'subscription') { auth = 'subscription'; log('credits used up: switching to the subscription'); } }
          else if (limit && ranOn === 'api') { apiSpent = true; if (auth !== 'subscription') { auth = 'subscription'; log('org API key used up: switching to the subscription'); } }
          else if (limit && !apiSpent && existsSync(API_OK)) { auth = 'api'; log('subscription usage limit: switching to the API key'); }
          // A usage limit: retry every 30 min, so a new account's token or the reset is picked up.
          else if (limit && /^Codex usage limit/.test(row.lastResult || '') && row.resetAt) { pausedUntil = Math.max(pausedUntil, row.resetAt + 3 * 60e3); log(`Codex usage limit: pause until ${new Date(pausedUntil).toISOString()}`); }
          else if (limit) { pausedUntil = Math.max(pausedUntil, Math.min(row.resetAt || Infinity, Date.now() + 30 * 60e3)); log(`subscription limit and no API credit left: pause until ${new Date(pausedUntil).toISOString()}`); }
          else { pausedUntil = Math.max(pausedUntil, row.resetAt || Date.now() + 10 * 60e3); log(`infra failure: pause until ${new Date(pausedUntil).toISOString()}`); }
        }
        if (row.endedBy === 'infra') tries.set(j.dir, n - 1); // infrastructure, not the run: don't count it
        if (n < 3) runQ.push(j); else log(`giving up on ${short(j.id)} ${j.arm} after ${n} tries`);
      }
    } catch (e) {
      log(`error ${short(j.id)} ${j.arm}: ${String(e.message || e).slice(0, 300)}`);
      const n = (tries.get(j.dir) || 0) + 1; tries.set(j.dir, n);
      if (n < 3) runQ.push(j);
    }
    running--;
  }
}
async function gradeLoop() {
  while (runQ.length || running || gradeQ.length || adopted.length) {
    const j = gradeQ.shift();
    if (!j) { await new Promise(r => setTimeout(r, 20e3)); continue; }
    grading++;
    try {
      const row = JSON.parse(readFileSync(join(j.dir, 'run.json'), 'utf8'));
      const g = await gradeProc(j.dir);
      appendFileSync(join(RES, 'grades.jsonl'), JSON.stringify({ task: row.task, short: row.short, arm: row.arm, reward: g.reward, apply: g.apply, gradeMs: g.gradeMs }) + '\n');
      log(`graded ${row.short} ${row.arm}: reward ${g.reward} (${g.apply})`);
    } catch (e) { log(`grade error ${short(j.id)} ${j.arm}: ${String(e.message || e).slice(0, 300)}`); }
    grading--;
  }
}
// Agent slots: the adopted runs hold some; each held slot starts its own loop once enough adopted runs end.
const A0 = adopted.length;
const slot = i => i < AGENTS - A0 ? agentLoop() : new Promise(r => { const t = setInterval(() => { if (adopted.length <= AGENTS - 1 - i) { clearInterval(t); r(agentLoop()); } }, 30e3); });
await Promise.all([adoptLoop(), ...[...Array(AGENTS).keys()].map(slot), ...[...Array(GRADERS)].map(gradeLoop)]);
log('all runs and grades finished');
