# Contract checks

**Applies when** the diff changes something other code relies on: an exported function or type,
component props, an API route's request or response, an event payload, a CLI flag, a config
key, or a list of allowed values. Grep changed lines (`^[-+]`) for:
`export |props|interface |type .*=|enum |z\.object|router\.|app\.(get|post|put|delete)|status\(|case '`

Most breaks live outside the diff, so this is the one check that greps the repo. A finding
quotes the changed line and the caller it breaks, both as `path:line`. Proof: the type check
or a test failing at that caller, when it runs in under a minute.

1. **Who calls it outside the diff?** For each changed export, route or prop:
   `git grep -n -w '<name>'`. Read each hit the diff didn't update. A caller passing the old
   arguments or reading a removed field is a finding.
2. **Did a field vanish or change type?** Removed, renamed or retyped fields in responses,
   props or saved payloads. In JS a missing field is `undefined`, not an error, so grep the
   field name in the client and in tests.
3. **Is there a new required input?** A new required param, prop or body field with no
   default, while some caller doesn't pass it.
4. **Same shape, new meaning?** Units (ms to s, cents to units), `null` vs empty, sort order,
   inclusive vs exclusive, throws vs returns an error. Compare with the old doc comment and
   tests; each caller that relied on the old meaning is a finding.
5. **Is every case handled?** A new enum value, status, type or kind, or an input widened (a
   new file type, flag or shape): grep a sibling value (`git grep -n "'archived'"`) to find
   every switch, map, label table, filter list, validator and DB constraint, front and back.
   A consumer that skips it, or a `default`/`else` that does the wrong thing, is a finding.
6. **Are there callers you can't update?** Public API users, mobile apps on old versions,
   webhook subscribers, bookmarked URLs, scripts, cron, other repos. Breaking them needs the
   old path kept or a version bump.
7. **Do errors keep their shape?** Status codes and error bodies match sibling routes; no
   error returned as `200`; callers that check `res.ok` or a `code` field still work.
8. **Was a twin left behind?** Client and server validators, two implementations, a mirrored
   type, docs examples: one changed, its pair not.
9. **Does something hide the break?** `as any`, `!`, `@ts-ignore`, or a test that mocks the
   changed module so the old call shape still passes.

## Not findings
- Internal functions whose callers all changed in this diff.
- Versioning, naming or pagination style with no broken caller.
- Additive changes: a new optional field, a new route.
- Docs wording, unless an example now fails when run.
