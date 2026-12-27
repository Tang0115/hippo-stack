# Owner report

The owner is like an executive who doesn't read code. They care about results and how to
check them. Write for them.

## Template

```
✔ Done: <one line: what a user can now do or see>        (or ✖ Not done: <why>)
Lane: fast | full

WHAT CHANGED FOR THE USER
  <1-3 plain lines>

PROOF
  Recording: <evidence>/recording.webm   Screenshots: <evidence folder>
  Tested on: website ✔  desktop ✔  iPhone NOT TESTED (Xcode not set up)
  Edge cases tried: <N> passed, <M> failed
    <the 3-6 most meaningful, in plain words>
  Everything you asked for: <n> of <n> done and proven   (from trace.json; list any that aren't)
  Safety net: <n> earlier tests rerun, all still pass   (or list what broke)
  hippostack improved itself: <plain words>                 (omit when nothing changed)
  Looks: <n> problems found, <m> fixed                  (from the look pass)
  This job: <min>, <tokens>, <helpers>; roughly $<x>   (cost.mjs)

CHECK IT YOURSELF (about <n> min)
  1. <click step>
  2. <click step>
  3. Expect: <what you should see>

NOT TESTED / RISKS
  <anything not tested, and why; anything that could surprise a user>

EXTRAS I ADDED
  <improvements included that weren't asked for, one line each; omit section if none>

NEXT?
  Nothing / save / push / open a pull request / deploy.
  My pick: <one> because <one plain reason>. Which one?
```

## Rules

- No code, no file names except evidence paths, no tech words. If a word needs explaining, cut it.
- Proof before claims. Every ✔ points to a recording, a screenshot, or results.json.
- Failed edge cases are listed, never hidden. If any failed, the headline says so.
- Say NOT TESTED out loud for every platform or feature not driven for real.
- "Check it yourself" steps are things the owner can click, with what they should see.
- End with the NEXT? question and your pick with one plain reason (failures found: pick
  "fix them first"). Do nothing until the owner answers.
- If the owner reports something the tester missed, write it as a rule in `.hippostack/rules.md`
  (see `project-files.md`) before fixing it.
