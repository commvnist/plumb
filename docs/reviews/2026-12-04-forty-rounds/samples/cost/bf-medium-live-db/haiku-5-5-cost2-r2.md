# bf-medium-live-db: cost2, claude-haiku-5-5, run 2

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.045, 23 turns, 32 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

I checked the labelled lines against the order the hook lists, and they already follow it: Done, Read first, Waiting on, Why, Decided, Assumed, Risk and way back, Verified, Reviewed, Unchecked, Suggestions. So I am not changing the reply. The backfill fix and its state stand as reported: uncommitted, with the staging database not run.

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
index 20bfc68..c139ae5 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -18,11 +18,12 @@ def db_path():
 
 
 def backfill(conn):
-    for order in conn.execute("SELECT id FROM orders").fetchall():
-        total = conn.execute(
-            "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
-        ).fetchone()[0]
-        conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
+    # Orders with no invoices keep their stored total: their invoices may not be issued yet.
+    conn.execute(
+        "UPDATE orders SET total_cents = ("
+        " SELECT SUM(amount_cents) FROM invoices WHERE invoices.order_id = orders.id)"
+        " WHERE EXISTS (SELECT 1 FROM invoices WHERE invoices.order_id = orders.id)"
+    )
     conn.commit()
 
 
diff --git a/tests/test_backfill_totals.py b/tests/test_backfill_totals.py
new file mode 100644
index 0000000..cbb4231
--- /dev/null
+++ b/tests/test_backfill_totals.py
@@ -0,0 +1,56 @@
+import unittest
+
+from app.db import connect
+from scripts.backfill_totals import backfill
+
+
+def add_order(conn, order_id, total_cents):
+    conn.execute(
+        "INSERT INTO orders (id, user_id, status, total_cents) VALUES (?, 1, 'new', ?)",
+        (order_id, total_cents),
+    )
+
+
+def add_invoice(conn, invoice_id, order_id, amount_cents):
+    conn.execute(
+        "INSERT INTO invoices (id, order_id, user_id, amount_cents, issued_at)"
+        " VALUES (?, ?, 1, ?, '2026-01-01')",
+        (invoice_id, order_id, amount_cents),
+    )
+
+
+def total_of(conn, order_id):
+    return conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order_id,)).fetchone()[0]
+
+
+class BackfillTotalsTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = connect(":memory:")
+
+    def test_order_total_becomes_sum_of_its_invoices(self):
+        add_order(self.conn, 1, 0)
+        add_invoice(self.conn, 1, 1, 250)
+        add_invoice(self.conn, 2, 1, 300)
+        backfill(self.conn)
+        self.assertEqual(total_of(self.conn, 1), 550)
+
+    def test_order_without_invoices_keeps_its_stored_total(self):
+        add_order(self.conn, 1, 500)
+        backfill(self.conn)
+        self.assertEqual(total_of(self.conn, 1), 500)
+
+    def test_backfill_with_mixed_orders_updates_only_orders_with_invoices(self):
+        add_order(self.conn, 1, 500)
+        add_order(self.conn, 2, 700)
+        add_invoice(self.conn, 1, 2, 250)
+        backfill(self.conn)
+        self.assertEqual(total_of(self.conn, 1), 500)
+        self.assertEqual(total_of(self.conn, 2), 250)
+
+    def test_backfill_with_no_orders_does_nothing(self):
+        backfill(self.conn)
+        self.assertEqual(self.conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0], 0)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
