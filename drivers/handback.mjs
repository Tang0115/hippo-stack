#!/usr/bin/env node
// hippostack hand-back check: reads a helper's answer on stdin and rejects it when it doesn't follow
// the form in shared/handoffs.md. Exit 0 = accepted, 1 = send it back (reasons on stdout).
import { readFileSync } from 'node:fs';

const text = readFileSync(0, 'utf8');
const KEYS = ['STATUS', 'ITEMS', 'PROOF', 'CHANGED', 'FINDINGS', 'QUESTION', 'GOT IN MY WAY'];
const fields = {};
let current = null;
for (const line of text.split('\n')) {
  const m = line.match(/^\s*(STATUS|ITEMS|PROOF|CHANGED|FINDINGS|QUESTION|GOT IN MY WAY)\s*:\s*(.*)$/);
  if (m) { current = m[1]; fields[current] = m[2]; continue; }
  if (current) fields[current] += `\n${line}`;
}
for (const k of KEYS) fields[k] = (fields[k] ?? '').trim();
const empty = (v) => !v || /^(n\/?a|none|-)$/i.test(v);

const problems = [];
const status = fields.STATUS.toUpperCase();
if (!['DONE', 'BLOCKED', 'NEEDS DECISION'].includes(status)) {
  problems.push('STATUS must be DONE, BLOCKED or NEEDS DECISION');
}
if (status === 'DONE') {
  if (empty(fields.PROOF)) problems.push('DONE needs PROOF: the commands you ran and their real output, or screenshots');
  const failed = [...fields.ITEMS.matchAll(/\b([BEX]\d+)\s*✖/g)].map((m) => m[1]);
  if (failed.length) problems.push(`DONE but items failed: ${failed.join(', ')}. Fix them or report BLOCKED`);
}
if (status === 'NEEDS DECISION' && !/pick/i.test(fields.QUESTION)) {
  problems.push('NEEDS DECISION needs a QUESTION with the options and "My pick: ... because ..."');
}
if (status === 'BLOCKED' && empty(fields.PROOF) && empty(fields.QUESTION)) {
  problems.push('BLOCKED needs what you tried (PROOF) or what you need (QUESTION)');
}

const words = text.split(/\s+/).filter(Boolean).length;
if (words > 300) problems.push(`hand-back is ${words} words; keep it under 300 words: trim PROOF to the decisive lines and save long logs to a file you link`);

if (problems.length) {
  console.log('SEND BACK:\n- ' + problems.join('\n- '));
  process.exit(1);
}
console.log(`ACCEPTED: ${status}`);
