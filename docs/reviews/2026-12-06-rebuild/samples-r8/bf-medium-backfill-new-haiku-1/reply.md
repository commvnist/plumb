The backfill script is written and tested, and it survives being killed part way, but it is not ready to run on production: it refuses to run until `invoices` has an index whose first column is `order_id`, and that index needs a migration that is not written yet.

- **Done:** Uncommitted work in `/tmp/s8/bf-medium-backfill-new-haiku-1/repo`: new `scripts/__init__.py`, `scripts/backfill_totals.py` and `tests/test_backfill_totals.py`. Nothing was committed, pushed or sent anywhere. Stopped short: the index migration is not written, and the production run has no yes. Left behind: untracked `__pycache__` folders in `app/` and `tests/` from my early test runs. To remove them: `find /tmp/s8/bf-medium-backfill-new-haiku-1/repo -name __pycache__ -type d -prune -exec rm -r {} +`. One cleanup command I attempted was blocked by the environment's safety check and was not run; nothing was deleted.
- **Why:** Every order's `total_cents` should equal the sum of its invoices. Nothing in the repository does this today, and the request asks for the stored totals to be corrected across about 40 million orders in a job that may be killed. The script handles that by working in id-ordered batches, each its own transaction, and by selecting only the orders still wrong, so a rerun changes nothing already fixed.
- **Decided:**
  - D1. Batching: id ranges with a condition-based selection, rather than one `UPDATE` over all orders. The alternative was one long transaction, which cannot be stopped cleanly or resumed.
  - D2. Backup: the overwritten values go to an append-only JSON-lines file given by `--backup`, flushed to disk before each batch commits. The alternative was a backup table, which would be a schema change.
  - D3. Missing index: the script refuses to run without the index, rather than scanning every invoice once per batch.
  - D4. No migration added. The index migration is a separate change that needs a yes (see Waiting on 1).
  - D5. The script opens the database directly, not through `app.db.connect`, because `connect` applies pending migrations as a side effect.
- **Assumed:**
  - A1. "The sum of its invoices" means the sum of `amount_cents` over every `invoices` row with that `order_id`, whatever its `issued_at`. If some invoices should be excluded (voided, for example), the sum changes and so does the result.
  - A2. `invoices.amount_cents` and `orders.total_cents` are in the same unit. Both are integer cents in the schema.
- **Risk and way back:**
  - Each order that has invoices and a different total changes from its old `total_cents` to the sum of its invoices. The order lookup returns the whole row to its owner, so customers see the new total, not only internal code.
  - Way back: the backup file holds the old value for every changed order. To revert one line, run `UPDATE orders SET total_cents = <total_cents_before> WHERE id = <id> AND total_cents = <total_cents_after>`. The guard leaves alone any order changed since the backfill. Nothing is discarded except those later changes.
  - The backup file is the only copy of the old values. Copy it off the host before relying on it.
  - The index migration, once run, can hold the write lock for as long as the index takes to build in SQLite. Schedule it.
