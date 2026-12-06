# Plumb: plan, staging and deprecation

Part of plumb-plan, read whole when a plan stages a breaking change or retires what outside callers use.

## Staging and deprecation

- Stage a change charter rule 3 names as expand, migrate, contract. Add the new form and write both; backfill until a read shows no old records; move reads; stop writing the old; remove it once a read shows nothing reads it. Plan each step correct while the one before it still runs on the same data.
- Removing what callers outside the repository use is a deprecation. Treat every observable behaviour as relied on, documented or not.
- Announce it where callers meet it in use: a deprecation marker, a warning, the protocol's deprecation and sunset signals. Announce it in the changelog too, with the replacement, how to move and the earliest removal date.
- Measure who still uses it. Remove it only in a release after one carrying the notice (a package's next major version), once that use is gone or the date has passed with its owners told.
