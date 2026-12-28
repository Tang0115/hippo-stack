# tstack

A personal Claude Code skill pack: a hybrid of gstack and pstack, built so you can say
what you want in plain words and get back results with proof.

## How it works

```
You (plain words)
  -> Fable (CTO)        turns your words into a real engineering job, adds edge cases and extras
  -> Opus (manager)     plans it; Fable checks the plan
  -> Sonnet (developer) builds it; Opus reviews and sends fixes back
  -> Sonnet (tester)    uses the real app, headless, like a person would
  -> Fable              final check
  -> You                a results report: proof, how to check it yourself, what wasn't tested
```

Agents hand off through one shared job folder, numbered items (B1, E1, X1) that run from your
words to the proof, and a fixed answer form that's rejected when it claims "done" without proof
(`shared/handoffs.md`, `drivers/trace.mjs`, `drivers/handback.mjs`).

Helpers are used sparingly, the way gstack and pstack do it: jobs up to ~30 files are done by
one session in your project folder (solo lane), plus one fresh reviewer when the job is risky (login,
payments, permissions, existing data). The full team above is only for jobs too big for one session; helpers get a short context pack instead of re-reading the project, a
model and effort per role, a 300-word answer limit, cheap read-only scouts for bulk reading, and
risk reviewers only when the change touches login, payments, data or complex flows.

Opus asks Fable mid-job only when stuck (the same fix failed twice).
Nothing is saved, pushed, or deployed until you say so, every time.

## It gets better

- **Per project:** `.tstack/notebook.md` grows every job; rules you catch become checks that run
  every time; every saved test reruns as a safety net on each job (failures retried once, flaky
  ones flagged).
- **tstack itself:** after each job the tester and manager log what got in their way
  (`improve/inbox.md`). `tstack-improve` applies small fixes on its own when tstack's tests still
  pass, and tells you in one line. Big changes wait in `improve/proposals.md` for your OK
  ("show tstack ideas"). Rules seen in 2+ projects become global rules.

## Guard rails

- `./install.sh --hooks` adds two hooks to `~/.claude/settings.json` (backup kept):
  - **ask before shipping:** inside a tstack project, any push, PR, merge, publish or deploy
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
- **Overnight mode:** `/tstack overnight: <list>` works through a queue, never ships, leaves a
  morning summary.
- **Overlap control:** gstack's qa/review/ship and pstack's poteto-mode stay typeable but no
  longer jump in on their own (`install.sh --hooks`; undone by `--uninstall`).

## Specialists

Expert jobs run through tstack's own chain (plain report, proof, ask before shipping), via
`tstack-specialists`, `shared/specialists.md` and one playbook each in `shared/playbooks/`:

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

Automatic risk reviewers read tstack's own checklists in `shared/checks/` (security, money,
data, flows, contracts). gstack's iPhone bridge and image mockups are used as optional extras
only when installed.

## Install

New computer:

```bash
git clone https://github.com/Tang0115/tstack.git ~/tstack && ~/tstack/setup.sh
```

Update later: type `/tstack upgrade` in Claude Code, or run `~/.claude/tstack/upgrade.sh`.

Uninstall: `./install.sh --uninstall` (removes only tstack's links and hooks).

## Use

Type `tstack` in a terminal (starts Claude Code on **Haiku**, the cheap default), or in any
Claude Code session type `/tstack ...`. tstack steps up to Opus on its own when a job is risky or
Haiku's own checks keep failing (the model ladder in `shared/chain.md`).

Measured on a 13-file job, 3 runs each, blind review: Haiku produced code as correct and clean as
Opus at about 1/27 of the cost. Its weak spots (phone layout, report wording) are now checked
automatically: every screenshot is re-checked at phone width, with very long text, for raw
dates, for readable contrast, and in the app's dark mode; the report is rejected until it's in
plain words; and a /tstack job can't finish without a real test run.

Examples:

```
/tstack add dark mode to settings
/tstack the save button sometimes does nothing
/tstack test the checkout flow
/tstack where was I
/tstack ship it
```

## What it keeps in your project

`.tstack/` holds the project notebook (gets smarter every job), rules you caught that the
tester missed (checked every run after), how to launch and test the app, and test scripts.
Recordings/screenshots (`.tstack/evidence/`) and test logins (`.tstack/secrets.md`) are
gitignored.

## Testing

| App | Status |
|---|---|
| Website | ready, headless Playwright |
| Electron | ready, window kept off-screen |
| iPhone | set up on demand (needs Xcode; tstack asks first) |
| Native Mac | set up on demand in the VMPal VM (tstack asks first) |

Global rules every user expects live in `rules/ui-rules.md`. Five have automatic checks
(click outside closes, Esc closes, no stacked dialogs, double-click runs once, content fits the window).

## Layout

```
skills/      tstack (router), translate, plan, build, test, report, notebook, ship, debug, resume, improve, overnight, upgrade
shared/      chain, principles, safety, report template, project files, journeys (how to write tests)
rules/       global UI rules, look rules, worst-case values
drivers/     harness.mjs (headless web/Electron + checks), regress.mjs (safety net), trace.mjs,
             handback.mjs, report-page.mjs, cost.mjs, ios-doctor.sh, macos-vm.md
setup.sh     first-time install;  upgrade.sh  update from GitHub
hooks/       end-of-job.sh (Stop hook: notebook + friction log)
improve/     inbox (friction), done, proposals (waiting for you); your project list is ~/.claude/tstack-projects.txt (not in the repo)
tests/       npm test: harness checks, skill lint, installer
docs/        design spec and build plan
```

## Develop

`npm test` runs everything. Skills must stay ≤ 6 KB and every `~/.claude/tstack/...` path
they mention must exist (the lint checks both).
