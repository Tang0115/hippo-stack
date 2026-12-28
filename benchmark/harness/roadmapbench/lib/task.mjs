// SWE-Bench Pro V2 tasks, containers and paths. Everything lives under SWEBP_ROOT (the benchmark data volume).
import { readFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';

export const S = process.env.SWEBP_ROOT || '/data/swebp'; // SWEBP_ROOT: other machines (the home PC)
export const TASKS = process.env.SWEBP_TASKS || join(S, 'SWE-bench_Pro-os/v2/tasks'); // RoadmapBench: rb-data
export const RUNS = process.env.SWEBP_RUNS || join(S, 'runs');
export const HOMES = join(S, 'homes');

// Preregistered exclusions: open upstream issues that make the task broken, underspecified or its grader lenient.
export const EXCLUDED = {
  'instance_ansible__ansible-40ade1f84b8bb10a63576b0ac320c13f57c87d34-v6382ea168a93d80a64aab1fbd8c4f02dc5ada5bf': '#139 underspecified',
  'instance_ansible__ansible-d72025be751c894673ba85caa063d835a0ad3a8c-v390e508d27db7a51eece36bb6d9698b63a5b638a': '#139 underspecified',
  'instance_flipt-io__flipt-c1728053367c753688f114ec26e703c8fdeda125': '#140 lenient verifier',
  'instance_internetarchive__openlibrary-630221ab686c64e75a2ce253c893c033e4814b2e-v93c53c13d5f9b383ebb411ee7750b49dcd1a34c6': '#120 broken',
};

export function hardTasks() {
  // SWEBP_IDS: a file of task ids (RoadmapBench pick: lines like rb-data/<name>)
  if (process.env.SWEBP_IDS) return readFileSync(process.env.SWEBP_IDS, 'utf8').split('\n').map(l => l.trim().split('/').pop()).filter(Boolean);
  return readFileSync(join(S, 'SWE-bench_Pro-os/v2/hard51_ids.txt'), 'utf8').split('\n').filter(Boolean).filter(id => !EXCLUDED[id]);
}

// Short readable name: repo + first 8 of the commit.
export function short(id) {
  if (!id.startsWith('instance_')) return id.replace(/-roadmap$/, '');
  const m = id.match(/^instance_([^_]+)__([^-]+(?:-[^-0-9a-f][^-]*)*)-([0-9a-f]{8})/);
  return m ? `${m[2]}-${m[3]}` : id.slice(9, 40);
}

export function upstreamRepo(id) {
  const m = id.match(/^instance_([^_]+)__(.+?)-[0-9a-f]{40}/);
  return m ? `${m[1]}/${m[2]}` : null;
}

export function taskInfo(id) {
  const dir = join(TASKS, id);
  const toml = readFileSync(join(dir, 'task.toml'), 'utf8');
  const image = toml.match(/^docker_image\s*=\s*"([^"]+)"/m)[1];
  return { id, dir, image, instruction: readFileSync(join(dir, 'instruction.md'), 'utf8').trim(), testsDir: join(dir, 'tests') };
}

export const docker = (args, opts = {}) => execFileSync('docker', args, { encoding: 'utf8', maxBuffer: 1 << 28, ...opts });

// Same resources for every arm. NodeBB is known to be OOM-killed at 4 GB.
export function startContainer(name, image) {
  try { docker(['rm', '-f', name], { stdio: 'ignore' }); } catch {}
  const mem = /NodeBB|webclients|element/i.test(image) ? '10g' : '6g';
  docker(['run', '-d', '--name', name, '--platform', 'linux/amd64', '--cpus', '2', '--memory', mem,
    '-u', 'root', '--entrypoint', 'sleep', image, 'infinity'], { stdio: ['ignore', 'pipe', 'pipe'] });
  const env = JSON.parse(docker(['inspect', '--format', '{{json .Config.Env}}', image]) || '[]') || [];
  const path = (env.find(e => e.startsWith('PATH=')) || 'PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin').slice(5);
  const workdir = docker(['exec', name, 'sh', '-c', 'cd /app 2>/dev/null && pwd || (cd /testbed && pwd)']).trim();
  return { name, path, workdir };
}

export function stopContainer(name) { try { docker(['rm', '-f', name], { stdio: 'ignore' }); } catch {} }

export function readToken(path = join(process.env.HOME, '.config/stack-bench/token')) {
  if (!existsSync(path)) throw new Error(`missing ${path}`);
  return readFileSync(path, 'utf8').trim();
}
