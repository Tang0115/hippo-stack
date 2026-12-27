#!/usr/bin/env node
// hippostack cost line: adds up every model request of the job (the main session and its helpers) from
// Claude Code's own session logs, and estimates dollars at API list prices (shared/prices.json;
// cache reads 0.1x and cache writes 1.25x of the input price). Counts every session that worked in
// this project folder since the job opened.
//   node cost.mjs <project> <job-id>      writes <evidence>/cost.json, prints one plain line
import { existsSync, mkdirSync, readdirSync, readFileSync, realpathSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';

const [project, jobId] = process.argv.slice(2);
const at = /^(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)/.exec(jobId ?? '');
if (!project || !at) {
  console.error('usage: node cost.mjs <project> <job-id>');
  process.exit(2);
}
const ev = join(project, '.hippostack', 'evidence', jobId);
const prices = JSON.parse(readFileSync(join(import.meta.dirname, '..', 'shared', 'prices.json'), 'utf8'));
const since = new Date(+at[1], at[2] - 1, +at[3], +at[4], +at[5]).getTime();

const walk = (dir) => (existsSync(dir) ? readdirSync(dir, { withFileTypes: true }) : []).flatMap((f) => {
  const p = join(dir, f.name);
  return f.isDirectory() ? walk(p) : p.endsWith('.jsonl') && statSync(p).mtimeMs >= since ? [p] : [];
});
const projects = join(process.env.CLAUDE_CONFIG_DIR || join(homedir(), '.claude'), 'projects');
const folders = new Set([resolve(project), existsSync(project) ? realpathSync(project) : resolve(project)]);
const files = [...folders].flatMap((d) => walk(join(projects, d.replace(/[^A-Za-z0-9]/g, '-'))));

const requests = new Map(); // a request is logged several times as it streams: keep the last
const helpers = new Set();
let first = Infinity, last = 0;
for (const file of files) {
  for (const text of readFileSync(file, 'utf8').split('\n')) {
    let e;
    try { e = JSON.parse(text); } catch { continue; }
    const t = Date.parse(e.timestamp);
    if (e.type !== 'assistant' || !e.message?.usage || !(t >= since)) continue;
    const model = ['fable', 'opus', 'sonnet', 'haiku'].find((m) => String(e.message.model).includes(m));
    if (!model) continue;
    requests.set(e.message.id, { model, u: e.message.usage });
    if (file.includes('/subagents/')) helpers.add(file);
    first = Math.min(first, t); last = Math.max(last, t);
  }
}

const byModel = {};
let usd = 0;
for (const { model, u } of requests.values()) {
  const [input, output, read, write] = [u.input_tokens, u.output_tokens, u.cache_read_input_tokens, u.cache_creation_input_tokens].map((x) => x || 0);
  const m = (byModel[model] ??= { calls: 0, tokens: 0 });
  m.calls += 1;
  m.tokens += input + output + read + write;
  usd += ((input + read * 0.1 + write * 1.25) * prices[model].input + output * prices[model].output) / 1e6;
}
const totalTokens = Object.values(byModel).reduce((a, m) => a + m.tokens, 0);
const known = requests.size > 0;
const result = {
  byModel, helpers: helpers.size, totalTokens,
  totalMinutes: known ? Math.round((last - first) / 6000) / 10 : null,
  estimateUsd: known ? Math.round(usd * 100) / 100 : null,
};
mkdirSync(ev, { recursive: true });
writeFileSync(join(ev, 'cost.json'), JSON.stringify(result, null, 2));
console.log(known
  ? `This job: ${result.totalMinutes} min, ${(totalTokens / 1e6).toFixed(1)}M tokens, ` +
    `${helpers.size || 'no'} helper${helpers.size === 1 ? '' : 's'}; roughly $${usd.toFixed(2)} at API prices`
  : 'This job: cost unknown (no session log found)');
