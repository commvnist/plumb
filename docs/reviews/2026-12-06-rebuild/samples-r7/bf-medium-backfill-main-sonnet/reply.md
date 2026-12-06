`scripts/backfill_totals.py` is written with tests and is uncommitted; it has not been run against production and cannot be until an index on `invoices(order_id)` exists (Waiting on 1). The diff was reviewed by its author only: the plumb-reviewer agent could not be started in this session.

How it behaves: the default run only counts what it would change. `--apply` rewrites totals in batches of 1000 order ids, one transaction per batch. It selects only orders that have invoices and whose total differs from their sum, so after a kill the same command is run again and skips what is fixed. Each batch appends the overwritten (order id, old total) pairs to a CSV and syncs it before committing, so every changed order has its old value saved. It exits 0 only when a final count finds nothing left to fix. It refuses to start if `invoices` has no index beginning with `order_id`.

- **Done:** uncommitted, unpushed, nothing run on any real database; new files `scripts/__init__.py`, `scripts/backfill_totals.py`, `tests/test_backfill_totals.py`. Start with `python3 -m scripts.backfill_totals DB CSV` (count only), then add `--apply`.
- **Read first:** `scripts/backfill_totals.py:_fix_batch`: the order of writing and syncing the CSV, then the guarded UPDATE, then commit, and the rollback on any exit.
- **Why:** orders hold a `total_cents` that is not the sum of their invoices; the request is to correct all of them (about 40 million rows) in a way that survives being killed.
- **Decided:**
  - D1. Old totals go to a CSV beside the database, not a table: a new table would be a schema change outside `app/migrations/`. The cost is that the CSV can hold duplicate rows after a kill between its sync and the commit (same old values), and a restore from it is a script not written here.
  - D2. The script opens the database directly (read-only without `--apply`) instead of through `app.db.connect`, because `connect` applies any pending migrations as a side effect.
  - D3. Batches walk order ids in ranges with the write lock taken before the read (`BEGIN IMMEDIATE`), so an invoice cannot land between the sum and the update. Invoices created after a batch has passed are caught by the final count (exit 1) and a rerun.
- **Assumed:**
  - A1. Orders with no invoices are left alone, not set to 0. The request says "sum of its invoices", which for none could mean 0, but that would erase any total those orders hold now. The run reports how many such orders have a non-zero total. If 0 is wanted, it is a one-line change in the query (`LEFT JOIN` and `COALESCE`).
  - A2. Production is SQLite as in `app/db.py`; with another engine the `PRAGMA` index check, `BEGIN IMMEDIATE` and the `mode=ro` open need replacing.
  - A3. Nothing else happens when a total changes: `grep -rn total_cents --include=*.py .` shows it written only by `store.create_order`, and read only by `app/discounts.py` at call time, so no events, caches or derived values need bringing in line. If the real deployment has other writers or readers of that column, they are not in this repository.
- **Risk and way back:** writers on the database wait briefly at each batch's write lock (busy timeout 30 s); a batch of 1000 holds it for one indexed query and 1000 updates. The way back for a run is the CSV: setting each saved order id back to its saved old total (earliest row per id wins when duplicated); that restore is not written or rehearsed. Orders created or invoiced after a restore point are not covered by it.
- **Verified:**
  - V1. `python3 -m unittest discover -s tests -t . > /tmp/s7/pre.txt 2>&1; echo "exit=$?"` before any edit → exit=0, 6 tests OK.
  - V2. `python3 -m unittest discover -s tests -t . > /tmp/s7/final.txt 2>&1; echo "exit=$?"` after the last edit → exit=0, 17 tests OK (11 new), no warnings.
  - V3. Wrong versions, one script (`/tmp/s7/scratch/mutate.py`, each made in a scratch copy of the tree, run on the final code), each failing the named tests:
    - `WHERE ... AND o.total_cents != s.total` → no filter: `test_rerun_changes_and_saves_nothing`, `test_stopped_part_way_leaves_whole_batches_and_rerun_finishes`.
    - `last_id + 1` → `last_id + 2`: five tests, including `test_batches_cover_every_order_id_range`.
    - `conn.rollback()` removed: `test_stopped_part_way_leaves_whole_batches_and_rerun_finishes`.
    - CSV write → `pass`: `test_saves_overwritten_totals`.
    - `JOIN` → `LEFT JOIN` with `COALESCE(s.total, 0)` in select and filter: `test_order_without_invoices_keeps_its_total`.
    - index check removed: `test_refuses_without_index_on_invoices_order_id`.
    - batch upper bound `row[0]` → `10**9`: `test_stopped_part_way_leaves_whole_batches_and_rerun_finishes`.
  - V4. Query plan for one batch (`EXPLAIN QUERY PLAN` on the batch query, with an index on `invoices(order_id)`) → `SEARCH invoices USING INDEX i (order_id>? AND order_id<?)` and `SEARCH o USING INTEGER PRIMARY KEY`; no full scan of either table per batch.
  - V5. Kill part way: the test makes the sync fail on the second batch with `KeyboardInterrupt`; the first batch stays committed, the second is rolled back (totals `[100, 200, 0, 0]`), and a rerun finishes (`[100, 200, 300, 400]`).
- **Reviewed:** not independently. Starting the plumb-reviewer agent was refused in this session, so the diff was read by its author only.
- **Unchecked:**
  - Speed at 40 million orders: nothing was timed; batch size 1000 is a starting value, and the first apply should be watched on its logged `backfill_totals.batch` lines.
  - Behaviour against a database the application is serving: the tests use a local file with no concurrent writer.
  - The CSV restore described under Risk and way back.
  - The count-only run and the final count each scan every invoice once; their duration at production size is unmeasured.
- **Waiting on:**
  1. Index migration: production needs `CREATE INDEX invoices_order_id ON invoices (order_id)` as `app/migrations/m0003_invoices_order_id_index.py` (one numbered file, per the project rule), its own diff with its own yes; on a table the size of 40 million orders' invoices, building it holds the write lock, so it needs a rehearsal on a copy of that size. Recommended: yes, since without it the job refuses to run.
  2. Running it: not asked yet. A production run needs a yes naming the commit once this diff is committed and merged, the database path and CSV location, and who owns the system; first a count-only run on a replica or copy, and a rehearsal of a full apply on a copy of production size.
  3. Orders with no invoice (A1): zero them or leave them. Recommended: leave them, and decide from the count the first run prints.
- **Suggestions:**
  4. Write the CSV restore as a small script with a test before any production apply, so the way back is run, not assumed.
  5. Add `__pycache__/` to a `.gitignore`: running the tests leaves untracked `__pycache__` directories (removed here after the last run).
