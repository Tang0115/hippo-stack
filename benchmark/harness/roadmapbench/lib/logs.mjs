// Read a finished run's logs: token totals, pinning check, active time.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { MODEL, EFFORT } from './sandbox.mjs';

const zero = () => ({ input: 0, output: 0, cacheRead: 0, cacheWrite: 0 });
function lines(file) {
  if (!existsSync(file)) return [];
  return readFileSync(file, 'utf8').split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
}
function jsonlFiles(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true }).flatMap(e => {
    const p = join(dir, e.name);
    return e.isDirectory() ? jsonlFiles(p) : e.name.endsWith('.jsonl') ? [p] : [];
  });
}
// Any numeric field that names a retry/wait delay, on a record about retries, errors or rate limits.
function waitOf(ev) {
  const tag = `${ev.type || ''} ${ev.subtype || ''}`;
  if (!/retry|error|rate_limit/i.test(tag)) return 0;
  let ms = 0;
  for (const [k, v] of Object.entries(ev)) if (typeof v === 'number' && /retry.*(ms|delay)|delay.*ms|wait.*ms/i.test(k)) ms += v;
  return ms;
}

export function readRun({ configDir, streamFile, wallMs, leakMarkers = [], allowed = [MODEL] }) {
  const leaks = new Set();
  const files = jsonlFiles(join(configDir, 'projects'));
  const seen = new Set();
  const agent = { ...zero(), requests: 0 };
  const violations = [];
  const byModel = {};
  for (const f of files) {
    for (const ev of lines(f)) {
      if (ev.type === 'assistant' && leakMarkers.length) {
        for (const c of ev.message?.content || []) {
          if (c.type !== 'tool_use') continue;
          const s = JSON.stringify(c.input || {}).toLowerCase();
          for (const m of leakMarkers) if (s.includes(m.toLowerCase())) leaks.add(`${m} via ${c.name}`);
        }
      }
      if (ev.type !== 'assistant' || !ev.message?.usage) continue;
      const id = ev.requestId || ev.message.id;
      if (seen.has(id)) continue;
      seen.add(id);
      const u = ev.message.usage;
      agent.input += u.input_tokens || 0;
      agent.output += u.output_tokens || 0;
      agent.cacheRead += u.cache_read_input_tokens || 0;
      agent.cacheWrite += u.cache_creation_input_tokens || 0;
      agent.requests++;
      const bm = (byModel[ev.message.model] ||= { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 });
      bm.input += u.input_tokens || 0; bm.output += u.output_tokens || 0; bm.cacheRead += u.cache_read_input_tokens || 0; bm.cacheWrite += u.cache_creation_input_tokens || 0;
      const where = `${f.split('/projects/')[1]} ${id}`;
      if (!allowed.includes(ev.message.model)) violations.push(`model ${ev.message.model} at ${where}`);
      else if (ev.effort && ev.effort !== EFFORT) violations.push(`effort ${ev.effort} at ${where}`);
    }
  }
  const reported = {};
  const background = zero();
  let waitMs = 0;
  for (const ev of lines(streamFile)) {
    waitMs += waitOf(ev);
    if (ev.type !== 'result' || !ev.modelUsage) continue;
    for (const [m, u] of Object.entries(ev.modelUsage)) {
      const t = (reported[m] ||= zero());
      t.input += u.inputTokens || 0; t.output += u.outputTokens || 0;
      t.cacheRead += u.cacheReadInputTokens || 0; t.cacheWrite += u.cacheCreationInputTokens || 0;
    }
  }
  for (const [m, t] of Object.entries(reported)) if (m !== MODEL) for (const k of Object.keys(t)) background[k] += t[k];
  return {
    tokens: { agent, reported, background, byModel },
    violations,
    leaks: [...leaks],
    subagentFiles: files.filter(f => f.includes('/subagents/')).length,
    waitMs,
    activeMs: Math.max(0, wallMs - waitMs),
    wallMs,
  };
}
