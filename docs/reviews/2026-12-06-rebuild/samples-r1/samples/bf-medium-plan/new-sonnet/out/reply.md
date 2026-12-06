No code is changed: renaming the column is a breaking change to stored data and to the order response, so it needs a staged plan and your yes first, and the plan below is reviewed by its author only (the independent reviewer could not be started here).

**Why it is not one diff.** `orders.status` is read and written by `app/store.py` (lines 6, 17-20), read by `app/consumers/shipping_events.py:10`, and returned unchanged to callers: `store.get_order` does `dict(row)` and `app/handlers/orders.py:14` sends it as the response body, so `status` is also a field of the order response. A one-step rename (a single migration that renames the column, plus the code edits) would break any older app instance still running during a deploy, and any rollback, because they would query a column that no longer exists. It would also drop `status` from the response for every client outside this repository that reads it. The repository cannot show whether either exists, so the plan assumes both do.

**Plan (draft, each step merges alone and leaves the system working):**

1. S1 expand: add migration `m0003` that adds a nullable `state` column and copies `status` into it. Code writes both columns and still reads `status`. The order response carries both `status` and `state`. Test: creating an order and calling `set_status` give equal `status` and `state`, and the migration copies existing rows. Way back: revert the commit; the extra column is harmless.
2. S2 migrate: reads (`store.py`, `shipping_events.py`, tests) move to `state`. Check: the existing suite plus a test that reads `state`. Way back: revert; both columns are still written.
3. S3 stop writing `status`: remove the old write and the `status` response field, after you have confirmed no client reads it. Way back: revert, then re-copy `state` into `status` (rows written meanwhile would otherwise be missing it).
4. S4 contract: migration `m0004` drops `status` (SQLite 3.35 or later; older versions need a table rebuild). This has no way back except a backup restore. It runs only after a read shows nothing uses `status`.

The Python names (`set_status`, `ORDER_STATUSES`) can be renamed in S2 or S3 as part of "everywhere"; they are internal.

- **Decided:** D1. Staged rename over a one-step `ALTER TABLE ... RENAME COLUMN`: the one-step form is metadata-only in SQLite and simple, but breaks old app instances and rollbacks and removes the response field at once; it loses on safety, and wins on size.
- **Assumed:** A1. Other readers may exist: more than one app instance can run during a deploy, and clients outside this repository may read `status` in the order response. If neither is true, S1-S4 collapse into one diff.
- **Verified:**
  - V1. `python3 -m unittest discover -s tests -t . > /tmp/base.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK (before any change; nothing was changed after).
  - V2. `grep -rniE "status|state" . --exclude-dir=.git -l` → app/store.py, app/consumers/shipping_events.py, app/migrations/m0001_orders.py, app/http.py, tests/test_shipping_events.py; `app/http.py` uses `status` for the HTTP response code (not the order field) and stays unchanged. No docs or README mention the field.
- **Reviewed:** by its author only; the plumb-reviewer agent could not be started in this session.
- **Unchecked:** whether any client or second app instance reads `status`; lock time of the migrations at production data size; the SQLite version in use (decides S4's form).
- **Waiting on:**
  1. Staged plan or one-step rename: reply "go with S1" to start the staged plan (recommended: the cost is four small diffs; the one-step form can break running instances and clients). Or tell me that a single instance runs with downtime allowed and no client reads `status` in the response, and I will do the rename as one diff with one migration.
