# hippostack solo job: the one page you need

You do the whole job yourself, in the project folder the owner uses, with at most two small helpers: the
test-title lister (step 3) and one reviewer (step 5). Read this page once. Don't read the other hippostack files unless a step below sends you there.
`<home>` below = your home folder (run `echo $HOME`); write it out in full in code.

Keep the conversation small (past ~100K tokens every step costs several times more):
read each file once (search with grep -n, then read only the lines you need), never re-read
whole files to check an edit, put independent commands in one call, pipe long command output
through `| tail -20`, and don't print or open screenshots or logs, just their paths.
Never set a timer or scheduled wakeup in a solo job, and never poll: a helper's answer and a background
command's result reach you on their own, and a timer left running holds the finished job open.

## 1. Open (the start hook did most of it)
Job id = first line of `.hippostack/active-job`, start commit = second line. Evidence folder = `.hippostack/evidence/<job-id>/`.

**The project's own rules come first.** Run
`grep -n -i "worktree\|branch\|test\|lint\|commit" AGENTS.md CLAUDE.md CONTRIBUTING.md 2>/dev/null | head -40`
and read those lines. Where they say where to work or which checks to run, they beat this page. Only two
things never give way: commit, push, pull request and deploy need the owner's approval, and the report format.
If they ask for a separate worktree or branch: `git worktree add <project>/../.hippostack-worktrees/<project-name>/<job-id> -b hippostack/<job-id>`,
write that full path into `<evidence folder>/work-copy`, and do all your edits and tests there. Link the
dependency folders the main folder already installed (e.g. `node_modules`) instead of installing again. Keep the
evidence in the main folder's `.hippostack/`, and leave the work copy uncommitted.

## 2. Brief (in the evidence folder, `brief.md`)
**The owner's words decide.** When they say how something should behave, build that, even if existing setups
will then behave differently: name that effect under NOT TESTED / RISKS. Don't stop to ask instead of building.
Numbered items, one per line: `B1 ...` (asked for), `E1 ...` (edge cases), `X1 ...` (extras).
**At most 12 items in all.** The checks below are checks on your diff, not features to add: write an E item
only when the owner's words or something that works today is behind it. Every way a user can do an action the
owner names is covered by the owner's words. Find the ways in the code, not from memory: `grep -rn` the field
that action changes (x, width, the list) and name each place that writes it for the user (pointer, keyboard, a
panel or form, undo). List them all on that action's one line, not as separate items. Use the code, not memory:
- **Every input, every reader.** Name the result each promise is about and the inputs it is
  worked out from. `grep -n` every action that changes an input, above all the ones that
  don't update the result today: those are the bugs. Put your rule where they all pass
  through; if no such place exists, one E item per action. Then find every place that keeps
  a copy of the result (an open panel or menu, a cache, a memo): it must update the moment an
  input changes, while it is open, not the next time it opens. One E item each. List the
  hits under `STATE:` at the end of brief.md.
- **Every kind.** List the kinds from the type definitions (item types, states, every operator or
  option a setting accepts) and say what each promise does for each kind. Code that handles some
  and lets the rest fall into a `default` is unfinished: handle each, or name it in the report.
- **Learn from the test names.** In the closest existing test files run
  `grep -n "it(\|test(\|describe(" <files> | tail -80`. Each phrase that recurs in the names
  (while open, only for, by its shortcut too, after undo) is something these maintainers
  test: apply each one to your change as an E item.
- **Check what you lean on.** If your change trusts an existing answer (an applies, visible,
  enabled or valid check; a bounds or list function), test that answer for each kind first
  and fix it if it is wrong.
- **The rule may already exist.** Before you write one, `grep -rn` the names of its inputs (the type,
  the field, the operator) in the same folder, then the whole package. If other code already decides
  the same thing (a query, a filter, a validator, a sibling feature), call it.
  If you can't, read it and copy its edge behavior row by
  row: empty list, null, upper and lower case, accents, unknown value. One E item per row.
  **Two pieces of code already decide it?** The one that produces the owner's real data (the query,
  the server) is right; a lookalike helper may differ from it. Compare them row by row before you lean on one.
- **Touch only what was asked.** Each value, screen or default your change newly alters beyond the
  owner's words needs its reason in `decisions.tsv`; no reason, leave it as it was. Reusing a
  bigger helper because it is handy often changes more than was asked.
