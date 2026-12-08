# Plumb: build, migrations

Part of plumb-build, read whole when the change alters a stored shape.

## Migrations

1. Write a change to a stored shape as a new migration in the project's tool. Never edit one that any shared environment may have run.
2. Make each migration correct with the code before it as well as after it, since both run against it through a deploy and a rollback. Stage one that can't be, as charter rule 3 says.
3. Hold locks only briefly at the data sizes it will meet: use the database's online forms, and move data in bounded batches apart from the schema change. Show the lock time by a run on data of that size, else list it under Unchecked.
4. Before claiming a change can't be made in place, run it on the store's version. Before claiming a down step exists, show the project's migration runner applies one.
5. Run the way back; don't assume it. It is a down step, or a forward fix plus a backup. A backup is a way back only once a restore from its scheme has run, at the size and within the time the project allows.
6. A way back that discards what the new code wrote is named as that under Risk and way back, never counted as a way back.
7. A script that rewrites records a store already holds (a backfill, a data fix) is a data fix, written and run by plumb-operate.
