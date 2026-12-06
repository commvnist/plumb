The backfill script, its tests and the index it needs are written and pass in the working tree, uncommitted. Nothing has run against production, and the change stops short of use until the operator gives the yeses under Waiting on.

- **Done:** Uncommitted in `/tmp/s7/bf-medium-backfill-new-haiku/repo`: `scripts/backfill_totals.py` (new), `tests/test_backfill_totals.py` (new), and `app/migrations/m0003_invoices_order_index.py` (new, one line). Nothing committed, pushed, merged or deployed; no branch moved. The review step left one unreferenced git object, 64304e1, that no ref names. Scratch copies of the wrong versions are in `/tmp/s7/bf-medium-backfill-new-haiku/scratch`.
- **Why:** You asked for every order's `total_cents` to be set to the sum of its invoices, across about 40 million orders, and the job may be killed part way. Without an index on `invoices.order_id`, each order's sum scans every invoice (V2), so the job would not finish at production size. That is why the index migration is part of this change, although you did not name it. I have not read production data, so how many orders differ is unknown until the dry run.
- **Decided:**
  - D1. The index is a migration, not created by the script. Project rule: schema changes go through `app/migrations/` (`CLAUDE.md`). The strongest alternative was an index created inside the script; it lost on that rule. The script refuses to run without the index.
  - D2. The job runs in batches of orders by id, each batch one write transaction. The alternative was one `UPDATE` for all orders; it lost because it holds the write lock for the whole run and a kill loses all progress. The default batch size, 1000, is a guess and was not measured.
  - D3. Old totals are kept in an appended JSON lines file, not a backup table. A table would need a migration. Each batch writes its backup lines and fsyncs them before it commits.
- **Assumed:**
  - A1. An order with no invoices gets 0, the sum of nothing. If it should keep its total, the `COALESCE` in the script changes. Please confirm.
  - A2. `invoices.amount_cents` is the amount to sum. The schema has no status column, so cancelled or voided invoices cannot be excluded.
  - A3. `total_cents` is meant to be before the loyalty discount (`app/discounts.py`), which no code path applies to totals. If totals should be after discount, the request means something else. Please confirm.
  - A4. Production is the SQLite database named in `README.md`, at a path you give.
