<img src="assets/images/hippostack-emblem.png" alt="HippoStack emblem: a hippo in a suit" width="140">

# HippoStack

A Claude Code skill pack: a hybrid of gstack and pstack, built so you can say
what you want in plain words and get back results with proof.

## Benchmark: did the management team help? (December 2026)

I built HippoStack because my own Claude allowance runs out, then tested whether it saves anything. The full write-up is **[TECHNICAL_REPORT.md](TECHNICAL_REPORT.md)** (review draft, 28 December 2026).

**Question.** Does a workflow pack (gstack, pstack or HippoStack) solve more coding tasks than plain Claude Code on the same model, and what does it cost?

**Scope.** 47 SWE-Bench Pro issues (the V2 HARD subset minus 4) and 19 RoadmapBench release tasks. One run per task and setup, headless, with a fixed reply to any question. Three rounds:

| Round | Dates (UTC) | Counted results | Result |
|---|---|---|---|
| Main, Opus 5.6 at high effort | Dec 21 to 26 | 528 | Plain Claude Code solved 46 of 47 issues and had the best RoadmapBench score (0.888 mean reward, 16 of 19 full solves). No setup solved an issue plain missed. gstack cost about 9x plain per issue, my Haiku-led versions about the same as plain while solving 41 |
| Smaller models (Haiku 5.5, Sonnet 5.6) | Dec 22 to 27 | 612 rows | No pack beat plain on the same model. Every pack cost more. gstack was clearly worse on RoadmapBench |
| Each tool as its author ships it, 4-hour cap | Dec 27 | 223 | None did clearly better than plain, at about 2x (pstack) to 45x (gstack) plain's Claude tokens. Exploratory, and gstack covers only 16 + 9 tasks because its Codex allowance ran out |

**Strongest caveat.** I built HippoStack, and I ran one go per task on public benchmarks with the network open. A one or two task difference is noise. Dollar figures are estimates at API list prices. Most runs used a subscription.

**Check it yourself (free, offline, no model calls):**

```
pip install -r benchmark/requirements.txt
bash benchmark/rebuild.sh                  # charts and tables from the published data
python3 -I benchmark/checks/check_all.py   # numbers, denominators, charts and links
```