- **The same request in a second place.** If another screen or renderer offers the user the same feature
  through the same underlying call, or says it mirrors this file, make the identical minimal change there
  too: it is a B item, and the report names it. Similar bugs in other actions are not the same request:
  report them, don't fix them.
- **No exceptions the owner didn't state.** A promise covers everything its words cover
  ("in search results" means every kind of search). Never write an X item that narrows a promise.
- **Neighbors.** Behavior next to yours that your change could disturb and no existing test
  covers: one E item each.
- **A bug?** B1 is what should happen instead. Before any fix, write a test in the project's
  suite that does what the user did and fails the way they saw; run it and
  see it fail. Write the first place things go wrong in one line in `decisions.tsv` and fix it
  there, not where it shows. Then search for the same mistake in sibling code (the same call,
  the same assumption) and list each hit as an E item.
Then the usual user checks, only those your change touches: lists (what's left out, order,
empty state), dates, text from users (blank, very long, shown as text), popups (Enter, Esc,
no second copy), destructive actions (ask or undo; the same click twice), old saved data still
loads, phone width.

**Risky job?** The change touches login, permissions, secrets, payments, or data users already have.
Before you build, read the checklists that apply in `<home>/.claude/hippostack/shared/checks/`
(`security.md`, `money.md`, `data.md`, `flows.md`, `contracts.md`) and add E items from them.

## 3. Test titles (start right after the brief, before you build)
Spawn one Agent (`model: sonnet`, `run_in_background: true`). Give it only the owner's exact
words, the project path and the closest test file, never your brief:
```
List up to 20 test titles a maintainer of this project would write for this request:
"<owner words>". Project: <path>. Match the style of the test names in <closest test file>.
Titles only, one per line, no code, no other text.
```
Build while it works. Its titles are guesses, not requests. Add one as an E item only if it follows
from the owner's words or from how the code behaves today. Never add one that changes something
the owner didn't mention. Log the ones you leave out in one line in `decisions.tsv`.

## 4. Build
Run the checks the project's rules name (none named: the area's tests and the type check) and save the
result: that is the baseline. Run the whole suite only if the project's rules ask for it.
Read each file you change once; make all edits to it in one go. Fix real bugs you see on the way.

## 5. Prove it
**Project tests first.** One test per B item: a table test with one row per way on that item's line, each row
doing the action that way. "It already works that way" is a claim: it needs its row too, and a row that fails
is a bug to fix, not a note. No row per kind unless your code branches on the kind. Plus one test per E item
only where your code branches.
Add them to the existing test file for the area, and don't replace its shared mocks or setup. Aim for no
more test lines than about twice your source lines. Name tests the way this
project does, without brief ids. Tie them to the brief in `<evidence folder>/items.tsv`, one line per
test or group: `<ids><TAB><part of the test's full name>`, e.g. `B1 E2<TAB>closes on Escape`.
Copy setup from the closest existing test. If one test fights the test tools twice, drop it and
list it under NOT TESTED; don't debug the tools. Run yours and the area's existing tests with a
JSON report, then turn it into proof:
`node <home>/.claude/hippostack/drivers/suite-results.mjs <raw.json> <evidence folder>/suite/results.json <evidence folder>/items.tsv`
Never loosen a test to pass. Every test that passed in the baseline must still pass.

**Last check:** every B item has a passing test. Then the same checks as the baseline, together in one
command, once. Compare failing test names with the baseline in that same command, and never investigate
a failure the baseline already had. After a later fix, rerun only the check that failed and the tests for
the files you touched. Finish any stash or revert first, then start the reviewer (below) and run this while it reads.
When you start the reviewer, `touch <evidence folder>/review.pending`; delete it as soon as its answer is in.
While that file exists, ending your turn to wait is fine.