- **Risk and way back:**
  - Index migration: it runs at app start through `apply_all`. Old code runs fine with the index present. Building it holds SQLite's write lock for the build, whose time is unmeasured. Way back: `DROP INDEX invoices_order_id`, which discards nothing. The migration runner has no down step.
  - Backfill: each changed order's `total_cents` goes from its old value to the invoice sum. Readers such as `get_order` and `list_orders` see new values after each batch, and writers wait while each batch holds the lock. Way back: write each line's `old_total_cents` back from the backup file. No restore script exists yet, and restoring overwrites any total the app wrote after the run.
  - Killed run: committed batches stay; the batch in progress rolls back. Rerun with the same arguments, or with `--after-id` set to the last id the log printed. Rows already correct are skipped.
  - Backup size: one line per changed order, about 100 bytes each, so up to about 4 GB if all 40 million change (inferred from the line size in V9).
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > baseline_tests.txt 2>&1; echo "exit=$?"` → exit=0, 6 tests OK, before the change.
  - V2: `python3 -c 'from app.db import connect; c = connect(); [print(tuple(r)) for r in c.execute("EXPLAIN QUERY PLAN SELECT o.id FROM orders o WHERE o.total_cents <> COALESCE((SELECT SUM(i.amount_cents) FROM invoices i WHERE i.order_id = o.id), 0)")]' > plan_before.txt 2>&1; echo "exit=$?"` → exit=0, `SCAN i` for each order: no index on `invoices.order_id`.
  - V3 (red, on a stub body): `python3 -m unittest tests.test_backfill_totals > red_run.txt 2>&1; echo "exit=$?"` → exit=1, 5 errors, each `NotImplementedError` from the stub. This shows only that the tests call the code.
  - V4 (green): the same command after the change → exit=0, 5 tests OK.
  - V5 (wrong version W1, scratch/w1: orders with no invoices skipped, by changing `if old != new]` to `if new and old != new]`): `python3 -m unittest tests.test_backfill_totals` → exit=1, 2 failures: `{1: 350, 2: 700, 3: 400} != {1: 350, 2: 0, 3: 400}` and `{1: 100, 2: 700} != {1: 100, 2: 0}`.
  - V6 (wrong version W2, scratch/w2: backup lines written after `COMMIT`): the same command → exit=1, 1 error in `test_killed_mid_run_rolls_back_its_batch_and_a_rerun_finishes`: `sqlite3.OperationalError: cannot rollback - no transaction is active`. The test fails, but through this error, not through a totals assertion.
  - V7 (red for the missing-database check, before its fix): `python3 -m unittest tests.test_backfill_totals > red_missing_db.txt 2>&1; echo "exit=$?"` → exit=1, RuntimeError from the dry run after SQLite had created an empty file at the typo'd path.
  - V8 (green after the fix): `python3 -m unittest discover -s tests -t . > final_green.txt 2>&1; echo "exit=$?"` → exit=0, 12 tests OK, on the reviewed state.
  - V9 (end to end, seeded copy of 7 orders and 4 invoices): `python3 -m scripts.backfill_totals cli.db --dry-run` → 7. `python3 -m scripts.backfill_totals cli.db --batch-size 3 --backup cli.jsonl` → batches=3 changed=7, exit=0; the same again → changed=0, exit=0. Totals then `[(1, 150), (2, 0), (3, 70), (4, 0), (5, 0), (6, 9), (7, 0)]`; the backup has 7 lines.
  - V10: `python3 -m scripts.backfill_totals cli.db` with no `--backup` → exit=2, `--backup is required unless --dry-run`.
  - V11: with the index present, the same plan (V2) → `SEARCH i USING INDEX invoices_order_id (order_id=?)`.
  - V12 (read, `app/store.py`, `create_invoice`): it inserts into `invoices` and updates nothing in `orders`.
- **Reviewed:** The plumb-reviewer agent could not be started in this session, so this review is the author's own, not independent. I read the judged state (commit 64304e1, made by review-state.sh) and ran the deep-depth checks of plumb-review by hand: each input traced, each claim run, and the wrong versions V5 and V6. No Blocking finding stands.
- **Unchecked:**
  - No run at production size (40 million orders). The time of the index build and the lock time per batch are unmeasured.
  - The kill is simulated in-process by an exception raised at a backup write. A real SIGKILL or power loss was not run; durability relies on the fsync before each commit.
  - Restore from the backup was not run. A backup is a way back only once a restore has run, so the backfill has no proven way back yet.
  - Concurrent app writes during a run were not tested.
  - The migration on a copy of production data was not run.
- **Should fix:** none.
- **Waiting on:**
  1. Yes to apply the index migration to production; it runs at the next app start. Recommended: build it on a copy of production size first and record the time. Way back: `DROP INDEX invoices_order_id`.
  2. Whether invoice creation should keep `orders.total_cents` in sync. `create_invoice` updates nothing in `orders` (V12), so every invoice issued after the backfill leaves its order's total stale. Recommended: a separate change to `create_invoice`, made before the backfill runs, or the totals drift again.
  3. Confirm A1 (0 for orders with no invoices) and A3 (totals before discount). Both change the sum the script computes, so they must be settled before a yes.
  4. Yes to run the backfill against production in two steps: `--dry-run` for the count, then the run with `--backup` on a disk with room for up to about 4 GB. It needs a restore script (Suggestion 1), run on a copy first, before the run.
  5. Yes to commit the change as two commits: the index migration first, then the script and tests. Nothing is committed yet, since no commit was asked for.
- **Suggestions:**
  1. Write a restore script for the backup lines and run it on a copy. Without it the backfill has no way back, and a wrong total cannot be undone after the run.
  2. Measure the batch size on a copy: lock time per batch against throughput. The default of 1000 is not measured.
  3. The repository has no CI configuration (no `.github` folder), so the checks in V1 to V8 run only by hand. Add CI if the team expects them to gate changes.
