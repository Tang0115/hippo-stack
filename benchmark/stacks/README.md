# Exact versions and configurations of each setup

Everything a setup was given: its pack at an exact version, its prompts, its models and effort, its time cap. The machine-readable definitions are [`../harness/swe-bench-pro/arms.json`](../harness/swe-bench-pro/arms.json) and [`../harness/roadmapbench/arms.json`](../harness/roadmapbench/arms.json). The preregistration ([`../docs/preregistration/PREREG-56.md`](../docs/preregistration/PREREG-56.md)) records the sha256 of every home bundle that existed before the first scored run.

## Shared by every setup

| Item | Version |
|---|---|
| Claude Code | 2.1.354, checksum-verified, in every run folder (`system/init`) |
| Runtime in the container | node 22.23.3, bun 1.5.0 (built into `runtime56.tar` by [`../harness/homes/build-homes-pc.sh`](../harness/homes/build-homes-pc.sh)) |
| Models | `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5`, `claude-fable-5-2` |
| Tools | `--disallowedTools WebFetch WebSearch`, `bypassPermissions` |
| Fixed reply to questions | "Go with your recommendation. Don't push, deploy or open PRs.", up to 3 times per prompt |
| Container | the task's own image, 2 CPUs, 6 GB (10 GB for three large images), network open |
| Codex (as-designed gstack only) | 0.174.0, static binary in `codex56.tar` |

## The packs

| Pack | Source | Version used |
|---|---|---|
| gstack (Garry Tan) | <https://github.com/garrytan/gstack> | 1.113.1.0, commit ec10f546 (committed 19 Dec 2026 22:31 UTC). Installed with `./setup --host claude --no-prefix` |
| pstack, Cursor source tree (Lauren Tan) | <https://github.com/cursor/plugins/tree/main/pstack> | 0.15.51, cursor/plugins commit 37a77f76. Loaded from `plugins/pstack`. Model rule [`../harness/homes/pstack-models.md`](../harness/homes/pstack-models.md) pins every role to Opus at high effort (its header still says 5.5; the harness maps model names to the run's pinned model) |
| pstack Claude Code build (`pstack-cc`) | same repository, `harness/pstack/claude-code` at 37a77f7 | 0.15.51. Same model rule as above |
| pstack as designed (`pstack-cc-full`) | same | `pstack-cc` with the model rule removed, so pstack's own defaults apply |
| HippoStack v4f (frozen base) | [`hippostack/v4f/`](hippostack/v4f/) | tstack commit 48cfd8e, tag v4f-frozen. The snapshot leaves out the design notes (`docs/`) and the improvement backlog (`improve/`), which no run reads |
| HippoStack v4g | v4f + [`hippostack/v4g.patch`](hippostack/v4g.patch) | tstack commit f053635 |
| HippoStack v4j | v4f + [`hippostack/v4j.patch`](hippostack/v4j.patch) | tstack commit 334d425 |
| HippoStack v4k | v4f + [`hippostack/v4k.patch`](hippostack/v4k.patch) | tstack commit 28b4001 |
| HippoStack full team (four-hour round) | v4g + [`hippostack/router-fix-86c2b43.patch`](hippostack/router-fix-86c2b43.patch) | tstack v4g with the router fix from commit 86c2b43. The built home wasn't archived, so its hash can't be checked |

The patches are `git diff` output against the v4f snapshot. Applying each one to a copy of `v4f/` reproduces the version's `shared/solo.md`, `shared/chain.md` and (v4k) `hooks/lead-hands-off.sh` byte for byte. That was checked against the tstack commits on 28 December 2026. The public HippoStack pack at the root of this repository is a later version, renamed from tstack to hippostack.

HippoStack homes were built with [`../harness/homes/build-v4g.sh`](../harness/homes/build-v4g.sh), `build-v4j.sh` and `build-v4k.sh`: copy the source tree, `npm ci`, `./install.sh --hooks`. gstack's Alpine home was rebuilt once with [`../harness/homes/build-gstack-musl.sh`](../harness/homes/build-gstack-musl.sh) (deviation log, 21 Dec).

## Setups

Prompts are sent as separate turns of one session. `{TASK}` is the task's instruction text.

| Setup | Round | Prompts | Session model and effort | Other roles | Cap (SWE / RB) |
|---|---|---|---|---|---|
| `plain` | main | `{TASK}` | Opus 5.6, high | none | 90 / 120 min |
| `plain-parallel` | main | `{TASK}` plus a request to use parallel helper agents (see `arms.json`) | Opus 5.6, high | helpers pinned to Opus 5.6 | 90 / 120 |
| `pstack` | main | `/pstack:poteto-mode {TASK}` | Opus 5.6, high | pinned to Opus 5.6, high | 90 / 120 |
| `gstack` | main | `/autoplan {TASK}`, `Build it.`, `/review`, `/qa` | Opus 5.6, high | pinned to Opus 5.6 | 90 / 120 |
| `tstack-v4g` | main | `/tstack {TASK}` | Haiku 5.5, default (medium) | real models: Fable 5.2, Sonnet 5.6, Opus 5.6 | 90 / 120 |
| `tstack-v4g-opus` | main | `/tstack {TASK}` | Opus 5.6, high | pinned to Opus 5.6 | 90 / 120 |
| `tstack-v4j` | main | `/tstack {TASK}` | Haiku 5.5, default | real models | 90 / 120 |
| `tstack-v4k` | main | `/tstack {TASK}` | Haiku 5.5, default | real models (one Opus 5.6 developer) | 90 / 120 |
| `plain-haiku`, `plain-sonnet` | follow-up | `{TASK}` | Haiku 5.5 or Sonnet 5.6, high | none | 90 / 120 |
| `tstack-haiku`, `tstack-sonnet` | follow-up | `/tstack {TASK}` (v4g home) | pinned model, high | every role pinned to the same model | 90 / 120 |
| `pstack-cc-haiku`, `pstack-cc-sonnet` | follow-up | `/pstack:poteto-mode {TASK}` | pinned model, high | pinned | 90 / 120 |
| `gstack-haiku`, `gstack-sonnet` | follow-up | as `gstack` | pinned model, high | pinned | 90 / 120 |
| `pstack-haiku`, `pstack-sonnet` | follow-up, stopped after 9 SWE tasks | as `pstack` | pinned model, high | pinned | 90 |
| `pstack-cc` | follow-up | `/pstack:poteto-mode {TASK}` | Opus 5.6, high | pinned | 90 / 120 |
| `plain-full` | four-hour | `{TASK}` | Opus 5.6, Claude Code default (medium) | none | 240 |
| `gstack-full` | four-hour | `/office-hours {TASK}`, `/autoplan`, `Build it.`, `/review`, `/qa`, `/gstack-ship` | Opus 5.6, default | gstack's own, plus Codex 0.174.0 (`GSTACK_CODEX_NO_SANDBOX=1`) | 240 |
| `pstack-cc-full` | four-hour | `/pstack:poteto-mode {TASK}` | Opus 5.6, default | pstack's own defaults | 240 |
| `tstack-full` | four-hour | `/tstack Use the full team. {TASK}` | Opus 5.6, default | Fable CTO, Sonnet builders and testers as the pack spawns them | 240 |

"Pinned" means every model alias and `CLAUDE_CODE_SUBAGENT_MODEL` are set to the session model, and the harness records any request served by another model. Two `pstack-cc-haiku` runs broke the pin (report Chapter 11).

The exact prompt strings, environment variables and notes for every setup are in the two `arms.json` files. Where this table and `arms.json` differ, `arms.json` is what ran.
