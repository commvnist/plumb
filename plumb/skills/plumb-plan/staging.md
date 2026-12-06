# Plumb: plan, staging and deprecation

Part of plumb-plan, read whole when a plan stages a breaking change or retires what outside callers use.

## Staging and deprecation

- Stage a change charter rule 3 names as expand, migrate, contract, each step its own deploy:
  1. Add the new form and write both. Relax any constraint on the old form that would refuse a write without it (a not-null column, a required field), or give it a default.
  2. Backfill until a read shows no old records.
  3. Move reads to the new form, only once every writer writes it and the backfill is done.
  4. Stop writing the old form.
  5. Remove it once a read shows nothing reads or writes it.
- Plan each step correct while the code of the step before it still runs on the same data, and check each against the store's actual constraints (read the schema, run the insert).
- Removing what callers outside the repository use is a deprecation. Treat every observable behaviour as relied on, documented or not.
- Announce it where callers meet it in use: a deprecation marker, a warning, the protocol's deprecation and sunset signals. Announce it in the changelog too, with the replacement, how to move and the earliest removal date.
- Measure who still uses it. Remove it only in a release after one carrying the notice (a package's next major version), once that use is gone or the date has passed with its owners told.
