# hippostack playbook: make it faster (or lighter)

For "it's slow", "make it faster", "uses too much memory". Runs inside the normal job: brief,
proof, trace, report. `M` below = `node <home>/.claude/hippostack/drivers/measure.mjs`
(`<home>` = output of `echo $HOME`). It runs a command 7 times and writes median, min and max.

## 1. One number the owner feels
1. Name the wait in the owner's words ("the project page opens", "export finishes", "the tab
   stays small"). Measure it end to end, where they feel it, not one function.
2. Use the case that is slow for them: their data size, history, account. Can't make it slow
   here? Getting a slow case is the job; say so before changing anything.
3. Brief items: `B1 project page opens in under 1 s (now 3.2 s)`, `E1 page shows the same
   comments as before`, `E2 area tests still pass`. No target given? Pick one a user would
   notice (about 2x, page shown < 1 s, click answered < 0.1 s) and log it in `decisions.tsv`.

## 2. A measuring script, built once and then frozen
4. Write `.hippostack/bench/<name>.mjs` (committed). It does the real work once and prints the
   number last ("1840"). Page: launch the browser, time from `goto` until the key content is
   visible. Memory: print MB after the work (`process.memoryUsage().rss`, or a CDP heap read).
   A command-line task needs no script: `M` times the command itself.
5. Make it honest: check the result is right and print how much work it did (rows, items);
   exit non-zero on any error. A fast run that failed or skipped the work is not a number.
6. Run it like production: production build, same data, same machine, caches as cold or warm
   as the user's. Check `uptime`; if the machine is busy, say so.
7. Baseline, 7 runs, written outside the evidence folder (it fails on purpose):
   `M --id B1-page-opens --under 1000 --from-output --out .hippostack/bench/<name>.start.json -- node .hippostack/bench/<name>.mjs`
   Copy it to `<name>.best.json`. Spread (max minus min) over ~10% of the median: find the
   noise (warmup, randomness, background work) and fix the script before trusting it.

## 3. Find where the time goes: profile, don't guess
8. Profile one run you don't report (profilers slow things down):
   - Node: `node --cpu-prof script.mjs`, then sort the `.cpuprofile` by self time with a script.
   - Browser: CDP `Profiler.start`/`stop` from the bench script, plus the slowest entries of
     `performance.getEntriesByType('resource')`.
   - Memory: two heap snapshots (before and after the work); follow what holds the growth.
   - Database: `EXPLAIN ANALYZE` the slow query. Python: `py-spy record`.
9. Write the finding as one sentence with a source line in `decisions.tsv`: "2.1 of the 3.2 s
   is one query per comment in `loadComments` (src/api/comments.ts:40)".
10. Do the sum first: removing a part that takes 20% saves at most 20%. If the hot spot can't
    reach the target, tell the owner now, with the number.

## 4. One change at a time
11. Try ideas in this order, cheapest first: drop work nobody uses; stop repeating work
    (cache, batch N queries into 1); do less (page, smaller payload, index); do it later (off
    the first screen); do it in parallel; only then make the code itself quicker.
12. Per idea: one change, area tests, then
    `M ... --compare .hippostack/bench/<name>.best.json --out .hippostack/bench/<name>.try.json -- ...`
    Keep it only when it says `better` and tests pass; it becomes the new `best.json`.
    `no measurable difference` or `worse`: revert it fully, however sure you were.
13. Log every try in `decisions.tsv`: idea, before, after, kept or reverted.
14. Correct beats fast: revert any win that changes a result. Two kept changes in a row that
    barely move it: profile again, the slow part moved.
15. Stop when the target is met, or when the ideas left cost more than they'd save; say which.
    Never move the target to meet it.

## 5. Proof and guard
16. Final run into the evidence, compared with the very first baseline:
    `M --id B1-page-opens --under 1000 --from-output --compare .hippostack/bench/<name>.start.json --out <evidence>/perf/results.json -- node .hippostack/bench/<name>.mjs`
    One `M` run per number item (each id its own line in the same file).
17. E items go through the project's tests and `suite-results.mjs` as usual. Then `trace.mjs`:
    every item `pass`.
18. Guard: add a line to `.hippostack/notebook.md` under Decisions: the `M` command and target.
    Any later job touching this area reruns it; a fail there is a regression to fix.

## 6. Report (Performance part)
Before and after in plain words, the spread, and why it changed, e.g.: "The project page now
opens in 0.8 s (was 3.2 s; middle of 7 tries, all 0.75-0.86 s). It asked the server once per
comment; now it asks once." Then what was tried and dropped, and the next idea if they want more.