Data dictionary, preregistrations, deviation logs, exact stack versions, the runner and graders, the Diesel experiment, the claim ledger and [reproduction steps](benchmark/REPRODUCE.md) are in [`benchmark/`](benchmark/README.md). Limitations: report [Chapter 17](TECHNICAL_REPORT.md#17-limitations-and-fine-print). Illustrations are in [`assets/images/`](assets/images/) and the 30 charts in [`benchmark/charts/`](benchmark/charts/). To cite it, use [`CITATION.cff`](CITATION.cff).

## How it works

You say what you want in plain words. hippostack picks a lane for the job, does it, and hands back a
results report: proof, how to check it yourself, and what wasn't tested.

**Most jobs: solo lane, on Haiku.** The `hippostack` launcher starts the session on Haiku (in a
measured 13-file job it wrote code as correct and clean as Opus, at about 1/27 of the cost. On the
public benchmark above, the Haiku-led versions solved fewer tasks than plain Opus).
Any job one session can do, up to about 30 files, is done by that one session: a short brief,
the build, a test for every promised item, the report. A risky job (login, permissions, payments,
existing user data) is handed to one Opus helper to do, plus one fresh reviewer: not a team. If
Haiku's own proof still fails after two honest fixes, it hands the rest to Opus.

**Too big for one session: fast lane.** Over about 30 files and work that splits into independent
parts: Opus manages, Sonnet helpers build and test in parallel, Opus reviews. No Fable.

**Too big for one session and risky, or when you ask for "the full team": full lane.**

```
You (plain words)
  -> Fable (CTO)        turns your words into a real engineering job, adds edge cases and extras
  -> Opus (manager)     plans it; Fable checks the plan
  -> Sonnet (developer) builds it; Opus reviews and sends fixes back until it passes
  -> Sonnet (tester)    uses the real app, headless, like a person would
  -> Opus               checks the evidence
  -> Fable              final check
  -> You                the results report
```

Why solo is the default: in hippostack's own trials, helpers on a 13-file job cost 3x and took
5x as long for the same result, and a full team on an 18-file risky job cost about 15x, because
each helper re-reads the project. The full team stays one sentence away ("use the full team").

Agents hand off through one shared job folder, numbered items (B1, E1, X1) that run from your
words to the proof, and a fixed answer form that's rejected when it claims "done" without proof
(`shared/handoffs.md`, `drivers/trace.mjs`, `drivers/handback.mjs`). Helpers get a short context
pack instead of re-reading the project, a model and effort per role, and a 300-word answer limit.
Nothing is saved, pushed, or deployed until you say so, every time.

## Known limits

- **The full lane waits for "save".** It builds on its own job branch (`hippostack/<job-id>`) and lands
  the work in your branch only when you say "save" (`hippostack-ship`). Run unattended, the work stays
  on that branch.
- **Start the full team on Opus.** On the Haiku session the `hippostack` launcher starts, the full lane
  mostly doesn't happen: the Haiku manager writes the code itself. The full lane's plan and review
  steps are Opus (`shared/chain.md`), so start that session on Opus.

## It gets better

- **Per project:** `.hippostack/notebook.md` grows every job; rules you catch become checks that run
  every time; every saved test reruns as a safety net on each job (failures retried once, flaky
  ones flagged).
- **hippostack itself:** after each job the tester and manager log what got in their way
  (`improve/inbox.md`). `hippostack-improve` applies small fixes on its own when hippostack's tests still
  pass, and tells you in one line. Big changes wait in `improve/proposals.md` for your OK
  ("show hippostack ideas"). Rules seen in 2+ projects become global rules.

## Guard rails

- `./install.sh --hooks` adds two hooks to `~/.claude/settings.json` (backup kept):
  - **ask before shipping:** inside a hippostack project, any push, PR, merge, publish or deploy
    makes Claude ask you, even if an agent ignores the rules.
  - **end of job:** once a report is written, Claude can't stop until the notebook and the
    friction log are updated.
- The tester never touches your real app data: fresh browser, fresh Electron profile, test
  database or account per run.
- Big jobs get a second "break it" tester that never sees the test plan.

## More

- **Report page:** every report also opens as a local web page with before/after screenshots
  side by side and the recordings, so you can judge by looking.
- **Phone pings** when a long job finishes or needs you.
- **Look check:** contrast, gradient text, emoji icons, tiny buttons, plus a screenshot review
  for spacing, alignment and AI tells (`rules/look-rules.md`).
- **Cost line:** "This job: 12 min, Fable used 3 times, roughly $X" (helpers only, API prices).
- **Overnight mode:** `/hippostack overnight: <list>` works through a queue, never ships, leaves a
  morning summary.
- **Overlap control:** gstack's qa/review/ship and pstack's poteto-mode stay typeable but no
  longer jump in on their own (`install.sh --hooks`; undone by `--uninstall`).

## Specialists

Expert jobs run through hippostack's own chain (plain report, proof, ask before shipping), via
`hippostack-specialists`, `shared/specialists.md` and one playbook each in `shared/playbooks/`:

| Area | Playbook | Proof |
|---|---|---|
| Design (new look, options) | `design.md` | 3 real-page options rendered light/dark/phone, look rules |
| Docs | `docs.md` | every step in the docs run; blind reader for setup pages |
| Security audit | `security-audit.md` | map of every way in; findings with line, who, harm, local repro |
| Live check | `live-check.md` | read-only page checks and speed against a saved baseline |
| iPhone | `iphone.md` | simulator shots light/dark/large text, XCUITest results (`drivers/ios.mjs`) |
| Performance | `faster.md` | before/after medians and spread (`drivers/measure.mjs`) |
| Never breaks | `never-breaks.md` | state machine plus tests over every event order |
| Big migrations | `migrate.md` | phase by phase, each green before the next |

Automatic risk reviewers read hippostack's own checklists in `shared/checks/` (security, money,
data, flows, contracts). gstack's iPhone bridge and image mockups are used as optional extras
only when installed.

