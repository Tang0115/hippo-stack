#!/usr/bin/env node
// hippostack report check: the owner report must be plain words with the required sections.
//   node report-check.mjs <report.md>     exit 0 = OK, 1 = send back (reasons on stdout)
import { readFileSync } from 'node:fs';

const text = readFileSync(process.argv[2], 'utf8');
const lines = text.split('\n');
const problems = [];

for (const s of ['WHAT CHANGED', 'CHECK IT YOURSELF', 'NOT TESTED', 'NEXT?', 'My pick']) {
  if (!text.includes(s)) problems.push(`missing section: ${s}`);
}

// CHECK IT YOURSELF must give at least two numbered click steps.
const ci = text.indexOf('CHECK IT YOURSELF');
if (ci >= 0) {
  const rest = text.slice(ci).split('\n').slice(1);
  const end = rest.findIndex((l) => /^[A-Z][A-Z /?&-]{3,}/.test(l.trim()));
  const steps = (end < 0 ? rest : rest.slice(0, end)).filter((l) => /^\s*\d+[.)]\s+\S/.test(l)).length;
  if (steps < 2) problems.push(`CHECK IT YOURSELF has ${steps} numbered steps; give at least 2 click steps with what they'll see`);
}

// Words a non-technical owner shouldn't have to decode. Say what happened in their terms instead.
const JARGON = [
  'commit', 'commits', 'committed', 'branch', 'merge', 'merged', 'repo', 'repository', 'worktree',
  'localStorage', 'sessionStorage', 'API', 'JSON', 'regex', 'refactor', 'refactored', 'component',
  'DOM', 'CSS', 'JavaScript', 'npm', 'git', 'harness', 'journey', 'trace', 'diff', 'render', 'renders',
  'rendered', 'router', 'routing', 'hash', 'ISO', 'console', 'endpoint', 'function', 'variable',
  'module', 'Playwright', 'headless', 'viewport', 'selector', 'null', 'undefined', 'boolean', 'schema',
];
const jargon = new RegExp(`\\b(${JARGON.join('|')})\\b`, 'gi');
// Lines that are allowed to be technical: labels and the fixed NEXT? choices.
const skip = /^\s*(Lane:|Recording:|Screenshots:|Nothing \/ save|.*\/ save \/ push)/;

lines.forEach((line, i) => {
  if (skip.test(line)) return;
  const n = i + 1;
  for (const w of line.matchAll(jargon)) problems.push(`line ${n}: "${w[0]}" is jargon; say it in plain words`);
  const d = line.match(/\b\d{4}-\d{2}-\d{2}\b/);
  if (d) problems.push(`line ${n}: raw date "${d[0]}"; write it like "Dec 11"`);
  const c = line.match(/`[^`]+`/);
  if (c) problems.push(`line ${n}: code ${c[0]}; describe it instead`);
  const f = line.match(/\b[\w-]+\.(js|mjs|ts|tsx|css|html|json|py|md)\b/);
  if (f && !c) problems.push(`line ${n}: file name "${f[0]}"; the owner doesn't need it`);
});

if (problems.length) {
  console.log('SEND BACK (report):\n- ' + problems.join('\n- '));
  process.exit(1);
}
console.log('REPORT OK');
