#!/usr/bin/env node
// hippostack safety net: rerun every saved journey from past jobs so a new change can't quietly
// break something an earlier job proved.
//   node regress.mjs <project> <current-job-id> [--skip feature-a,feature-b]
// Journeys are saved per feature (<feature>.mjs). --skip names the features this job already ran.
// Each journey runs with HIPPOSTACK_EVIDENCE_DIR pointing into
// <project>/.hippostack/evidence/<current-job-id>/regression/<journey>/.
// Writes regression.json there. Exit 0 when every journey passed, 1 otherwise.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const [project, jobId, ...rest] = process.argv.slice(2);
const skipAt = rest.indexOf('--skip');
const skip = new Set(skipAt >= 0 ? (rest[skipAt + 1] ?? '').split(',').filter(Boolean) : []);
if (!project || !jobId) {
  console.error('usage: node regress.mjs <project> <current-job-id>');
  process.exit(2);
}

const journeysDir = join(project, '.hippostack', 'journeys');
const outDir = join(project, '.hippostack', 'evidence', jobId, 'regression');
mkdirSync(outDir, { recursive: true });

// Leave out what the tester already ran this job: --skip features and old-style <job-id>*.mjs files.
const names = existsSync(journeysDir)
  ? readdirSync(journeysDir)
      .filter((f) => f.endsWith('.mjs') && !f.startsWith(jobId))
      .sort()
      .map((f) => f.replace(/\.mjs$/, ''))
      .filter((name) => !skip.has(name))
  : [];

function runOne(name, evidenceDir) {
  mkdirSync(evidenceDir, { recursive: true });
  const r = spawnSync('node', [join(journeysDir, `${name}.mjs`)], {
    cwd: project,
    env: { ...process.env, HIPPOSTACK_EVIDENCE_DIR: evidenceDir },
    encoding: 'utf8',
    timeout: 5 * 60 * 1000,
  });
  const resultsFile = join(evidenceDir, 'results.json');
  if (r.status !== 0 || !existsSync(resultsFile)) {
    const why = (r.stderr || r.error?.message || 'no results.json written').trim().split('\n');
    const line = why.find((l) => /Error/.test(l)) ?? why.at(-1);
    return { name, status: 'errored', note: line ?? 'crashed' };
  }
  const { summary, results } = JSON.parse(readFileSync(resultsFile, 'utf8'));
  const failedIds = results.filter((x) => !x.pass).map((x) => x.ruleId);
  return {
    name,
    status: summary.failed === 0 ? 'pass' : 'fail',
    note: failedIds.length ? `failed: ${failedIds.join(', ')}` : `${summary.passed} passed`,
  };
}

// A failure gets one retry from a fresh start. Passing only on retry = flaky (still reported).
const journeys = names.map((name) => {
  const evidenceDir = join(outDir, name);
  const first = runOne(name, evidenceDir);
  if (first.status === 'pass') return first;
  const retry = runOne(name, join(outDir, `${name}.retry`));
  if (retry.status === 'pass') return { name, status: 'flaky', note: `first run: ${first.note}; passed on retry` };
  return first;
});

const count = (s) => journeys.filter((j) => j.status === s).length;
const summary = {
  journeys: journeys.length,
  passed: count('pass'),
  failed: count('fail'),
  errored: count('errored'),
  flaky: count('flaky'),
};
writeFileSync(join(outDir, 'regression.json'), JSON.stringify({ summary, journeys }, null, 2));
console.log(`regression: ${summary.passed}/${summary.journeys} journeys passed` +
  (summary.journeys - summary.passed
    ? `, ${summary.failed} failed, ${summary.errored} errored, ${summary.flaky} flaky`
    : ''));
process.exit(summary.passed === summary.journeys ? 0 : 1);
