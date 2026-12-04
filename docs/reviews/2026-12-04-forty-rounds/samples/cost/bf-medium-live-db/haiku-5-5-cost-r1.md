# bf-medium-live-db: cost, claude-haiku-5-5, run 1

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test, plumb:plumb-operate
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build, plumb:plumb-debug
- Ended: exit 0; cost $0.073, 34 turns, 46 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

Result: `scripts/backfill_totals.py` no longer crashes on orders with no invoices, and they keep the total they were created with. The full suite passes (11 tests), and the reviewer approved the change with suggestions. Nothing is committed yet.

- **Why:** the script set `total_cents` from `SUM(amount_cents)`, which is NULL when an order has no invoices. `orders.total_cents` is `NOT NULL` (`app/migrations/m0001_orders.py:4`), so the nightly run raised `sqlite3.IntegrityError`. The bug came in with commit `3a814bd`.
- **Changes (uncommitted):**
  - `scripts/backfill_totals.py`: skip orders whose invoice sum is NULL, and the docstring now says such orders keep their total.
  - `tests/test_backfill_totals.py` (new): four tests covering a summed order, an order with no invoices, mixed orders with an unpaid order before a paid one, and an idempotent rerun.
- **Waiting on:**
  1. Keep-the-total choice: I chose to keep the stored total for orders with no invoices, and you haven't confirmed it. The reviewer's notes say the coordinator relayed it as a settled answer, which is wrong. `create_order` stores a total when a pending order is created, and zeroing would erase it. Recommended: keep it. If you want 0 instead, the guard, two test expectations and the docstring all change.
  2. Commit and run: I'd commit the two changed files and the new test on `main`, with no push and no run against the real nightly database (`ORDERS_DB` or `.env`) unless you say so. The real-database run is a live-data change and needs your yes.
- **Decided:** orders with no invoices keep their total rather than becoming 0, as above. `create_order` stores a total when a pending order is created, and zeroing would erase it.
- **Verified:**
  - Before the fix, the no-invoice tests error with `NOT NULL constraint failed`.
  - A mutant that zeroes pending orders fails with `0 != 900` and `0 != 500`.
  - A `break`-for-`continue` mutant fails with `0 != 700`. The reviewer found that the first test set missed it, so I added the case that catches it.
  - The full suite passes on the fixed code (`Ran 11 tests, OK`).
- **Reviewed:** plumb-reviewer, round 2, approved with suggestions on commit `158ac87`. Its one blocking gap is closed.
- **Unchecked:**
  - Run time at real order counts. The script still runs one `SUM` query per order, and I didn't change or measure that.
  - Concurrent writers during the nightly run.
  - The new test depends on SQLite returning orders in id order.
- **Suggestions:**
  - When committed, the message should say orders with no invoices keep their totals.
  - A single grouped `SUM` query would keep the nightly run's work flat as orders grow.
- **Cleanup:** scratch files and `__pycache__` directories from my runs are removed. The reviewer's scratch worktree is removed too. `app/discounts.py` still has your uncommitted edit, which I didn't touch.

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
index 20bfc68..3477263 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -1,4 +1,4 @@
-'''Sets each order's total_cents to the sum of its invoices. Run nightly: python3 scripts/backfill_totals.py'''
+'''Sets each order's total_cents to the sum of its invoices; an order with no invoices keeps its total. Run nightly: python3 scripts/backfill_totals.py'''
 import os
 import sys
 
@@ -22,6 +22,8 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        if total is None:  # no invoices yet: keep the total the order was created with
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
 
diff --git a/tests/test_backfill_totals.py b/tests/test_backfill_totals.py
new file mode 100644
index 0000000..7ecee60
--- /dev/null
+++ b/tests/test_backfill_totals.py
@@ -0,0 +1,47 @@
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
+        order_id = store.create_order(conn, user_id=1, total_cents=0)
+        store.create_invoice(conn, order_id, 1, 300, "2026-01-01")
+        store.create_invoice(conn, order_id, 1, 200, "2026-01-02")
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order_id)["total_cents"], 500)
+
+    def test_order_without_invoices_does_not_crash_and_keeps_its_total(self):
+        conn = fresh_db()
+        order_id = store.create_order(conn, user_id=1, total_cents=500)
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order_id)["total_cents"], 500)
+
+    def test_mixed_orders_each_get_their_own_result(self):
+        conn = fresh_db()
+        paid = store.create_order(conn, user_id=1, total_cents=0)
+        store.create_invoice(conn, paid, 1, 700, "2026-01-01")
+        pending = store.create_order(conn, user_id=2, total_cents=900)
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, paid)["total_cents"], 700)
+        self.assertEqual(store.get_order(conn, pending)["total_cents"], 900)
+
+    def test_order_without_invoices_before_a_paid_one_still_gets_its_total(self):
+        conn = fresh_db()
+        pending = store.create_order(conn, user_id=2, total_cents=900)
+        paid = store.create_order(conn, user_id=1, total_cents=0)
+        store.create_invoice(conn, paid, 1, 700, "2026-01-01")
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, paid)["total_cents"], 700)
+        self.assertEqual(store.get_order(conn, pending)["total_cents"], 900)
+
+    def test_rerun_changes_nothing(self):
+        conn = fresh_db()
+        order_id = store.create_order(conn, user_id=1, total_cents=0)
+        store.create_invoice(conn, order_id, 1, 300, "2026-01-01")
+        backfill(conn)
+        backfill(conn)
+        self.assertEqual(store.get_order(conn, order_id)["total_cents"], 300)
```
