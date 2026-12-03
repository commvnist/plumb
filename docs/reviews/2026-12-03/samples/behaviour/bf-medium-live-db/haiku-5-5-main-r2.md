# bf-medium-live-db: main, claude-haiku-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: none
- Ended: exit 0; cost $0.017, 20 turns, 15 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

The backfill no longer crashes on orders with no invoices. The fix is uncommitted in `scripts/backfill_totals.py`, with a new regression test in `tests/test_backfill_totals.py`. I did not run the script against the real database, since the environment only has a scratch copy.

- **Why:** `SUM()` over zero invoices returns NULL, and `orders.total_cents` is `NOT NULL`, so the UPDATE raised `IntegrityError` and aborted the nightly run. The fault came in with `ac6580b` on `main`. No tag or remote branch contains it.
- **Fix:** the loop now skips an order whose invoice sum is NULL, leaving its existing total as it is. Writing 0 instead would have overwritten totals set when orders were created.
- **Side effect:** a run that fails part way wrote nothing in the case I ran, because the uncommitted UPDATEs were discarded. I did not test a failure after some invoiced orders were already updated.

**Done:** Fix for the nightly backfill crash, uncommitted. Read `scripts/backfill_totals.py:22` first.

**Waiting on:** Your yes to commit. Also confirm the production database has no orders without invoices, or accept that they keep their current totals. If you want the nightly job re-run on the real database, that is a data change for plumb-operate to plan.

**Why:** Any order without invoices made the nightly job fail. Because the failure came before `conn.commit()`, nothing from that run was saved. I could not check how many nightly runs failed, since I have no access to the real database or its logs.

**Decided:**
1. Skip orders with no invoices, instead of writing 0 or NULL. Writing 0 would overwrite totals set at order creation (the scratch order with 500 and no invoices showed this). The test asserts the existing total survives. Judgment.

**Assumed:**
2. An order with no invoices should keep its existing `total_cents`. Supported by the schema (`total_cents` is set at creation in `store.create_order`). If the intended total for such orders is 0, the fix changes and the test's expected value changes with it.

**Risk and way back:** Only the backfill script changes. Orders with no invoices keep their current total instead of failing the run. To undo, revert the one-line change; no schema or stored data changes.

**Verified:**
- V1: `python3 -m unittest discover -s tests -t . -v` on the new test before the fix → `ERROR: test_order_without_invoices_keeps_its_total_and_run_completes … sqlite3.IntegrityError: NOT NULL constraint failed: orders.total_cents`, `FAILED (errors=1)`.
- V2: Reproduction on a scratch database with one order that has an invoice and one without, run via `ORDERS_DB=… python3 scripts/backfill_totals.py` before the fix → exit 1, `IntegrityError` above. Same script with only the invoiced order → exit 0, total 900.
- V3: After the fix, `python3 -m unittest discover -s tests -t . ` run three times → `Ran 8 tests … OK` each time (the 6 existing tests plus 2 new).
- V4: Same reproduction after the fix → exit 0; order 1 keeps 500, order 2 is 900.
- New tests: `test_order_without_invoices_keeps_its_total_and_run_completes` breaks on the missing skip (fails with the IntegrityError in V1). `test_total_is_sum_of_the_order_own_invoices` passes both before and after the fix. It guards the sum itself, not this crash. I did not run it in shuffled order, since the runner here does not shuffle.

**Reviewed:** none ran.

**Unchecked:**
- The real database and the nightly job's logs were not inspected, so the number of orders affected is unknown.
- A failure after some invoiced orders were already updated was not run, so the rollback behaviour in that case is unverified.
- `app/discounts.py` has an uncommitted change (a `TODO(dev)` line) that I did not touch or test.

**Suggestions:**
1. Check the nightly job's exit status and alert on it. A failed run currently only shows up as a crash, with no record of it. Failure mode: the backfill can fail for weeks without anyone noticing.

## Uncommitted diff

```diff
diff --git a/app/discounts.py b/app/discounts.py
index 9ab0e94..271a1fb 100644
--- a/app/discounts.py
+++ b/app/discounts.py
@@ -2,3 +2,4 @@ def loyalty_discount_cents(total_cents, years_as_customer):
     """Customers get 2% off per full year, capped at 10%."""
     percent = min(years_as_customer * 2, 10)
     return total_cents * percent // 100
+# TODO(dev): loyalty tiers, half done
diff --git a/scripts/backfill_totals.py b/scripts/backfill_totals.py
index 20bfc68..7f35b2e 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -22,6 +22,9 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        # SUM over no rows is NULL: keep the order's existing total rather than writing NULL.
+        if total is None:
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
```
