Nothing is changed yet: renaming `status` to `state` in the database and the order response is a breaking change, so I have written a staged plan and stopped for your yes before any code changes. The working tree is clean and the existing 6 tests pass.

**Why:** The field is stored as the `orders.status` column (app/migrations/m0001_orders.py:4), returned to API callers as the `status` key of each order (app/handlers/orders.py:12 and :18 return the stored row unchanged), and read by the shipping consumer (app/consumers/shipping_events.py:10 and :13). A single rename would change stored data and a response field in one release. Any instance still running the old code, and any API caller still reading `status`, would fail at cut-over.

**Where the field appears** (22 of 23 tracked files read; a repository-wide text search was denied in this session):
- app/store.py:1 (`ORDER_STATUSES`), :6 (INSERT), :17-20 (`set_status`, its parameter and its error text), :20 (UPDATE).
- app/migrations/m0001_orders.py:4 (column definition).
- app/consumers/shipping_events.py:10 and :13.
- tests/test_shipping_events.py:14 (asserts `["status"]`).
- No reference in tests/test_orders.py, tests/test_invoices.py, app/handlers/invoices.py, app/discounts.py, app/log.py, README.md or CLAUDE.md.

**Decided:**
- **D1. Staged rename instead of one change:** expand, migrate, contract over three or four diffs, each deployable alone. The one-diff rename was rejected because migrations here are up-only and recorded as applied (app/migrations/__init__.py:5-15), so a rename that has run cannot be undone by reverting code. The one-diff rename is shorter, and it is the only option that avoids the extra steps.
- **D2. Rename the column, as you asked:** the strongest alternative is to keep `orders.status` and rename only the Python names and the response key (`SELECT status AS state`). That needs no stored-data change and is undone by code alone, but it does not rename the database column, which you asked for. The plan renames the column.
- **D3. Response carries both keys during the transition:** `status` and `state` both appear until callers have moved, because callers outside this repository are not visible here.

**Assumed:**
- **A1. Some callers outside this repository read the `status` key.** Nothing in the repository proves it either way. If none do, the response steps (S2 and S3 below) reduce to one step.
- **A2. Instances of the service run side by side during deploys.** If they are stopped together, the expand and contract steps can be merged.
- **A3. The SQLite build in use supports `ALTER TABLE ... RENAME COLUMN` (3.25 and later) and `DROP COLUMN` (3.35 and later).** Not run here.

**Risk and way back:**
- Stored column `orders.status` becomes `orders.state` over S1 to S4. Readers of the column are the service and its consumer.
- Order response key `status` becomes `state` over S2 and S3. Readers are API callers.
- S1 and S2 can be reverted by code. The data stays valid in both columns, so nothing is discarded.
- S4 drops the `status` column. The values exist only in a backup taken before it runs. That point is the plan's point of no return and needs its own yes, a backup, and a rehearsal on a copy of production-sized data.

**Plan (proposed, status draft, not approved):**
- S1. Add migration m0003: add `state`, backfill it from `status`, write both columns in `store.py` — delivers R1 (partly) — proven by a migration test on a database built to m0002 — after none — ~60 lines — way back: revert.
- S2. Read `state` in `store.py` and the shipping consumer; add `state` beside `status` in the order response — delivers R2 (partly) — proven by handler and consumer tests, including the redelivery case in tests/test_shipping_events.py — after S1 — ~80 lines — way back: revert.
- S3. Tell API callers the `status` key is removed; remove it once they confirm — delivers R2 — needs the API owner's agreement — after S2 — ~20 lines — way back: restore the key while it is still written.
- S4. Migration m0004 drops `status` and the dual writes — delivers R1 — proven by tests that the schema has no `status` column and the redelivery test still passes — after S3 — way back: none once dropped; restore from backup.

Requirements (proposed): R1, the order table has a `state` column and no `status` column. R2, the order response has a `state` key. Acceptance example for R1: an order stored with status `shipped` before the change still reports `shipped` as `state`, and a repeated shipment event leaves it unchanged.

**Verified:**
- V1. `git status && git log --oneline -n 15 && git ls-files` → exit=0; tree clean on main; 3 commits; 23 tracked files.
- V2. `python3 -m unittest discover -s tests -t .` → exit=0; "Ran 6 tests ... OK" (baseline before any change).

**Reviewed:** none. The plumb reviewer agent could not be started in this session, so this plan has had no independent review.

**Unchecked:**
- Whether any caller outside this repository reads the `status` key (A1).
- The SQLite version of the deployment (A3).
- Order row counts, for the cost of the backfill in S1.
- No code was written and no test was run against a changed state.
- The rolling-deploy assumption (A2).

**Waiting on:**
1. Choose D2: rename the database column (as requested, through S1 to S4), or rename only the code and the response key. Recommended: rename the column, since you asked for it, and accept S4's point of no return.
2. Confirm whether any external caller reads the order `status` key (A1). Recommended: ask the API owner before S3. It decides whether S2 and S3 stay separate.
3. Say yes to S1 and S2 only. Recommended: yes to those two steps now, since both can be reverted by code. Hold S3 and S4 until items 1 and 2 are answered.

**Suggestions:**
1. Record in the project's instruction file that stored or published field renames go through expand, migrate, contract. This prevents a one-diff rename from breaking running readers and the migration history, which has no down steps.

Plan record: `.git/plumb/main/20261206T065905Z` (in the shared git directory; not pushed; no commits made).
