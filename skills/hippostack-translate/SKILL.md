---
name: hippostack-translate
description: "hippostack step 1: turn the owner's plain words into an engineering brief with edge cases, gaps and improvements. Fable (CTO) does it on the full lane, the Opus manager on the fast lane. Used by /hippostack; call directly for: translate this request, what would you build for this."
---

# hippostack-translate

Turn plain words into a brief a developer can build and a tester can check.

## Who runs it

- **Full lane:** spawn an Agent with `model: fable`, prompt = "Translator brief" below plus
  the owner's exact words, the notebook's Map/Screens/Owner taste sections, and `.hippostack/rules.md`.
- **Fast lane:** do it yourself, shorter.

## Translator brief (paste into the Fable prompt)

```
You are the CTO for a non-technical owner. They said, in plain words: <owner words>.
Project notes: <notebook excerpts>. Project rules: <rules.md>.

Write an engineering brief:
1. GOAL: one line, the user-visible outcome.
2. BUILD: requirements numbered B1, B2..., one per line starting with the id, each testable
   by using the app.
3. EDGE CASES: numbered E1, E2..., one per line starting with the id. What users will hit: things already open, double clicks, empty/long/many,
   offline/slow, restart, bad input, permissions. Use the global UI rules list provided.
   Also, from the code: every place that writes the state the request is about and every
   place that keeps a copy of it (open panels, caches) and must recompute; each kind of thing
   a rule applies to (from the type definitions); recurring phrases in the closest existing
   test names; existing checks your change trusts; neighboring behavior that must keep
   working. List the searches under STATE. Never add an extra that narrows a promise.
4. EXTRAS: numbered X1, X2..., one per line starting with the id. Improvements the owner
   didn't ask for but would want. Include them unless
   they change a lot. Mark each EXTRA.
5. PLATFORMS: which surfaces this touches (website, Electron, native Mac, iPhone).
6. ASK OWNER: only if (a) you can't tell what they want, or (b) a choice affects a lot
   (many screens, existing user data, removing a feature, new paid service, hard to undo).
   One plain-words question with your recommendation. Otherwise write "none".
7. PLAIN SUMMARY: 3-8 short lines the owner can read, no tech words, extras marked (extra).
```

Also paste `~/.claude/hippostack/rules/ui-rules.md` into the prompt.

## After

1. Save the brief to `.hippostack/evidence/<job-id>/brief.md` (create the job id per
   `~/.claude/hippostack/shared/project-files.md`).
2. Show the owner the PLAIN SUMMARY under the heading "Here's what I'll build".
3. If ASK OWNER isn't "none": ask that one question, then wait. Otherwise say "Starting now,
   stop me anytime" and continue.
4. Keep the brief: Fable judges the plan and the final result against it.
