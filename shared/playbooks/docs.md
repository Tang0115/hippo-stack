# Playbook: docs

For "write docs", "explain how to use it", "update the docs". Fast lane. Finish line: the named
reader can follow every page to the result it promises, and every command and step in it ran
for real during this job.

## 1. Reader and kind
1. Name the reader in brief.md: "has never seen the app", "a developer setting it up", "the
   owner running it live". One reader per page.
2. One kind per page, never mixed: **tutorial** (learn by building one thing), **how-to** (get
   one task done), **reference** (look up every option), **explanation** (why it works this way).
3. Items: one B item per page or task (`B1 A new user goes from nothing to a running app with the
   README`), plus `E1 Every command in the docs ran`, `E2 Every picture is from this job`,
   `E3 Every link and anchor opens`.

## 2. Learn what the app really does
1. Start from a fresh copy (temp folder, empty data, per `safety.md`) and set it up as the reader
   would. Each snag you hit is a sentence the docs need.
2. Do each task the page will teach through a journey (`.hippostack/journeys/docs-<task>.mjs`) that
   clicks exactly the steps you will write. Its shots become the page's pictures: copy them into
   the docs folder. Delete old pictures this job didn't retake.
3. Reference pages come from the code: list every command flag, setting, env variable or route,
   count them, and cover the same count.

## 3. Write
- Numbered steps, one action each. After a step that changes the screen, say what they see.
- Buttons in **bold** exactly as labeled; commands, paths and settings in code.
- A tutorial shows a working result by step 3. A how-to opens with the goal, not background.
- Talk to the reader as "you". Short sentences. No "simply", "just" or "easy".
- Commands that deploy, send messages, charge money or touch live data: mark them in the doc,
  and run only their test mode. No test mode: list them under NOT TESTED.

## 4. Prove it
1. Run every command block on the changed pages, in order, in a fresh temp copy, with one
   `<evidence folder>/docs/check.mjs` (the `check(id, cmd)` pattern in `migrate.md`). One result per
   block: `E1-readme-step3-npm-start`. Start servers in the background; pass = `curl -sf <url>`.
2. Each page's journey records its `B<n>-...` results. A short script opens every relative link
   and anchor and records `E3-...`.
3. Setup pages and tutorials get a blind reader: one helper (`model: haiku`) with only the page
   and an empty folder: "Follow this page exactly as written. Stop at the first step that fails
   or is unclear. Reply with the step number and what happened, under 100 words." A stop is a
   doc bug: fix the page and rerun.
4. `trace.mjs <project> <job-id>`: every item `pass`.

## After a change (update mode)
1. From `git diff <base>...HEAD`, list what a reader could notice: a new, renamed or removed
   command, option, setting, screen, default or error message. One item per change.
2. Grep the docs for each old name and each touched screen. Change those lines only; leave every
   other sentence alone. A change with no page yet gets a section on the page its reader uses.
3. Changelog: add entries; never reword or delete old ones. Version number: ask the owner.
4. Prove only the touched pages, as in step 4, and retake only their pictures.

## Report
What the reader can now do, one line per page with its link. "Commands in the docs: n of n ran."
Pages this job didn't touch that may now be out of date: list them.