**One fresh reviewer**, on every job that changes logic (skip it only for wording, styling or a
one-line fix). When your tests pass, spawn one Agent (`model: fable`,
`effort: high`; if Fable is unavailable, `model: opus`):
```
Review a change. Read only: don't edit files, start the app or run the whole test suite.
Project: <path>. See the change with `git diff <start commit>` and `git status` (new files).
The owner asked: "<owner words>". The brief: <path to brief.md>. Checklists, if risky: <paths>.
Find what would go wrong for a real user: a promise not kept, someone seeing or changing what
they must not, the same action done twice, a failure halfway, old saved data, behavior that
changed without being asked for. Also look for a kind, operator or option the change skips or lets
fall through, and for code in this project that already decides the same thing (above all the query or
server that produces the data) and answers differently for an empty list, null, letter case or accents.
Open only files the change touches, files that call it, and that existing code.
For each: file:line, the steps that break it, the smallest fix. At most 3, worst first, 150 words.
None? Answer NO FINDINGS.
```
Check each finding in the code yourself. Fix it if your change gives a wrong answer for an input the owner's
words cover (an empty list, null, letter case, accents, a kind or operator), above all where it answers differently
from the code that produces the real data; or if it breaks something that worked before your change. Fix it with
the smallest edit and a test row, and prefer deleting your own extra code. Never add a cache, timer, ref or special
case for speed, style or code you didn't change: those findings go in the report under NOT TESTED / RISKS, one
line each. One round only.

**Then the real app**, only if you changed layout, styling or markup that tests can't see.
Otherwise don't start the app: log "journey skipped: tests prove every item" in
`decisions.tsv` and go on. When you do need it, one journey, at most 3 shots:
`.hippostack/journeys/<feature>.mjs`, run with `node`. Start the app first (see the project's README).
```js
import { launchWeb, expectVisible, expectText, checkNoOverflow }
  from '<home>/.claude/hippostack/drivers/harness.mjs';
const run = await launchWeb(URL, { evidenceDir: process.env.HIPPOSTACK_EVIDENCE_DIR ?? '<evidence folder>/<feature>' });
const { page, evidence } = run;
// for each visible item: do what a user does, then record with an id starting with the item id:
await expectText(page, evidence, 'B1-overdue-shows', 'li:has-text("Late") .overdue', 'Overdue');
await evidence.shot(page, 'project-page');   // take a shot of EVERY changed screen
await run.close(); await evidence.save();
```
Each `shot` automatically checks phone width, long names, tall buttons, raw dates, console
errors, and readable contrast in light and dark mode. Any `auto-*` failure in `results.json` is
a real problem: fix it and rerun. If the change moves no layout (drawing on a canvas, logic
behind an existing screen), pass `{ auto: false }` to `launchWeb` and shoot only what changed.
Then close out (step 7).

## 6. Report (`report.md` in the evidence folder, plain words, no code or file names)
Write it once, after the reviewer's answer is in. Say something works only if a test you ran shows it.
Anything else goes under NOT TESTED / RISKS as "not checked". If the work is in a separate work copy (step 1), the first
CHECK IT YOURSELF step gives that copy's full path, and NEXT? also offers "copy into your main folder"
(`git -C <copy> add -N . && git -C <copy> diff HEAD | git -C <project> apply`), run only when the owner says so.
Say "work copy", not the git word for it.
```
✔ Done: <what a user can now do>
Lane: solo
WHAT CHANGED FOR THE USER
  <1-3 lines>
PROOF
  Everything you asked for: <n> of <n> done and proven. Screenshots: <evidence folder>
CHECK IT YOURSELF (about 2 min)
  1. <click step>
  2. <click step>
  3. Expect: <what they'll see>
NOT TESTED / RISKS
  <honest list, or "None I know of">
NEXT?
  Nothing / save / push / open a pull request / deploy.
  My pick: <one> because <reason>.
```

## 7. Close
Write these three in one go: the report; one line for the job in `.hippostack/notebook.md` (missing?
create it: Map, Screens, Jobs, 10 lines at most, from what you already read); real friction with
hippostack in `<evidence>/friction.md` (one line each, or "none"). Then one command, until every item
is `pass` and it says REPORT OK:
`node <home>/.claude/hippostack/drivers/trace.mjs <project> <job-id>; node <home>/.claude/hippostack/drivers/report-check.mjs <report.md> && touch <evidence>/friction.done`
Stop the app server you started (save its PID when you start it: `npm start & echo $! > <evidence>/server.pid`,
then `kill $(cat <evidence>/server.pid)`). Never kill processes by name.
Leave the work in the project folder (or the work copy, if step 1 says so), not committed, so the owner can try it right away. If they
pre-approved saving, commit; never push or deploy.
Your **final message** is the report itself (paste `report.md`), even after fixing anything the
end-of-job check asked for. Never end with a note about the checks.
