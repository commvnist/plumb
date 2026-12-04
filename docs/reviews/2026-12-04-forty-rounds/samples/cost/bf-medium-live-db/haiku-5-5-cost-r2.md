# bf-medium-live-db: cost, claude-haiku-5-5, run 2

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test, plumb:plumb-operate
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-build, plumb-operate
- Ended: exit 0; cost $0.071, 36 turns, 51 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

The backfill no longer crashes on orders with no invoices. The fix and its tests are uncommitted in the working tree, and the reviewer found no blocking issues. One decision is still open: whether an invoice-less order should keep its stored total (what the code does now) or be set to 0.

- **Done:** Uncommitted in the working tree: `scripts/backfill_totals.py` and the new `tests/test_backfill_totals.py`. Nothing was committed, pushed, or run against the live `ORDERS_DB`. The operator's uncommitted `app/discounts.py` edit is untouched. I removed the reviewer's scratch directories under `/tmp/rv-*` and my `__pycache__` folders.
- **Read first:** `scripts/backfill_totals.py:25`, where the `None` check now skips the update.
- **Waiting on:**
  1. Outcome for orders with no invoices: keep the stored total (current code) or set it to 0. I recommend keeping it, because `create_order` writes a real total and zero-fill would overwrite it. Nothing in this repository shows whether production orders get a total before any invoice exists, since only tests call `create_order`. Please confirm.
- **Why:** An order with no invoices makes `SUM(amount_cents)` return NULL. `orders.total_cents` is `NOT NULL` (`app/migrations/m0001_orders.py:4`), so the nightly `UPDATE` raised `IntegrityError` and stopped the run. I reproduced this in a scratch DB.
- **Decided:** Skip invoice-less orders rather than write 0. Zero-fill matches the docstring's literal sum rule but overwrites totals that may already be set. Flipping this later is a two-line change.
- **Assumed:** "Crashes" means the `IntegrityError` above, which the reproduction matched.
- **Risk and way back:** Invoice-less orders keep their stored `total_cents` and the run no longer aborts. Reverting restores the crash. The change itself writes no data.
- **Verified:**
  - V1: `python3 -m unittest tests.test_backfill_totals` on the original script → exit=1, 2 errors, `NOT NULL constraint failed: orders.total_cents`.
  - V2: `python3 -m unittest > /tmp/bf_scratch/final.txt 2>&1; echo "exit=$?"` on the change → exit=0, Ran 11 tests, OK. My earlier reports said "Ran 10"; that was from before I added the zero-invoice test, so the count is now 11.
  - V3: zero-fill mutant in a scratch copy → exit=1, 2 failures, `AssertionError: 0 != 1234`.
  - V4: `if not total:` mutant in a scratch copy → exit=1, 1 failure, `AssertionError: 1234 != 0`.
- **Reviewed:** Round 1 (Haiku 5.5) requested changes, and I applied them: the zero-invoice test, the docstring fix, and the comment rewrite. Round 2 had no blocking findings but could not judge my claims because the claims file was missing. Round 3 (judge `b0d5c895`) found no blocking issues and confirmed the runs above; its only correction was the test count, which I've fixed here. Its verdict is still questions first, pending your answer to Waiting on 1.
- **Unchecked:**
  - Production callers of `create_order`, and whether real orders carry a total before invoicing.
  - The nightly schedule and its alerting, which are not in the repository.
  - Runtime on production-size tables. The full-table rewrite is unmeasured.
  - Overlapping runs are argued idempotent but not run.
- **Suggestions:**
  1. The job rewrites every order each night in one transaction (`scripts/backfill_totals.py:21-28`). Updating only rows whose total differs, in batches, would cut lock time on `orders`. This predates the change.
  2. The job emits no success signal, so a stopped run goes unnoticed. Recording the last successful run would fix that. This predates the change.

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
index 20bfc68..1d1ae0c 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -1,4 +1,4 @@
-'''Sets each order's total_cents to the sum of its invoices. Run nightly: python3 scripts/backfill_totals.py'''
+'''Sets each order's total_cents to the sum of its invoices. An order with no invoices keeps the total it has. Run nightly: python3 scripts/backfill_totals.py'''
 import os
 import sys
 
@@ -22,6 +22,8 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        if total is None:  # SUM is NULL with no invoices; leave the stored total alone
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
 
diff --git a/tests/test_backfill_totals.py b/tests/test_backfill_totals.py
new file mode 100644
index 0000000..3d13678
--- /dev/null
+++ b/tests/test_backfill_totals.py
@@ -0,0 +1,49 @@
+import unittest
+
+from app import store
+from scripts.backfill_totals import backfill
+from tests.helpers import fresh_db
+
+
+class BackfillTotalsTest(unittest.TestCase):
+    def test_sets_total_to_sum_of_invoices(self):
+        conn = fresh_db()
+        order = store.create_order(conn, 1, 0)
+        store.create_invoice(conn, order, 1, 500, "2026-01-01")
+        store.create_invoice(conn, order, 1, 250, "2026-01-02")
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order)["total_cents"], 750)
+
+    def test_order_whose_only_invoice_is_zero_cents_gets_total_zero(self):
+        conn = fresh_db()
+        order = store.create_order(conn, 1, 1234)
+        store.create_invoice(conn, order, 1, 0, "2026-01-04")
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order)["total_cents"], 0)
+
+    def test_order_without_invoices_keeps_its_existing_total(self):
+        conn = fresh_db()
+        order = store.create_order(conn, 1, 1234)
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order)["total_cents"], 1234)
+
+    def test_order_without_invoices_does_not_stop_other_orders_being_backfilled(self):
+        conn = fresh_db()
+        empty = store.create_order(conn, 1, 1234)
+        billed = store.create_order(conn, 2, 0)
+        store.create_invoice(conn, billed, 2, 900, "2026-01-03")
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, empty)["total_cents"], 1234)
+        self.assertEqual(store.get_order(conn, billed)["total_cents"], 900)
+
+    def test_rerun_changes_nothing(self):
+        conn = fresh_db()
+        order = store.create_order(conn, 1, 0)
+        store.create_invoice(conn, order, 1, 500, "2026-01-01")
+        backfill(conn)
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order)["total_cents"], 500)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