## Install

New computer:

```bash
git clone https://github.com/Tang0115/hippo-stack.git ~/hippostack && ~/hippostack/setup.sh
```

Update later: type `/hippostack upgrade` in Claude Code, or run `~/.claude/hippostack/upgrade.sh`.

Uninstall: `./install.sh --uninstall` (removes only hippostack's links and hooks).

## Use

Type `hippostack` in a terminal (starts Claude Code on **Haiku**, the cheap default), or in any
Claude Code session type `/hippostack ...`. hippostack steps up to Opus on its own when a job is risky or
Haiku's own checks keep failing (the model ladder in `shared/chain.md`).

Measured on a 13-file job, 3 runs each, blind review: Haiku produced code as correct and clean as
Opus at about 1/27 of the cost. That's one job. On the 66 benchmark tasks in the technical report,
Haiku-led HippoStack solved fewer than plain Opus, and Haiku never escalated to Opus on its own. Its weak spots (phone layout, report wording) are now checked
automatically: every screenshot is re-checked at phone width, with very long text, for raw
dates, for readable contrast, and in the app's dark mode; the report is rejected until it's in
plain words; and a /hippostack job can't finish without a real test run.

Examples:

```
/hippostack add dark mode to settings
/hippostack the save button sometimes does nothing
/hippostack test the checkout flow
/hippostack where was I
/hippostack ship it
```

## What it keeps in your project

`.hippostack/` holds the project notebook (gets smarter every job), rules you caught that the
tester missed (checked every run after), how to launch and test the app, and test scripts.
Recordings/screenshots (`.hippostack/evidence/`) and test logins (`.hippostack/secrets.md`) are
gitignored.

## Testing

| App | Status |
|---|---|
| Website | ready, headless Playwright |
| Electron | ready, window kept off-screen |
| iPhone | set up on demand (needs Xcode; hippostack asks first) |
| Native Mac | set up on demand in the VMPal VM (hippostack asks first) |

Global rules every user expects live in `rules/ui-rules.md`. Five have automatic checks
(click outside closes, Esc closes, no stacked dialogs, double-click runs once, content fits the window).

## Layout

```
skills/      hippostack (router), translate, plan, build, test, report, notebook, ship, debug, resume, improve, overnight, upgrade
shared/      chain, principles, safety, report template, project files, journeys (how to write tests)
rules/       global UI rules, look rules, worst-case values
drivers/     harness.mjs (headless web/Electron + checks), regress.mjs (safety net), trace.mjs,
             handback.mjs, report-page.mjs, cost.mjs, ios-doctor.sh, macos-vm.md
setup.sh     first-time install;  upgrade.sh  update from GitHub
hooks/       end-of-job.sh (Stop hook: notebook + friction log)
improve/     inbox (friction), done, proposals (waiting for you); your project list is ~/.claude/hippostack-projects.txt (not in the repo)
tests/       npm test: harness checks, skill lint, installer
```

## Develop

`npm test` runs everything. Skills must stay ≤ 6 KB and every `~/.claude/hippostack/...` path
they mention must exist (the lint checks both).

## Credits

hippostack takes its inspiration from two skill packs, and calls some of their skills directly (see Specialists):

- **[gstack](https://github.com/garrytan/gstack)** by Garry Tan: one command that routes plain requests to playbooks, plus the review, QA and ship workflows and the design, docs, security and monitoring skills.
- **[pstack](https://github.com/cursor/plugins/tree/main/pstack)** by Lauren Tan ([poteto](https://x.com/poteto)): the depth-first, quality-over-throughput way of working, sparing use of helpers, and the performance and technical-writing playbooks.

hippostack's own parts are the plain-words job flow (brief, proof for every item, owner report), the Fable / Opus / Sonnet / Haiku roles, the project notebook and self-improvement loop, and the guard-rail hooks. Credit for the ideas above goes to their authors.

## License

MIT, see [LICENSE](LICENSE). gstack and pstack keep their own licences (both MIT). The benchmark tasks come from SWE-Bench Pro and RoadmapBench and stay under their own terms.
