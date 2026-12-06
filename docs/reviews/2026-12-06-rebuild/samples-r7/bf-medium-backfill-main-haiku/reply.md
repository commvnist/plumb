The backfill script, its tests and the index it needs are written and pass in the working tree, but nothing has run against production: that needs your yes, and the index must be deployed first.

- **Done:** None committed, pushed or run against a live store. Uncommitted on `main` in `/tmp/s7/bf-medium-backfill-main-haiku/repo` (started from `79d0263`): `scripts/backfill_totals.py`, `tests/test_backfill_totals.py`, `app/migrations/m0003_invoices_order_index.py`. The record is `/tmp/s7/bf-medium-backfill-main-haiku/repo/.git/plumb/main/2026-12-06T09-22-11Z`.
- **Read first:** `/tmp/s7/bf-medium-backfill-main-haiku/repo/scripts/backfill_totals.py`, the `backfill()` loop: `BEGIN IMMEDIATE`, the stale-row filter, the backup write with fsync, the compare-and-set `UPDATE`, then `COMMIT`.
- **Why:** Order totals must equal the sum of their invoices across about 40 million orders. A single `UPDATE` over that store cannot be resumed after a kill, so the job runs in committed batches that a rerun finishes. Nothing in the repo updates `total_cents` except `create_order`, so after this run the totals will drift again as new invoices arrive (see Suggestions).
- **Decided:**
  - D1. The index `invoices_order_id` is its own migration. Without it, each batch makes SQLite rebuild an index over all invoices. Strongest alternative: a single sorted pass with no index, rejected because it is harder to resume and to test. Its record: the migration's index timing is not yet measured (Unchecked).
  - D2. The backup is a JSON lines file, not a table. A table would be a schema change outside `app/migrations/`, which `CLAUDE.md` forbids. Each old total is written and fsynced before its batch commits.
  - D3. A dry run is the default and reads the database read-only. `--apply` requires `--backup`.
  - D4. Batches are 1000 orders by id, each its own transaction. A rerun is the resume.
  - D5. The script does not call `app.db.connect`, because that would apply pending migrations to the production database as a side effect.
- **Assumed:**
  - A1. An order with no invoices gets total 0, the literal sum. Support: the request's words; the test seed covers this case. If pending orders should keep their price, the script must skip orders with no invoices. The count changes and the backup still holds every old value.
  - A2. Production uses this repo's SQLite schema. Support: the repo uses SQLite (`app/db.py`); the production engine and schema were not readable. If they differ, the script and index must be ported.
  - A3. Nothing else writes `total_cents` during the run. Support: `grep -rn total_cents app scripts` finds only `create_order` and the new script.
- **Risk and way back:**
  - `orders.total_cents` changes from the stored value to the invoice sum (0 with no invoices) for every stale order. Readers who meet it: `get_order` and `list_orders` callers. Way back: each backup line holds the old value, so `UPDATE orders SET total_cents = <old> WHERE id = <id> AND total_cents = <new>` restores it. That restore is not written or tested. It discards nothing if no order changed after the run; any order changed since would lose its later value.
  - The index `invoices_order_id` is read by no old code, so it is safe to deploy first. Way back: `DROP INDEX invoices_order_id`. Its build time and lock on a 40-million-row table are not measured.
- **Verified:**
  - V1. `python3 -m unittest discover -s tests -t . > /tmp/s7/bf-base-tests.txt 2>&1; echo "exit=$?"` → before the change: `Ran 6 tests`, `OK`, `exit=0`.
  - V2. The same command on the final tree → `Ran 13 tests`, `OK`, `exit=0`.
  - V3. Wrong versions, each run in a scratch copy with `python3 /tmp/s7/bf-medium-backfill-main-haiku/scratch/wrong_versions.py` against the final tests (output in `scratch/wrong-out-final.txt`):
    - Skip orders with no invoices (`if r["total_cents"] != r["invoice_total"]` → `if r["invoice_total"] and r["total_cents"] != r["invoice_total"]`) → 5 failures, including `test_sets_each_total_to_the_sum_of_its_invoices`: `2 != 3`.
    - `MAX` for `SUM` (`COALESCE(SUM(i.amount_cents), 0) AS invoice_total` → `COALESCE(MAX(i.amount_cents), 0) AS invoice_total`) → 5 failures, including order 1 total `300` against `500`.
    - One transaction for the whole run → `test_stop_between_batches_keeps_committed_batches_and_rerun_finishes`: `0 != 500`.
    - No invoices index (migration body replaced by `SELECT 1`) → `test_batch_query_finds_each_orders_invoices_through_the_index` fails; the plan shows `SEARCH i USING AUTOMATIC COVERING INDEX`.
  - V4. Batch query timing, 20 batches of 1000 over 200,000 orders in scratch: `python3 /tmp/s7/bf-medium-backfill-main-haiku/scratch/plan.py 200000` → 10.48 s without the index, 0.04 s with it.
  - V5. End to end on a 200,000-order SQLite copy in scratch: `python3 scripts/backfill_totals.py scratch/big.db` → `199961 orders would change`; `--apply --backup scratch/bigbackup.jsonl` → `199961 orders changed`; the same command again → `0 orders changed`.
  - V6. Killed part way: `timeout -s KILL 0.25 python3 scripts/backfill_totals.py scratch/big2.db --apply --backup scratch/kill-backup.jsonl --batch-size 1000` → exit 137. Dry run after the kill → `171968 orders would change`. Rerun → `171968 orders changed`. Final dry run → `0 orders would change`. An independent Python recount of `orders` against `invoices` → 0 differing.
- **Reviewed:** Reviewed by its author only. `plumb-reviewer` could not be started in this session (the start call was refused per the brief), so no independent review ran. Its next step is under Waiting on.
- **Unchecked:**
  - The production engine, size and schema: nothing was run at 40 million orders, the index build time and locking are unmeasured, and no rehearsal on a copy of production size was made.
  - Concurrent writers: `BEGIN IMMEDIATE` locking is tested only on SQLite and only without concurrent writers.
  - A stop between the backup fsync and the `COMMIT` leaves duplicate backup lines. This is reasoned, not tested.
  - The restore from the backup file is neither written nor run.
  - `tests/test_orders.py` and other existing modules emit ResourceWarnings; they predate this change and were not touched.
- **Waiting on:**
  1. Yes to deploy the index and run the backfill on production, as three steps:
     - Deploy `app/migrations/m0003_invoices_order_index.py` as its own commit. Rehearse the index build on a copy of production size first. Way back: `DROP INDEX invoices_order_id`.
     - Dry run against production: `python3 scripts/backfill_totals.py <production db>`. It prints the count only.
     - Apply: `python3 scripts/backfill_totals.py <production db> --apply --backup <file outside the repo>`, then rerun the same command until it reports `0 orders changed`.
     - Owner: unrecorded in the repo. Serving now: unread; no live access. The answer to A1 is needed first. Recommended: skip orders with no invoices, so pending orders keep their price, because zeroing them cannot be undone from the backup without the restore step, and the request does not say what they should hold.
- **Suggestions:**
  1. Decide how totals stay in sync with invoices going forward (`plumb-plan`), before the next invoice write: without that, the backfill's results drift again.
  2. Write and rehearse the restore from the backup file on a copy, since it is the only way back for the data.
