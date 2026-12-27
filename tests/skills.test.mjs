import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const root = join(import.meta.dirname, '..');
const skillsDir = join(root, 'skills');
const EXPECTED = [
  'hippostack',
  'hippostack-translate',
  'hippostack-plan',
  'hippostack-build',
  'hippostack-test',
  'hippostack-report',
  'hippostack-notebook',
  'hippostack-ship',
  'hippostack-debug',
  'hippostack-resume',
  'hippostack-improve',
  'hippostack-overnight',
  'hippostack-upgrade',
  'hippostack-specialists',
];
const MAX_BYTES = 6144;

function frontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) return null;
  const out = {};
  for (const line of m[1].split('\n')) {
    const kv = line.match(/^([a-z-]+):\s*(.*)$/);
    if (kv) out[kv[1]] = kv[2].replace(/^["']|["']$/g, '');
  }
  return out;
}

test('every expected skill exists', () => {
  const found = existsSync(skillsDir) ? readdirSync(skillsDir).sort() : [];
  assert.deepEqual(found, [...EXPECTED].sort());
});

for (const name of EXPECTED) {
  test(`${name}: frontmatter, size, references`, () => {
    const file = join(skillsDir, name, 'SKILL.md');
    assert.ok(existsSync(file), `${file} missing`);
    const text = readFileSync(file, 'utf8');
    const fm = frontmatter(text);
    assert.ok(fm, 'frontmatter block missing');
    assert.equal(fm.name, name, 'frontmatter name must match folder');
    assert.ok(fm.description && fm.description.length > 20, 'description missing or too short');
    assert.ok(statSync(file).size <= MAX_BYTES, `over ${MAX_BYTES} bytes`);
    for (const [, rel] of text.matchAll(/~\/\.claude\/hippostack\/([\w./-]+[\w])/g)) {
      assert.ok(existsSync(join(root, rel)), `references missing file ${rel}`);
    }
  });
}

test('router names every other skill', () => {
  const text = readFileSync(join(skillsDir, 'hippostack', 'SKILL.md'), 'utf8');
  for (const name of EXPECTED.slice(1)) assert.ok(text.includes(name), `router misses ${name}`);
});
