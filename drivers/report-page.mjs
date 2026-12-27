#!/usr/bin/env node
// hippostack report page: turns a job's report.md, screenshots, recordings and results into one
// local web page the owner can look at.
//   node report-page.mjs <project> <job-id> [--no-open]     writes <evidence>/report.html
import { spawnSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const [project, jobId, flag] = process.argv.slice(2);
if (!project || !jobId) {
  console.error('usage: node report-page.mjs <project> <job-id> [--no-open]');
  process.exit(2);
}
const ev = join(project, '.hippostack', 'evidence', jobId);
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const readJson = (p) => (existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : null);

function walk(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).sort().flatMap((n) => {
    const p = join(dir, n);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}
const files = walk(ev).filter((p) => !p.includes(`${'/'}regression${'/'}`));
const rel = (p) => relative(ev, p);

// Report text: first line is the headline, ALL-CAPS lines start sections.
const reportLines = (existsSync(join(ev, 'report.md')) ? readFileSync(join(ev, 'report.md'), 'utf8') : 'No report yet').split('\n');
const headline = reportLines.find((l) => l.trim()) ?? '';
const failed = headline.trim().startsWith('✖');
let body = '';
let block = [];
const lineHtml = (l) => {
  const t = l.trim();
  const cls = /^(FAILED|✖)/i.test(t) ? 'bad' : /^(Passed|✔)/i.test(t) ? 'ok' : '';
  return cls ? `<span class="${cls}">${esc(l)}</span>` : esc(l);
};
const flush = () => {
  const text = block.join('\n').replace(/^\n+|\n+$/g, '');
  if (text.trim()) body += `<div class="text">${text.split('\n').map(lineHtml).join('\n')}</div>`;
  block = [];
};
for (const line of reportLines.slice(reportLines.indexOf(headline) + 1)) {
  const t = line.trim();
  const m = t.match(/^([A-Z][A-Z /?&!-]{2,}?)\s*(\(.*\))?$/);
  if (m) { flush(); body += `<h2>${esc(m[1])}${m[2] ? ` <span class="sub">${esc(m[2])}</span>` : ''}</h2>`; }
  else block.push(line);
}
flush();
const cut = body.indexOf('<h2>');
const intro = cut < 0 ? body : body.slice(0, cut);
body = cut < 0 ? '' : body.slice(cut);

// Screenshots: before/after pairs side by side, the rest in a grid; recordings as videos.
const images = files.filter((p) => /\.(png|jpe?g|webp)$/i.test(p));
const key = (p) => p.replace(/^.*\//, '').replace(/^\d+-/, '').replace(/\.\w+$/, '');
const used = new Set();
let pairs = '';
for (const b of images.filter((p) => /-before$/.test(key(p)))) {
  const base = key(b).replace(/-before$/, '');
  const a = images.find((p) => key(p) === `${base}-after` && p.startsWith(b.replace(/[^/]*$/, '')));
  if (!a) continue;
  used.add(b); used.add(a);
  pairs += `<div class="pair"><figure><img src="${esc(rel(b))}"><figcaption>Before: ${esc(base)}</figcaption></figure>` +
    `<figure><img src="${esc(rel(a))}"><figcaption>After: ${esc(base)}</figcaption></figure></div>`;
}
const grid = images.filter((p) => !used.has(p)).map((p) =>
  `<figure><a href="${esc(rel(p))}"><img src="${esc(rel(p))}" loading="lazy"></a><figcaption>${esc(key(p))}</figcaption></figure>`).join('');
const videos = files.filter((p) => /\.(webm|mp4)$/i.test(p)).map((p) =>
  `<figure><video controls src="${esc(rel(p))}"></video><figcaption>${esc(rel(p).replace(/\/?recording\.\w+$/, '') || 'recording')}</figcaption></figure>`).join('');

// Results and the item trace.
const results = files.filter((p) => p.endsWith('results.json')).flatMap((p) =>
  (readJson(p)?.results ?? []).map((r) => ({ ...r, where: rel(p).replace(/\/?results\.json$/, '') })));
const resultRows = results.map((r) =>
  `<tr class="${r.pass ? 'ok' : 'bad'}"><td>${r.pass ? '✔' : '✖'}</td><td>${esc(r.ruleId)}</td><td>${esc(r.note ?? '')}</td><td>${esc(r.where)}</td></tr>`).join('');
const trace = readJson(join(ev, 'trace.json'))?.items ?? [];
const traceRows = trace.map((t) =>
  `<tr class="${t.status === 'pass' ? 'ok' : 'bad'}"><td>${t.status === 'pass' ? '✔' : '✖'}</td><td>${esc(t.id)}</td><td>${esc(t.text)}</td><td>${esc(t.status)}</td></tr>`).join('');

const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(headline)}</title>
<style>
  :root { --ink:#1d1d1f; --muted:#6e6e73; --line:#e5e5ea; --ok:#1a7f37; --bad:#c62828; }
  body { font: 16px/1.5 -apple-system, system-ui, sans-serif; color: var(--ink); max-width: 1100px; margin: 0 auto; padding: 40px 24px 80px; }
  h1 { font-size: 28px; margin: 0 0 8px; color: ${failed ? 'var(--bad)' : 'var(--ok)'}; }
  h2 { font-size: 13px; letter-spacing: .04em; color: var(--muted); margin: 32px 0 8px; border-top: 1px solid var(--line); padding-top: 16px; }
  .text { white-space: pre-wrap; }
  .text .bad { color: var(--bad); } .text .ok { color: var(--ok); }
  h2 .sub { text-transform: none; letter-spacing: 0; font-weight: 400; }
  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin: 16px 0; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 16px; }
  figure { margin: 0; } img, video { width: 100%; border: 1px solid var(--line); border-radius: 8px; display: block; }
  figcaption { font-size: 13px; color: var(--muted); margin-top: 4px; }
  table { border-collapse: collapse; width: 100%; font-size: 14px; } td { padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
  tr.ok td:first-child { color: var(--ok); } tr.bad td:first-child { color: var(--bad); } tr.bad { background: #fff5f5; }
</style></head><body>
<h1>${esc(headline)}</h1>
${intro}
${trace.length ? `<h2>EVERYTHING YOU ASKED FOR</h2><table>${traceRows}</table>` : ''}
${pairs ? `<h2>BEFORE AND AFTER</h2>${pairs}` : ''}
${videos ? `<h2>RECORDINGS</h2><div class="grid">${videos}</div>` : ''}
${body}
${grid ? `<h2>SCREENSHOTS</h2><div class="grid">${grid}</div>` : ''}
${resultRows ? `<h2>EVERY CHECK</h2><table>${resultRows}</table>` : ''}
</body></html>`;

const out = join(ev, 'report.html');
writeFileSync(out, html);
console.log(out);
if (flag !== '--no-open' && process.platform === 'darwin') spawnSync('open', [out]);
