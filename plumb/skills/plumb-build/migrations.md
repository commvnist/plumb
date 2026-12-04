# Plumb: build, migrations

Part of plumb-build, read whole where its opening names it; the reply ends in its Output.

**Migrations.** A change to a stored shape or its data is a new migration in the project's tool, never an edit to one any shared environment may have run; it holds its locks only briefly at the data sizes it will meet (the database's online forms, data moved in bounded batches apart from the schema change), and its way back (a down step, or a forward fix and a backup) is run, not assumed: a backup counts only once it has been restored, at the size and within the time the project allows. Each migration is correct with the code before it as well as after it, since both run on it through a deploy and a rollback; one that isn't is staged (charter rule 3). A way back that discards what the new code wrote is named as that under Risk and way back, never counted as a way back.


A script or migration that rewrites records a store already holds (a backfill, a data fix) is a data fix, written and run as plumb-operate's Changing a live system says.
