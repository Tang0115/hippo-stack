#!/usr/bin/env node
// One run: node bin/run.mjs <instance_id> <arm> [--cap-min 90]
// Claude Code runs inside the task's own container (as Scale's V2 protocol does), with the arm's home at /root.
// The agent's change is captured as a patch; grading happens later in a fresh container (bin/grade.mjs).
import { readdirSync, mkdirSync, writeFileSync, readFileSync, appendFileSync, existsSync, chmodSync, rmSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { openSync, closeSync } from 'node:fs';
import { runSession } from '../lib/session.mjs';
import { readRun } from '../lib/logs.mjs';
import { MODEL, EFFORT } from '../lib/sandbox.mjs';
import { RUNS, HOMES, short, upstreamRepo, taskInfo, docker, startContainer, stopContainer, readToken } from '../lib/task.mjs';

const ROOT = new URL('..', import.meta.url).pathname;
const ARMS = JSON.parse(readFileSync(join(ROOT, 'arms.json'), 'utf8'));

export async function runOne(id, arm, { capMin = 90, token = readToken() } = {}) {
  const t = taskInfo(id);
  const runDir = join(RUNS, `${short(id)}-${arm}`);
  rmSync(runDir, { recursive: true, force: true });
  mkdirSync(runDir, { recursive: true });
  const name = `rb-${short(id)}-${arm}`.toLowerCase().replace(/[^a-z0-9_.-]/g, '-');
  const t0 = Date.now();
  const c = startContainer(name, t.image);
  try {
    // Alpine (musl) images, gcompat shim or not, get the musl builds, plus the libraries Claude Code needs there (as Scale's
    // installer adds curl/bash/procps). The same for every arm.
    const musl = docker(['exec', name, 'sh', '-c', 'test -e /lib/ld-musl-x86_64.so.1 && echo musl || echo glibc']).trim() === 'musl';
    if (musl) docker(['exec', name, 'sh', '-c', 'apk add -q --no-cache bash libgcc libstdc++ ripgrep procps git >/dev/null 2>&1; command -v bash']);
    const suf = musl ? '-musl' : '';
    // Runtime (node, claude, bun) for every arm alike, then the arm's own home.
    const home = ARMS[arm].home || arm;
    // A "pinModel" arm (plain-haiku, plain-sonnet) pins every model name to that one model; others keep Opus 5.6.
    const PIN = ARMS[arm].pinModel || MODEL;
    for (const tar of [`runtime56${suf}.tar`, `${home}${suf}.tar`, ...(ARMS[arm].codex ? ['codex56.tar'] : [])]) {
      // Dec 26: the container's own tar reads the bundle straight from the host file (nsenter into the
      // container's mount namespace): the same tar and the same files as before, without docker cp's slow copy
      // and its second write. Any failure falls back to the old docker cp + tar.
      let fd = null;
      try {
        const pid = docker(['inspect', '-f', '{{.State.Pid}}', name]).trim();
        fd = openSync(join(HOMES, tar), 'r');
        execFileSync('nsenter', ['-t', pid, '-m', '--', 'sh', '-c', 'tar -xf - -C /'], { stdio: [fd, 'ignore', 'pipe'] });
      } catch {
        docker(['cp', join(HOMES, tar), `${name}:/tmp/${tar}`]);
        docker(['exec', name, 'sh', '-c', `tar -xf /tmp/${tar} -C / && rm /tmp/${tar}`]);
      } finally { if (fd !== null) closeSync(fd); }
    }
    docker(['exec', '-w', c.workdir, name, 'sh', '-c', 'git config --global --add safe.directory "*"; git rev-parse --git-dir >/dev/null 2>&1 || git init -q; git status --porcelain | grep -q . && git add -A && git -c user.name=bench -c user.email=bench@local commit -qm "bench baseline" --no-verify; true']);
    const base = docker(['exec', '-w', c.workdir, name, 'git', 'rev-parse', 'HEAD']).trim();
    // Non-secret settings in a file; the token is passed by name from this process's environment only.
    const envFile = join(runDir, 'container.env');
    writeFileSync(envFile, [
      'HOME=/root', 'CLAUDE_CONFIG_DIR=/root/.claude', `PATH=/opt/node/bin:/opt/claude/bin:/opt/bun/bin:${ARMS[arm].codex ? '/opt/codex/bin:' : ''}${c.path}`,
      // Every arm pins every model name to Opus 5.6, except a "real models" arm (tstack as designed):
      // there each name means its own model, and each spawn sets its own effort.
      ...(ARMS[arm].realModels
        ? ['ANTHROPIC_DEFAULT_OPUS_MODEL=claude-opus-5-6', 'ANTHROPIC_DEFAULT_SONNET_MODEL=claude-sonnet-5-6',
           'ANTHROPIC_DEFAULT_HAIKU_MODEL=claude-haiku-5-5', 'ANTHROPIC_DEFAULT_FABLE_MODEL=claude-fable-5-2',
           ...(ARMS[arm].effort === null ? [] : [`CLAUDE_CODE_EFFORT_LEVEL=${EFFORT}`])]
        : [`ANTHROPIC_DEFAULT_OPUS_MODEL=${PIN}`, `ANTHROPIC_DEFAULT_SONNET_MODEL=${PIN}`, `ANTHROPIC_DEFAULT_HAIKU_MODEL=${PIN}`,
           `ANTHROPIC_DEFAULT_FABLE_MODEL=${PIN}`, `CLAUDE_CODE_SUBAGENT_MODEL=${PIN}`,
           `CLAUDE_CODE_EFFORT_LEVEL=${EFFORT}`, `CLAUDE_CODE_SUBAGENT_EFFORT=${EFFORT}`]),
      // gstack's own switch for containers where Codex's bubblewrap sandbox cannot start (as-designed codex arms only).
      ...(ARMS[arm].codex ? ['GSTACK_CODEX_NO_SANDBOX=1'] : []),
      'IS_SANDBOX=1', 'DISABLE_AUTOUPDATER=1', 'CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0',
      'GSTACK_TELEMETRY=off', 'BROWSER=none', 'GSTACK_CHROMIUM_NO_SANDBOX=1',
      ...(musl ? ['USE_BUILTIN_RIPGREP=0'] : []),
    ].join('\n') + '\n');
    // Dec 26 (as-designed arms): the owner's Codex login, copied into this container only; never into runDir.
    if (ARMS[arm].codex) { docker(['exec', name, 'mkdir', '-p', '/root/.codex']); docker(['cp', join(process.env.HOME, '.config/stack-bench/codex/auth.json'), `${name}:/root/.codex/auth.json`]); }
    const wrapper = join(runDir, 'claude.sh');
    writeFileSync(wrapper, `#!/bin/sh\nexec docker exec --env-file '${envFile}' -e CLAUDE_CODE_OAUTH_TOKEN -e ANTHROPIC_API_KEY -w '${c.workdir}' '${name}' claude "$@"\n`);
    chmodSync(wrapper, 0o755);

    const prompts = ARMS[arm].prompts.map(p => p.replace('{TASK}', t.instruction));
    const extraArgs = ['--disallowedTools', 'WebFetch', 'WebSearch'];
    // (the main session is Opus 5.6 at high effort in every arm, via --model/--effort in lib/session.mjs,
    // except tstack-design, which starts on Haiku at its default effort exactly as tstack's launcher does)
    // Dec 26: any pstack home (pstack, pstack-cc) gets its plugin at /root/plugins/pstack; for home 'pstack' this is as before.
    if (/^pstack(-|$)/.test(ARMS[arm].home || arm)) extraArgs.push('--plugin-dir', '/root/plugins/pstack');
    // Auth: the subscription token, (BENCH_AUTH=credits) a second account's token paid from its credits, or (BENCH_AUTH=api) the Console API key. Never written to the run folder.
    const env = { PATH: process.env.PATH, HOME: process.env.HOME };
    if (process.env.BENCH_AUTH === 'credits') env.CLAUDE_CODE_OAUTH_TOKEN = readToken(join(process.env.HOME, '.config/stack-bench/credits-token'));
    else if (process.env.BENCH_AUTH === 'api') env.ANTHROPIC_API_KEY = readFileSync(join(process.env.HOME, '.config/stack-bench/api-key'), 'utf8').trim();
    else env.CLAUDE_CODE_OAUTH_TOKEN = token;
    const s = await runSession({ cwd: runDir, env, prompts, logDir: runDir, claudeBin: wrapper, capMs: capMin * 60e3, extraArgs,
      ...(ARMS[arm].mainModel ? { model: ARMS[arm].mainModel } : ARMS[arm].pinModel ? { model: PIN } : {}), ...(ARMS[arm].effort === null ? { effort: null } : {}) });

    // Stop the agent and its helpers, then capture the change (commits included) and the transcripts.
    // Not every image has pkill: walk /proc instead.
    try { docker(['exec', name, 'sh', '-c', 'for p in /proc/[0-9]*; do grep -qs /opt/claude/bin/claude $p/cmdline && kill -9 ${p#/proc/} 2>/dev/null; done; true']); } catch {}
    docker(['exec', '-w', c.workdir, name, 'sh', '-c',
      `rm -f .git/index.lock; git add -A >/dev/null 2>&1; git diff --cached --binary ${base} > /tmp/model.patch; git reset -q; true`]);
    // Dec 27: tstack's full lane builds on its own job branch (tstack/<job>) and lands it in the owner's branch only
    // when told "save" (tstack-ship). When the checkout holds no source change, grade what that save would land:
    // the newest tstack job branch (not a builder's -A/-B/-T branch) against the base. The checkout's patch is kept.
    let capturedFrom = 'checkout';
    try {
      const jb = docker(['exec', '-w', c.workdir, name, 'sh', '-c',
        `grep '^diff --git a/' /tmp/model.patch | grep -qv '^diff --git a/.tstack/' && exit 0; ` +
        `b=$(git for-each-ref --sort=-committerdate --format='%(refname:short)' 'refs/heads/tstack/*' | grep -vE -- '-[A-Z]$' | head -1); ` +
        `[ -n "$b" ] || exit 0; [ "$(git rev-parse "$b")" = "${base}" ] && exit 0; ` +
        `cp /tmp/model.patch /tmp/model.checkout.patch; git diff --binary ${base} "$b" -- . ':(exclude).tstack' > /tmp/model.patch; echo "$b"`]).trim();
      if (jb) { capturedFrom = jb; docker(['cp', `${name}:/tmp/model.checkout.patch`, join(runDir, 'model.checkout.patch')]); }
    } catch {}
    docker(['cp', `${name}:/tmp/model.patch`, join(runDir, 'model.patch')]);
    try { docker(['cp', `${name}:/root/.claude/projects`, join(runDir, 'projects')]); } catch {}
    if (ARMS[arm].codex) { try { docker(['cp', `${name}:/root/.codex/sessions`, join(runDir, 'codex-sessions')]); } catch {} }
    const repo = upstreamRepo(id);
    const logs = readRun({ configDir: runDir, streamFile: join(runDir, 'stream.jsonl'), wallMs: s.wallMs,
      allowed: ARMS[arm].realModels ? ['claude-opus-5-6', 'claude-sonnet-5-6', 'claude-fable-5-2', 'claude-haiku-5-5'] : [PIN],
      leakMarkers: repo ? [`github.com/${repo}/pull`, `github.com/${repo}/commit`, `api.github.com/repos/${repo}`] : [] });
    // Dec 27: Claude Code reports a usage limit as an ordinary final message; such a run did not happen, so it ends as
    // 'infra' (the scheduler then pauses for the limit and reruns it) instead of being graded as an empty attempt.
    if (s.endedBy === 'done' && (s.lastResult || '').length < 300 && /hit your (weekly|session|daily|usage)? ?limit|limit \u00b7 resets|^Claude AI usage limit reached/i.test(s.lastResult || '')) s.endedBy = 'infra'; // Dec 27: only Claude Code's own short limit line (a task's text can mention usage limits)
    // Dec 27: the plan's Codex quota ran out mid-run, so gstack's Codex reviewer did not run as designed:
    // count the run as infra (not graded, not a try) and let the scheduler pause until the quota resets.
    if (ARMS[arm].codex && s.endedBy === 'done') {
      const hits = [];
      const walk = d => { try { for (const f of readdirSync(d, { withFileTypes: true })) { const q = join(d, f.name); if (f.isDirectory()) walk(q); else if (/\.jsonl$/.test(f.name)) { const t = readFileSync(q, 'utf8'); const m = t.match(/hit your usage limit[^"]*/i); if (m || t.includes('CODEX_MODE: quota_exhausted')) hits.push(m ? m[0] : 'CODEX_MODE: quota_exhausted'); } } } catch {} };
      walk(join(runDir, 'codex-sessions')); walk(join(runDir, 'projects'));
      if (hits.length) {
        s.endedBy = 'infra'; s.lastResult = `Codex usage limit: ${hits[0].slice(0, 200)}`;
        const at = /try again at (\d+):(\d+) ?(AM|PM)/i.exec(hits[0]);
        if (at) { const d = new Date(); d.setUTCHours((+at[1] % 12) + (/PM/i.test(at[3]) ? 12 : 0), +at[2], 0, 0); if (d < Date.now()) d.setUTCDate(d.getUTCDate() + 1); s.resetAt = d.getTime(); }
      }
    }
    const row = { task: id, short: short(id), arm, base, auth: process.env.BENCH_AUTH || 'subscription', libc: musl ? 'musl' : 'glibc', endedBy: s.endedBy, turns: s.turns, replies: s.replies, resetAt: s.resetAt,
      wallMs: s.wallMs, totalMs: Date.now() - t0, patchBytes: statSync(join(runDir, 'model.patch')).size, capturedFrom,
      tokens: logs.tokens, violations: logs.violations, leaks: logs.leaks, subagentFiles: logs.subagentFiles, activeMs: logs.activeMs,
      lastResult: (s.lastResult || '').slice(-600), at: new Date().toISOString() };
    writeFileSync(join(runDir, 'run.json'), JSON.stringify(row, null, 2) + '\n');
    return row;
  } finally {
    stopContainer(name);
  }
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const [id, arm] = process.argv.slice(2);
  // Dec 27: while the Codex quota is out, codex arms run only in their own lane (CODEX_LANE=1, its own runs folder).
  // Dec 27 stopping rule (PREREG 18:30Z): no gstack-full start after 20:30Z (codex-stop), no run start after 00:00Z (native-stop).
  if (existsSync('/root/swebp/caps/native-stop')) { console.error('native stop: no new runs'); process.exit(3); }
  if (ARMS[arm]?.codex && existsSync('/root/swebp/caps/codex-stop')) { console.error('codex stop: no new codex-arm runs'); process.exit(3); }
  if (ARMS[arm]?.codex && existsSync('/root/swebp/caps/codex-hold') && !process.env.CODEX_LANE) { console.error('codex hold: this arm runs in the codex lane'); process.exit(3); }
  const cap = process.argv.indexOf('--cap-min');
  const row = await runOne(id, arm, { capMin: cap > 0 ? Number(process.argv[cap + 1]) : (ARMS[arm].capMin || Number(process.env.BENCH_CAP_MIN || 90)) });
  const tok = row.tokens.agent; const sum = tok.input + tok.output + tok.cacheRead + tok.cacheWrite;
  console.log(row.short, arm, row.endedBy, `${(sum / 1e6).toFixed(1)}M`, `${(row.wallMs / 6e4).toFixed(0)}m`, `patch ${row.patchBytes}B`, row.violations.length ? 'VIOLATIONS' : '', row.leaks.length ? 'LEAKS ' + row.leaks : '');
}
