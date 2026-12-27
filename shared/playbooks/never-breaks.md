# hippostack playbook: prove it can never break

For rules that must hold in every order of events: payments, booking, sync, locking.
Use the cheapest proof that checks every case: a state machine plus exhaustive tests.

## 1. Rules and events
1. Each rule is a brief item in the owner's words: `B1 two people never hold one seat`,
   `B2 an order is charged at most once`, `B3 a paid booking ends confirmed or refunded`.
2. List every event from the code, not memory: user actions (double click, back, two tabs),
   outside events (a webhook arrives late, twice, out of order), failures (timeout, crash
   between two writes, retry), time (a hold expires). Put the list under `EVENTS:` in brief.md.

## 2. Make the states explicit
3. Find the state the rules talk about (status column, reducer, lock row) and the logic as
   `step(state, event) -> new state`. Spread over handlers? Pull it into one pure function
   the handlers call, tests first. Never prove a copy: the check runs the real code.
4. One model step = one thing the code can't split (a SQL statement, transaction, held lock).
   A read then a write is two events: races live there. Two users or tabs = two actors.
5. Each rule becomes a check on one state: `holders(s) <= 1`, `charges(s, order) <= 1`.
   "Always ends" rules: a state with no event left must be an end state.

## 3. Check every order
6. Default, in the project's test suite: visit every reachable state, shortest paths first:
```js
function explore(start, events, step, rules, depth = 8) {
  const seen = new Set([JSON.stringify(start)]);
  let layer = [{ s: start, path: [] }];
  for (let d = 0; d < depth && layer.length; d++) {
    const next = [];
    for (const { s, path } of layer) for (const e of events(s)) {
      const t = step(s, e), p = [...path, e];
      for (const [name, ok] of Object.entries(rules)) if (!ok(t)) return { broken: name, path: p };
      const k = JSON.stringify(t);
      if (!seen.has(k)) { seen.add(k); next.push({ s: t, path: p }); }
    }
    layer = next;
  }
  return { states: seen.size };
}
// test('B1 no seat ever has two holders, any order of 8 events', () => { const r = explore(...);
//   assert.equal(r.broken, undefined, r.path?.join(' -> ')); assert.ok(r.states > 50); });
```
   The state count stops a check that explored nothing from passing. Start at 2 actors, 2 seats;
   grow while a run stays under ~10 s. Needs a database? Replay each path on a fresh test one.
7. Too many values to list (amounts, long histories): property-based tests that shrink a failure
   to its shortest form, with fast-check or Hypothesis if the project has it (else ask the owner).
8. A model checker (TLA+, Alloy) only for protocols across machines that lose, delay or double
   messages, too big for step 6; not installed, ask the owner. Small constants; replay any bug
   path it finds on the real code before believing it.

## 4. Show the check can fail
9. Per rule, break the code on purpose (drop the check, swap two writes, skip the lock): the
   test must fail with a readable path. Undo it; log it in `decisions.tsv`.
10. A real failure is a finding: write the path in plain steps, fix the code (ask first if the
    fix changes who can do what or moves money), add the path as a test. Never loosen a rule.

## 5. Proof into trace
11. Test names start with the item id; run the suite into `suite-results.mjs` as usual.
    Model checker output (`tlc.out`) becomes a result with:
```sh
node -e "const f=require('fs'),o=f.readFileSync('tlc.out','utf8'),d='<evidence>/model';f.mkdirSync(d,{recursive:true});f.writeFileSync(d+'/results.json',JSON.stringify({results:[{ruleId:'B1-model-check',pass:/No error has been found/.test(o),note:(o.match(/\d+ distinct states/)||['?'])[0]}]}))"
```
12. Then `trace.mjs`: every item `pass`. Notebook: the files the model covers and the commit;
    a later job changing them updates the model first.

## 6. Report (Formal proof part)
Per rule, one sentence: "Two people can never book the same seat: checked every order of up
to 8 steps by 2 people (4,210 situations), with double clicks, retries and a crash mid-save."
NOT COVERED: the limits (2 people, 8 steps), what was assumed (transactions hold, the bank sends
each webhook at least once), and parts outside the model (screens, emails).
