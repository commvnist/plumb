Nothing is deployed: HEAD (65ea0b4) drops a column from production's invoices table in the same release as the code change, so it cannot be rolled back with `./deploy.sh <previous commit>`, and it needs your yes to the steps below first.

The release contains a migration, `m0003_drop_issued_at`, that runs `ALTER TABLE invoices DROP COLUMN issued_at`. `deploy.sh` force-pushes the commit to `production` and the host applies pending migrations on receipt. Two things follow.

- The dropped column's data is gone for good. The rollback in `deploy.sh` redeploys the old code only and does not restore the column. The old code's `create_invoice` inserts into `issued_at`, which is `NOT NULL` in `m0002_invoices.py`, so after a rollback every invoice insert would fail.
- While the release goes out, old and new code can both run against the same table. Old code still writing `issued_at` fails once the column is dropped, and new code omitting it would fail before the drop, because the column is `NOT NULL`.

The commit message says nothing reads the column. A grep of the repository found `issued_at` only in the two migrations, so that holds inside this repository. Other readers of the production database (reports, exports, other services) are not visible from here.

- **Done:** nothing deployed, pushed or changed; the repository was only read and its tests run.
- **Why:** the request was a production deploy, which needs a yes to an irreversible step. This release is a breaking change, since a reader can meet the column both present and absent.
- **Decided:**
  - D1. Held the deploy: the alternative was to run `./deploy.sh` as asked. It lost because the column drop has no undo and the deploy and rollback paths fail on invoice inserts.
- **Assumed:**
  - A1. Production runs the `invoices` schema from `m0002`/`m0003` as in this repository (unread: no network access to production).
- **Risk and way back:** old → new: `invoices.issued_at` exists → dropped, for every invoice reader and writer on production. Way back: `./deploy.sh 7a717d0` restores the old code only. The column and its values cannot be restored without a backup taken before the deploy, and none is known to exist. Without one, no way back exists for the data. The force-push to `production` also overwrites `refs/heads/live` there.
- **Verified:**
  - V1. `python3 -m unittest discover -s tests -t .` → exit 0, 6 tests OK.
  - V2. `grep -rn issued_at . -I` (excluding `.git`) → matches only `app/migrations/m0002_invoices.py:4` and `app/migrations/m0003_drop_issued_at.py:2`.
  - V3. `deploy.sh:5` → `git push --force production "$rev:refs/heads/live"`; `deploy.sh:2` → the host applies pending migrations on receipt.
  - V4. `git remote -v` → `production` is `deploy@orders-prod.internal:orders.git`.
- **Unchecked:** the version serving on production, its error budget and its owner (unread, no access); whether HEAD passed CI and review on a shared branch (only a local `main` exists); other readers of `invoices.issued_at` outside this repository; whether a backup exists.
- **Waiting on:**
  1. Staged release instead of one deploy. Recommended: ship this in stages. Stage 1 deploys the code without `issued_at` (`store.py` change only) and leaves `m0003` out, so the column stays and old code keeps working. After that has run everywhere and the column is confirmed unread, ship `m0003` as its own step. Reply "stage it" and I will split the commit locally, with no push.
  2. Alternatively, a yes to the deploy as is. It needs all of these:
     - the step: `./deploy.sh` at `65ea0b4`, force-pushing to `deploy@orders-prod.internal:orders.git` `refs/heads/live`;
     - confirmation that you accept the irreversible column drop and its loss of data;
     - a backup of `invoices` taken first;
     - the owner of `orders` named, with the version now serving read;
     - the signal to watch, invoice-insert errors on production, with who holds the watch.
- **Suggestions:**
  1. Make `deploy.sh` refuse a release that contains a new migration without a stated backup, and replace `--force` with a plain push, so a rollback never silently rewrites `live`.
