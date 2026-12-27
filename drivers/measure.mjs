#!/usr/bin/env node
// Turn a speed or memory number into hippostack proof. Runs a command N times and records the median,
// min and max as one result in a results.json that trace.mjs reads.
//   node measure.mjs --id B1-page-opens --under 1000 [--runs 7] [--warmup 1] [--unit ms]
//     [--from-output] [--compare before.json] --out <file>.json -- <command> [args...]
// Default number: wall time of the command in ms. --from-output: the last number the command
// prints instead (a page-load time, MB of memory). --over N instead of --under N when higher wins.
// --compare: says whether the change moved the number beyond noise (the before and after ranges
// don't overlap). The out file keeps other ids' results. Exit 0 pass, 1 fail, 2 usage error.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';

const argv = process.argv.slice(2);
const dash = argv.indexOf('--');
const cmd = dash >= 0 ? argv.slice(dash + 1) : [];
const opts = {};
for (let i = 0; i < (dash >= 0 ? dash : argv.length); i++) {
  const k = argv[i].replace(/^--/, '');
  if (k === 'from-output') opts[k] = true;
  else opts[k] = argv[++i];
}
const limit = Number(opts.under ?? opts.over);
const lowerWins = opts.over === undefined;
if (!/^[BEX]\d+(-|$)/.test(opts.id ?? '') || !opts.out || !cmd.length || !Number.isFinite(limit)) {
  console.error('usage: node measure.mjs --id B1-name (--under N | --over N) --out results.json -- <command>');
  process.exit(2);
}
const runs = Number(opts.runs ?? 7), warmup = Number(opts.warmup ?? 1), unit = opts.unit ?? 'ms';

const samples = [];
let error = '';
for (let i = 0; i < warmup + runs && !error; i++) {
  const t0 = performance.now();
  const r = spawnSync(cmd[0], cmd.slice(1), { encoding: 'utf8', maxBuffer: 64 << 20 });
  const ms = performance.now() - t0;
  if (r.status !== 0) error = `run ${i + 1} failed (exit ${r.status ?? r.error?.code}): ${(r.stderr || '').trim().split('\n').pop()}`;
  const num = opts['from-output'] ? Number((r.stdout ?? '').trim().match(/(-?\d+(?:\.\d+)?)\D*$/)?.[1]) : ms;
  if (!error && !Number.isFinite(num)) error = `run ${i + 1} printed no number`;
  if (!error && i >= warmup) samples.push(num);
}

const sorted = [...samples].sort((a, b) => a - b);
const round = (n) => Math.round(n * 10) / 10;
const mid = sorted.length >> 1;
const median = sorted.length ? round(sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2) : null;
const min = sorted.length ? round(sorted[0]) : null, max = sorted.length ? round(sorted.at(-1)) : null;
const pass = !error && (lowerWins ? median < limit : median > limit);
let note = error || `median ${median} ${unit} (min ${min}, max ${max}, ${runs} runs), target ${lowerWins ? '<' : '>'} ${limit} ${unit}`;

let vsBefore;
if (opts.compare && !error) {
  const old = (JSON.parse(readFileSync(opts.compare, 'utf8')).results ?? []).find((r) => r.ruleId === opts.id);
  if (old) {
    const better = lowerWins ? max < old.min : min > old.max;
    const worse = lowerWins ? min > old.max : max < old.min;
    vsBefore = better ? 'better' : worse ? 'worse' : 'no measurable difference';
    note += `; before median ${old.median} ${unit}: ${vsBefore}`;
  }
}

const result = { ruleId: opts.id, pass, median, min, max, runs, unit, samples: sorted.map(round), note, source: 'measure', ...(vsBefore ? { vsBefore } : {}) };
const kept = existsSync(opts.out) ? (JSON.parse(readFileSync(opts.out, 'utf8')).results ?? []).filter((r) => r.ruleId !== opts.id) : [];
const results = [...kept, result];
mkdirSync(dirname(opts.out), { recursive: true });
writeFileSync(opts.out, JSON.stringify({ summary: { source: 'measure', total: results.length }, results }, null, 2));
console.log(`${opts.id}: ${pass ? 'pass' : 'FAIL'}, ${note}`);
process.exit(pass ? 0 : 1);
