---
name: hippostack-notebook
description: "hippostack project memory: create, read, update and compact the project's .hippostack/notebook.md and rules.md so hippostack knows each project better every session. Used by /hippostack at the start and end of jobs; call directly for: what do you know about this project, update the notebook, hippostack notebook."
---

# hippostack-notebook

Shapes and limits: `~/.claude/hippostack/shared/project-files.md`.

## init (first hippostack job in a project)

1. Create `.hippostack/` with `notebook.md`, `rules.md` (empty list), `features.md`, `journeys/`.
2. Check `git check-ignore .hippostack/secrets.md` prints the path (the start hook sets this up;
   if not, see `project-files.md`). Don't edit the project's `.gitignore`.
   Append the project's absolute path to `~/.claude/hippostack-projects.txt` (personal, outside the repo) if missing.
3. Fill the notebook's **Map** and **Screens** from reading the project (a Sonnet subagent
   can do the reading; you keep only its summary). 5-15 lines for Map.

## read (start of every job)

Read Map, Screens, Edge cases, Owner taste, the last 5 Jobs, and all of `rules.md`.

## update (end of every job)

Add, newest first. Tag each entry `(source: owner|observed|inferred, files: <paths>)`:
- **Jobs:** `<job-id> | <lane> | <done/rejected/blocked> | hippostack/<job-id>`
- **Decisions:** what was decided and why (one line each)
- **Edge cases:** new ones found and how they were handled
- **Screens/Map:** only if the job changed them
- **Owner taste:** what their approval, rejection or comments say about what they like.
  Write only what they showed. Mark `(tentative)` until seen twice; drop it if contradicted.

## compact (notebook over ~300 lines)

Summarize old Jobs and Decisions into a few lines each. Drop entries whose `files:` no longer
exist (stale). Never drop Edge cases or anything a rule in `rules.md` points to.

## show (owner asks what hippostack knows)

Answer in plain words, short: what the app is, main screens, rules caught, recent jobs.
