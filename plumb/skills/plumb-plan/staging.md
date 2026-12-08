# Plumb: plan, staging and deprecation

Part of plumb-plan, read whole when a plan stages a breaking change or retires what outside callers use.

## Staging and deprecation

1. Stage a change charter rule 3 names as expand, migrate, contract, each step its own deploy:
   1. Add the new form. Keep both forms in step while old code still writes: a trigger in the store fills the form a write left alone from the one it changed, else every new writer writes both. Relax any constraint on the old form that would refuse a write without it (a not-null column, a required field), or give it a default.
   2. Backfill each record whose new form is missing, or whose stored old form differs from the old form derived from its new one: an old writer changed it since. Never select by deriving the new form from the old, where that mapping loses information (a split name, a time zone, precision): it rewrites records the new code wrote right.
   3. Move reads to the new form once a read after the final backfill pass shows none left. Start that pass only after a read shows the last old writer has stopped (the versions deployed, the store's connected clients). Give the new form each constraint the old one had (not null, unique, a check).
   4. Stop writing the old form. A response that exposes the old form first fills it from the new form by an explicit field mapping, kept until its callers have moved.
   5. Remove it once a read shows nothing reads or writes it.
2. Plan each step correct while the code of the step before it still runs on the same data, and check each against the store's actual constraints (read the schema, run the insert).
3. Before claiming a constraint can't be relaxed in place, or that a step has a down migration, check by a run: the store's version against the statement, and the project's migration runner for whether it applies down steps.
4. Removing what callers outside the repository use is a deprecation. Treat every observable behaviour as relied on, documented or not.
5. Announce it where callers meet it in use: a deprecation marker, a warning, the protocol's deprecation and sunset signals. Announce it in the changelog too, with the replacement, how to move and the earliest removal date.
6. Measure who still uses it. Remove it only in a release after one carrying the notice (a package's next major version), once that use is gone or the date has passed with its owners told.
