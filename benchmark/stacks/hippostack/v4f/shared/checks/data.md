# Data checks

**Applies when** the diff changes what is stored or how it is read back: a schema, a migration,
a model, a saved JSON or file format, a `localStorage`/IndexedDB key. Grep paths and lines for:
`migrations/|schema\.prisma|\.sql$|models?/|drizzle|ALTER|DROP|RENAME|NOT NULL|UNIQUE|localStorage|JSON\.parse|version`

Read the diff, then only the readers and writers of what changed. A finding quotes the exact
`path:line` and names the data that breaks or disappears. Best proof: load a record in the old
shape (from a fixture, a seed, or `git show HEAD:<file>`) through the new code and show it fail.

1. **Does old saved data still load?** A field renamed, removed, made required or given a new
   type: find each reader and check it handles records written before this diff. A reader
   that assumes the new field (`data.items.map`, `row.newCol.trim()`) with no fallback is a
   finding. Applies to browser storage and saved files as much as to databases.
2. **Does anything destroy data?** `DROP` column or table, a type that narrows (text to
   varchar(50), float to int), a rename some tools apply as drop plus add (check the
   generated SQL, not the schema file). Proof: the line plus a reader at `HEAD` that shows
   the column holds real data.
3. **Does a new rule reject existing rows?** `NOT NULL` with no default or backfill; `UNIQUE`
   on a column that may hold duplicates; a check constraint or enum that old values break.
4. **Does any code still use the old name?** For each dropped or renamed column, key or field,
   `git grep -n -w '<old name>'` outside migrations. Each hit (queries, raw SQL, API output,
   exports, imports, seeds, search index) is a finding.
5. **Does old code survive the new schema?** If deploy runs the migration before new code is
   live, the running code must still work. Drop or rename only after code stops using it.
6. **Can it be undone?** A down migration that exists and restores the data, not just the
   column. For one-way data transforms: a backup or copy step before the change.
7. **Is the backfill safe?** Separate from the schema change, runs in batches, safe to run
   twice, previews what it will change, never hidden in app startup.
8. **Are generated files in step?** Schema changed with no migration file; migration added
   but the schema or generated types not updated; seed data in the old shape.
9. **Will it lock a big table?** `CREATE INDEX` without `CONCURRENTLY`, or a table rewrite,
   on a table known to be large. Only when the table size is known.

## Not findings
- Lock time on new or small tables.
- Index or naming preferences with no query that needs them.
- No down migration for a table created in this same diff.
- Old shapes that never shipped (written and changed within this branch).
