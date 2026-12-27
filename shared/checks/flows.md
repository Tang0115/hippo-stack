# Flow checks

**Applies when** the diff adds or changes a status, a multi-step flow, a background job, a
retry, or two things that can run at once. Grep the diff for:
`status|state|step|pending|approve|cancel|retry|queue|job|worker|cron|lock|transaction|Promise\.all|onSubmit|webhook`

Read the diff, then only the files that set or read the status it changes. A finding quotes
the exact `path:line` and the sequence that breaks it ("click Pay twice: two orders"). Where
cheap, prove it: two calls in `Promise.all`, a handler run twice, a step forced to throw.

1. **Is every state × action cell right?** List the states (enum, union, status strings) and
   the actions that move them. For each pair, write the row it must leave, from what the
   action means to the owner, then find the code and the test. Report the wrong rows and
   the untested cells, each as `state × action -> expected row`.
2. **Do kinds share a path they shouldn't?** Several kinds or statuses sent down one branch,
   above all a destructive one (a "deactivate" that deletes). A test of one kind does not
   cover its siblings.
3. **Is check-then-write atomic?** Read, test, then write as separate steps: `find` then
   `create`; `if (row.status === 'pending')` then `update`. Two requests both pass the check.
   Needs a unique constraint, `UPDATE ... WHERE status = 'pending'` checking rows changed,
   or a locked transaction.
4. **Can one user act twice?** Double click, Enter plus click, back button, two tabs. Button
   disabled while pending and the server dedupes; the UI alone is not enough.
5. **What if it runs twice, or dies halfway?** Jobs, webhooks (providers resend), cron runs
   that overlap, retries. It should reach the same end state from any partial run: upsert,
   processed-id record, write to temp then rename. Leftover locks, claims and half-written
   rows must be recognizable as stale.
6. **Is there a way out of every state?** Step 2 fails after step 1 saved, with no
   transaction or undo; a `pending` with no timeout; a user stuck mid-flow on reload.
7. **Do two writers share one thing?** Two workers, tabs or processes writing one file, key
   or object (each its own field in one `state.json` still counts). Give each its own place
   first; lock only when one shared writer is truly required.
8. **Can a late answer win?** A slow response overwriting a newer one (search as you type,
   fast tab switches); `setState` after `await` on a screen that changed; an optimistic
   update not rolled back on error; events assumed to arrive in order.
9. **Are retries bounded?** A retry or poll loop with no max, no backoff, or retrying errors
   that will never pass (400, 401, validation).

## Not findings
- Races that need two writers where only one can exist.
- "Add a lock" when no interleaving that breaks something can be written down.
- States the code cannot reach; transitions the UI and API both refuse.
- Flaky-test worries with no product bug behind them.
