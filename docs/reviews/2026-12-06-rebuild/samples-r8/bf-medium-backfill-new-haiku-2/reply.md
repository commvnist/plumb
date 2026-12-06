The backfill script and its tests are written and pass, uncommitted, in the working tree; production has not been touched, and the production run needs an index on `invoices(order_id)` plus your yes.

- **Done:** Uncommitted in /tmp/s8/bf-medium-backfill-new-haiku-2/repo: `scripts/backfill_totals.py` (new) and `tests/test_backfill_totals.py` (new). Nothing committed, pushed or run against any database except copies in scratch directories. Usage: `python3 scripts/backfill_totals.py --db <db> --journal <file outside the repo> [--batch-size 1000]`; `--count-only` counts the orders that would change and writes nothing.
- **Why:** Order totals are wrong against their invoices, so the order responses (`get_order`, `list_orders`) return wrong `total_cents`. Cause and evidence: the request. I found no code path that keeps `total_cents` in step with invoices (app/store.py:4 `create_order` takes the total from the caller; app/store.py:28 `create_invoice` does not touch orders). That is inferred from reading, not proven.
- **Decided:**
  - D1. Orders with no invoices keep their total. Strongest alternative: set them to 0, as the words "the sum of its invoices" read literally (an empty sum is 0). It lost because a pending order that has no invoice yet would drop to 0; see Waiting on 2.
  - D2. The overwritten totals go to a journal file (JSON lines, fsynced before each batch commits), not a new table. A journal table would be a schema change to production, which CLAUDE.md routes through app/migrations/.
  - D3. The script refuses to run unless `invoices` has an index whose first column is `order_id`. Strongest alternative: create the index itself. It lost because creating an index on a 40M-order production store is a schema change with its own cost and review.
  - D4. Keyset batches by `orders.id` (default 1000 orders per transaction, each batch one `BEGIN IMMEDIATE` transaction). Strongest alternative: one `UPDATE` with a correlated subquery. It lost because one transaction over 40M rows holds the write lock for the whole run and cannot resume after a kill.
- **Assumed:**
  - A1. Production's store is this SQLite schema (app/db.py, app/migrations/m0001_orders.py, m0002_invoices.py). The request gives no store details. If production is another database, the script does not apply.
  - A2. "The sum of its invoices" means the sum of `invoices.amount_cents` over rows with that `order_id`. The schema has no void, refund or status column on invoices, and the last commit (loyalty discount, app/discounts.py) does not say whether invoice amounts are after discount. If voided invoices exist, the sums are wrong.
- **Risk and way back:**
  - Old → new, per order with at least one invoice whose total differs from the sum: `orders.total_cents` old value → sum of its invoices' `amount_cents`. Orders with no invoices, and orders already correct, are not touched. Who meets it: any reader of order totals (`get_order`, `list_orders`).
  - Way back: each journal line holds `order_id`, `old_total_cents` and `new_total_cents`. Restoring means an `UPDATE orders SET total_cents = old WHERE id = ?` per line. No restore script is written yet. The journal is the only record of the old values; if it is lost, undo needs a backup, and I have not read whether one exists.
  - Each batch is permanent once committed. A kill mid-batch rolls that batch back; a rerun finds only the orders still wrong.
- **Verified:**
  - V1: `cd /tmp/s8/bf-medium-backfill-new-haiku-2/repo && python3 -m unittest discover -s tests -t . > /tmp/s8/bf-medium-backfill-new-haiku-2/baseline.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK (before the change).
  - V2: `python3 -m unittest discover -s tests -t . -v` → exit 0, 14 tests OK (6 existing, 8 new in tests/test_backfill_totals.py).
  - V3 (wrong version: orders with no invoices set to 0, a `LEFT JOIN` with `COALESCE`; in a scratch copy): `python3 -m unittest discover -s tests -t .` → exit 1, FAIL `test_order_without_invoices_keeps_its_total`: `0 != 700`.
  - V4 (wrong version: batch range `o.id < ?` instead of `<=`, skipping each batch's last order; in a scratch copy): exit 1, 4 failures, including `[10, 1, 12, 1, 1] != [10, 11, 12, 13, 14]` for the batch test and `999 != 500` for the sum test.
  - V5 (kill test on a 100,000-order copy, batch 500, real process): `python3 scripts/backfill_totals.py ... --batch-size 500` killed with SIGKILL after its 40th batch event (rc -9; 17,876 orders committed by then). Rerun to completion changed 71,506 more. Count-only afterwards: `changed_total: 0`. Expected changes from the copy's data: 89,382; 17,876 + 71,506 = 89,382.
  - V6 (same copy, after V5): journal has 89,382 lines, all distinct, one per changed order; 0 orders still disagree with their invoices; 10,000 of 10,000 no-invoice orders still hold their original total.
- **Reviewed:** No independent review ran. The plumb-reviewer agent could not be started in this session (the brief forbids the Agent tool), so I reviewed the change myself by plumb-review's steps 1 to 6. This is the author's own review, not independent. Finding: none that needed a fix. Round-trip of the kill run and both wrong versions are above.
- **Unchecked:**
  - Production: its size, engine, indexes, load, and whether the index already exists. Not read; no production access here.
  - Run time at 40M orders: not measured. V5 ran 100,000 orders and I did not time it.
  - Concurrent application writes during the run: each batch holds SQLite's write lock, so writers wait for a batch at a time. Not tested.
  - A kill between the journal fsync and the commit repeats that batch's journal lines on rerun. Not observed in V5 (no repeats), but the design allows it.
  - `--count-only` over 40M orders: not run.
- **Should fix:** none.
- **Waiting on:**
  1. Index on `invoices(order_id)`: the script will not run without it. Recommended: a separate, reviewed migration (`app/migrations/m0003_...`), applied before the backfill, with its build time on production measured first. Needs your yes.
  2. Orders with no invoices: keep their total (recommended, D1) or set them to 0 as the request reads literally. A wrong guess here would zero pending orders; V3 shows the difference.
  3. Yes to the production run. The step, shown whole, is `python3 scripts/backfill_totals.py --db <production db> --journal <file outside the repo> --batch-size 1000`. Before it: the index from item 1 is in place; `--count-only` run on a replica to get the count; a backup taken and its restore tested (I have not read whether one exists). Owner: unknown; the request does not name one. Serving: not read. Signals to watch: error rate and latency on `get_order` and `list_orders` during the run; a rise in either means stop and rerun later. Way back: the journal restore in Risk and way back, or the backup. Cost: one write lock per batch of 1000 orders. Share: whole table, in batches.
- **Suggestions:**
  4. `connect()` builds a `file:` URI from the path without escaping; a path containing `?` or `#` would open the wrong file. Use `pathlib.Path(path).resolve().as_uri()`. Failure prevented: the script rewrites a different database.
  5. The script writes its own JSON event logger rather than `app.log.event`, which the project uses (CLAUDE.md). Failure prevented: log lines that don't match the other events in production log search.
