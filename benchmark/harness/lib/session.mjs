// Drive one headless Claude Code session: scripted prompts in order, scripted replies to questions,
// a wall-clock cap over the whole run, and detection of API/usage-limit failures.
import { spawn, execFileSync } from 'node:child_process';
import { appendFileSync } from 'node:fs';
import { join } from 'node:path';
import { MODEL, EFFORT } from './sandbox.mjs';

export const REPLY = "Go with your recommendation. Don't push, deploy or open PRs.";
export const MAX_REPLIES = 3;
const INFRA_RE = /overloaded|\b529\b|\b5\d\d\b.*error|api error|rate.?limit|usage limit|hit your limit|limit reached|resets? (at|in)|connection (reset|refused|error)|ECONNRESET|ETIMEDOUT|credit balance|insufficient (credit|funds|balance)|billing/i;

export function parseLimitReset(text) {
  const m = /limit[^|]*\|(\d{10})/i.exec(text || '');
  return m ? Number(m[1]) * 1000 : null;
}

// The session stopped to wait for the user: a question at the end, a list of options to choose from,
// or a plan held for approval. "Let me know if you want X" after finished work doesn't count.
// Round 1's version missed 18 of 34 such stops, all in gstack runs; test/fixtures/turn-endings.json
// holds every round-1 turn, labelled by hand, and the test checks this against all of them.
const ASK_END = /\b(reply (with|like|yes\b|rec\b|[a-d1-9]\b)|pick (one|an option)|choose (one|an option|between)|which (one|option) (do|would|should)|select (one|an option)|need you to (pick|choose|decide|confirm|answer)|before I (continue|proceed|start|go on)|how would you like (me )?to proceed|should I [^.?!]{3,160}\?)/i;
const OPTIONS = /\bA\)\s[\s\S]{3,}?\bB\)\s/;
const HELD = /\bwaiting (for|on) your (decision|approval|answer|reply|choice)|ready for your approval|after you approve|answers this gate/i;
export function askedQuestion(turn) {
  if (turn.askTool) return true;
  const t = (turn.result || '').replace(/[*_`"“”]/g, '').trim();
  return t.endsWith('?') || ASK_END.test(t.slice(-700)) || OPTIONS.test(t.slice(-3500)) || HELD.test(t);
}

function runTurn({ claudeBin, prompt, sessionId, cwd, env, extraArgs, maxTurns, deadline, logFile, model = MODEL, effort = EFFORT }) {
  const args = ['-p', prompt, '--output-format', 'stream-json', '--verbose',
    '--model', model, ...(effort ? ['--effort', effort] : []), '--permission-mode', 'bypassPermissions',
    '--max-turns', String(maxTurns), ...extraArgs];
  if (sessionId) args.push('--resume', sessionId);
  return new Promise(resolve => {
    const child = spawn(claudeBin, args, { cwd, env, detached: true, stdio: ['ignore', 'pipe', 'pipe'] });
    const turn = { sessionId, result: null, isError: false, askTool: false, capped: false, exitCode: null };
    let buf = '';
    const onLine = line => {
      if (!line.trim()) return;
      appendFileSync(logFile, line + '\n');
      let ev; try { ev = JSON.parse(line); } catch { return; }
      if (ev.session_id) turn.sessionId = ev.session_id;
      if (ev.type === 'assistant') {
        for (const c of ev.message?.content || []) if (c.type === 'tool_use' && c.name === 'AskUserQuestion') turn.askTool = true;
      }
      if (ev.type === 'result') { turn.result = ev.result ?? ''; turn.isError = !!ev.is_error; turn.subtype = ev.subtype; }
    };
    child.stdout.on('data', d => { buf += d; let i; while ((i = buf.indexOf('\n')) >= 0) { onLine(buf.slice(0, i)); buf = buf.slice(i + 1); } });
    child.stderr.on('data', d => appendFileSync(logFile + '.stderr', d));
    const timer = setTimeout(() => { turn.capped = true; killGroup(child.pid); }, Math.max(0, deadline - Date.now()));
    child.on('close', code => { clearTimeout(timer); if (buf) onLine(buf); turn.exitCode = code; resolve(turn); });
  });
}

function killGroup(pid) {
  try { process.kill(-pid, 'SIGTERM'); } catch {}
  setTimeout(() => { try { process.kill(-pid, 'SIGKILL'); } catch {} }, 2000).unref();
}

// Kill anything left running from a run: processes working inside the run folder (dev servers, the agent)
// and processes whose command line names it (helpers started from the run's home). Repeat: some respawn.
export function killStragglers(dir) {
  let killed = 0;
  for (let round = 0; round < 3; round++) {
    let out = '';
    try { out = execFileSync('lsof', ['-d', 'cwd', '-Fpn'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64e6 }); } catch (e) { out = e.stdout || ''; }
    let pid = null; const kill = new Set();
    for (const line of out.split('\n')) {
      if (line[0] === 'p') pid = Number(line.slice(1));
      else if (line[0] === 'n' && (line.slice(1) === dir || line.slice(1).startsWith(dir + '/')) && pid !== process.pid) kill.add(pid);
    }
    try { for (const p of execFileSync('pgrep', ['-f', dir], { encoding: 'utf8' }).split('\n').filter(Boolean)) if (Number(p) !== process.pid) kill.add(Number(p)); } catch {}
    if (!kill.size) break;
    for (const p of kill) { try { process.kill(p, 'SIGKILL'); killed++; } catch {} }
    execFileSync('sleep', ['1']);
  }
  return killed;
}

export async function runSession({ cwd, env, prompts, logDir, claudeBin = 'claude', capMs = 60 * 60e3, maxTurns = 200, extraArgs = [], reply = REPLY, model = MODEL, effort = EFFORT }) {
  const t0 = Date.now();
  const deadline = t0 + capMs;
  const logFile = join(logDir, 'stream.jsonl');
  let sessionId = null, replies = 0, turns = 0, endedBy = 'done', resetAt = null, lastResult = null;

  const turn = async prompt => {
    turns++;
    const t = await runTurn({ claudeBin, prompt, sessionId, cwd, env, extraArgs, maxTurns, deadline, logFile, model, effort });
    sessionId = t.sessionId || sessionId;
    lastResult = t.result;
    if (t.capped) return 'cap';
    if (t.result === null) return 'crash';
    if (t.isError && INFRA_RE.test(t.result)) { resetAt = parseLimitReset(t.result); return 'infra'; }
    return askedQuestion(t) ? 'asked' : 'ok';
  };

  outer: for (let i = 0; i < prompts.length; i++) {
    let s = await turn(prompts[i]);
    // Up to 3 replies per scripted prompt: a multi-step workflow may ask at every step.
    for (let n = 0; s === 'asked' && n < MAX_REPLIES; n++) { replies++; s = await turn(reply); }
    if (s === 'cap' || s === 'crash' || s === 'infra') { endedBy = s; break outer; }
    // Still asking with no replies left: a later scripted prompt moves things on; on the last one it stalled.
    if (s === 'asked' && i === prompts.length - 1) endedBy = 'stalled';
  }
  return { sessionId, turns, replies, endedBy, resetAt, wallMs: Date.now() - t0, lastResult };
}