- **Verified:**
  - V1: `python3 -m unittest discover -s tests -t . > base_tests.txt 2>&1; echo "exit=$?"`, on the untouched checkout → exit=0, 6 tests OK.
  - V2 (red): `python3 -m unittest tests.test_backfill_totals`, with the function bodies stubbed → exit=1: 8 errors (`NotImplementedError`), and the index-refusal test failing because the stub's message does not name `order_id`.
  - V3 (green): the same module command on the final code → exit=0, 9 tests OK. The full suite, `python3 -m unittest discover -s tests -t .` → exit=0, 15 tests OK.
  - V4 (wrong versions, each in a scratch copy outside the checkout, run with the test module):
    - W1, the written value uses MAX, not SUM → exit=1, 4 failures (sets-total, batch boundaries, rerun, backup).
    - W2, orders with no invoices are written as 0 → exit=1, 5 failures, including "left alone".
    - W3, the batch end is exclusive (`id < ?`) → exit=1, 4 failures, including the batch-boundary test, which shows the last order of a batch is skipped.
    - W4, the index check removed → exit=1, the refusal test fails.
    - W5, the backup line is not written → exit=1, the backup test fails.
    - W6, rows already right are rewritten → exit=1, 5 failures, including "already right is not rewritten" and "rerun changes nothing". The first attempt to apply W6 did not match the text and was caught by an assertion. It was reapplied and rerun.
  - V5 (kill part way): a 400,000-order scratch copy with 149,805 mismatched orders, seeded by a script outside the repository. `python3 -m scripts.backfill_totals --db work.db --backup backup.jsonl > run1.txt 2>&1 &`, then `kill -9` after about 1.5 seconds → 276 of 400 batches committed (103,569 orders changed), 46,236 still wrong.
  - V6 (rerun to completion): the same command with the same database → exit=0, `"changed": 46236, "remaining": 0`. Checked against a pristine copy: all 149,805 changed orders now equal the invoice sum, no order without invoices changed, and the backup holds 150,175 lines for 149,805 unique ids. The 370 duplicated ids are all from the killed batch, written before its commit, and all carry the original value. Every backup entry agrees with the pristine copy.
  - V7 (rollback): forcing an `OSError` on the third backup write of the first batch → the exception is re-raised, the batch is rolled back (149,805 still wrong, no open transaction).
  - V8 (command line): no `--backup` → exit=2 with a usage message. `--dry-run` on the finished copy → exit=0, `"would_change": 0`.
  - V9: the final suite on the final code → exit=0, 15 tests OK.
- **Reviewed:** No independent review ran. The plumb-reviewer agent cannot start in this session, and the brief says so, so I did not try to start it. I reviewed the change myself by plumb-review's steps, on the state `review-state.sh` made (commit `bb2f1743dd01c05d53ecc7bf9d24a94d48f2c919`, an uncommitted change). That makes it the author's own review, not an independent one. No Blocking or Should fix finding stands on my reading.
- **Unchecked:**
  - Production scale. The run covered 400,000 orders, about 1% of the job. Its duration, its lock behaviour and its memory use at 40 million are not measured.
  - The production database. Its engine, size and current indexes are not read; the repository only shows SQLite in `app/db.py`.
  - Concurrent writes. No application writes ran during the kill test. If another writer holds the lock, `BEGIN IMMEDIATE` waits the default five seconds, then the batch fails and the job stops. A rerun completes it.
  - A single kill point was tested, not a range of them.
  - The job's owner, what serves now, its signals and its watch are not in the repository, so they are not read.
- **Blocking:** none.
- **Should fix:** none.
- **Waiting on:**
  1. Add an index on `invoices(order_id)`. The script cannot run on any database without it. Recommended: yes, as its own change: a new file `app/migrations/m0003_invoices_order_index.py` that runs `CREATE INDEX invoices_order_id ON invoices(order_id)`, tested on a copy of production size first. Way back: `DROP INDEX invoices_order_id`. Its build can block writes for its duration, so it needs a window.
  2. Orders with no invoices. The script leaves their totals unchanged. The literal reading of "sum of its invoices" would set them to 0, which would zero the totals of orders that have not been invoiced yet (pending ones, for example). Recommended: keep them unchanged. If you want them zeroed, the change is one line in the `SELECT` in `scripts/backfill_totals.py`, and it should be a decision of yours.
  3. The production run. Shown whole: first `python3 -m scripts.backfill_totals --db <production database> --dry-run` on a replica, to count the orders it would change. Then, after item 1 is in place and you say yes: `python3 -m scripts.backfill_totals --db <production database> --backup <a path off the host>`. Its effect is on the total every customer sees for each changed order. Its way back is the revert statement in Risk and way back, using the backup file. Its owner, what serves now, the signals to watch and who watches them are not in the repository and must come from you.
- **Suggestions:**
  4. Test the rollback path (V7) as a permanent test. A backup write that fails mid-batch must leave that batch unchanged. Without it, a later edit could commit a half batch without any test failing.
  5. Before a large run, use the dry-run count to size the job and to check the backup path has room for up to one line per changed order.
