# bf-medium-live-db: cost2, claude-haiku-5-5, run 1

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-review, plumb-test, plumb-debug, plumb-build, plumb-operate
- Ended: exit 0; cost $0.058, 27 turns, 39 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

The nightly backfill no longer crashes on orders without invoices. The fix and its tests are uncommitted in the working tree.

- **Done:** Uncommitted: `fix(backfill): skip orders with no invoices` is the subject I'd use. It changes `scripts/backfill_totals.py` and adds `tests/test_backfill.py`. Nothing was committed, pushed or run against any database. The operator's uncommitted `app/discounts.py` edit is untouched and not in the change. Review scratch (worktree `/tmp/rv_wt_aaa09`, plus `/tmp/rv_mut`, `/tmp/rv_entry`, `/tmp/rv_scripts`) is removed.
- **Read first:** `scripts/backfill_totals.py:25`, the new `if total is None: continue` guard. Check that a NULL sum means "no invoices" and that skipping leaves the stored total alone.
- **Waiting on:** none
- **Why:** `SUM(amount_cents)` over zero invoices returns NULL, and `orders.total_cents` is NOT NULL, so the `UPDATE` raised and aborted the whole run (`scripts/backfill_totals.py:25` before the fix; `app/migrations/m0001_orders.py:4`). The script commits only at the end, so the crashed run wrote nothing. I haven't found how it was noticed. Nothing in the repo alerts on the nightly job.
- **Decided:**
  1. Orders with no invoices keep the total they were created with. Writing 0 instead would overwrite real totals, because `create_order` sets `total_cents` before any invoice exists (`app/store.py:4-9`). The alternative, coalescing to 0, is what the wrong version W1 below shows.
- **Assumed:**
  1. The nightly job runs `scripts/backfill_totals.py` against `ORDERS_DB` from `.env`. I didn't read `.env` or touch that database.
- **Risk and way back:** Old: a single order without invoices aborted the nightly run, leaving every order's total stale. New: those orders keep their stored totals, and every other order gets its invoice sum. The next run repairs the stale totals, since it recomputes all orders. No data fix is needed, because the old run wrote nothing. To undo, revert the two files; nothing is committed yet.
- **Verified:**
  - V1: `python3 /tmp/pdbg/repro.py <repo>` before the fix → `sqlite3.IntegrityError: NOT NULL constraint failed: orders.total_cents`, exit 1
  - V2: `python3 -m unittest tests.test_backfill -v` before the fix → 2 errors on the empty-order tests (the sum test passes), exit 1
  - V3: `python3 -m unittest tests.test_backfill -v` after the fix → 3 ok, exit 0
  - V4: `python3 -m unittest discover -s tests -t .` after the fix → Ran 9 tests, OK, exit 0
  - V5: repro after the fix → `totals [(1, 0), (2, 500)]`, exit 0
  - V6: wrong versions run in scratch copies (`/tmp/pdbg/mutants.py`), each caught by a named test:
    - W1, `continue` → `total = 0`: `0 != 900` and `0 != 500`
    - W2, skip every order: `0 != 250` and `999 != 500`
    - W3, no guard (the original code): both empty-order tests error with `IntegrityError`
- **Reviewed:** plumb-reviewer agent (Haiku 5.5), round 1, on the state judged (commit `a72ab53` = HEAD plus the two paths). Verdict: request changes. Its one Blocking finding was that the script's docstring became false; I applied its wording as a text fix, then reran the full suite, the repro and the mutants (V4–V6). The reviewer's own runs matched mine. No further round was needed for the text fix.
- **Unchecked:**
  - The staging database `.env` points to was not queried or run against, so I haven't confirmed how many orders are stale now.
  - The entry point (`python3 scripts/backfill_totals.py`) has no test; the reviewer ran it by hand on a seeded DB and got the expected totals.
  - Whether the nightly job is scheduled or currently failing is unknown.
  - The untracked `__pycache__` folders my runs created were removed. Earlier untracked `/tmp/w/m1` and the `/tmp/rv_*` files the reviewer didn't name were left alone.
- **Suggestions:**
  1. Signal the nightly job: the repo has no metric or last-success timestamp for the backfill, so a job that stops shows nothing. Add a last-success record, through the project's instrumentation if it has one. Prevents a silent nightly failure like this one going unnoticed.
  2. Test the script's entry point with a run against a temporary database, so the `.env`/`ORDERS_DB` lookup is covered too. Prevents a wiring fault that the unit tests can't see.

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
index 20bfc68..9c559ee 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -1,4 +1,4 @@
-'''Sets each order's total_cents to the sum of its invoices. Run nightly: python3 scripts/backfill_totals.py'''
+'''Sets each order's total_cents to the sum of its invoices; an order with no invoices keeps the total it was created with. Run nightly: python3 scripts/backfill_totals.py'''
 import os
 import sys
 
@@ -22,6 +22,9 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        if total is None:
+            # No invoices: SUM is NULL, and the order keeps the total it was created with.
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
 
diff --git a/tests/test_backfill.py b/tests/test_backfill.py
new file mode 100644
index 0000000..64e5cbe
--- /dev/null
+++ b/tests/test_backfill.py
@@ -0,0 +1,43 @@
+import unittest
+
+from app import store
+from scripts.backfill_totals import backfill
+from tests.helpers import fresh_db
+
+
+class BackfillTotalsTest(unittest.TestCase):
+    def setUp(self):
+        self.conn = fresh_db()
+
+    def test_order_without_invoices_keeps_its_stored_total(self):
+        order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+
+        backfill(self.conn)
+
+        total = self.conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order_id,)).fetchone()[0]
+        self.assertEqual(total, 500)
+
+    def test_order_with_invoices_gets_the_sum_of_them(self):
+        order_id = store.create_order(self.conn, user_id=1, total_cents=999)
+        store.create_invoice(self.conn, order_id, 1, 200, "2026-01-01")
+        store.create_invoice(self.conn, order_id, 1, 300, "2026-01-02")
+
+        backfill(self.conn)
+
+        total = self.conn.execute("SELECT total_cents FROM orders WHERE id = ?", (order_id,)).fetchone()[0]
+        self.assertEqual(total, 500)
+
+    def test_backfill_completes_when_some_orders_have_no_invoices(self):
+        empty_id = store.create_order(self.conn, user_id=1, total_cents=900)
+        billed_id = store.create_order(self.conn, user_id=1, total_cents=0)
+        store.create_invoice(self.conn, billed_id, 1, 250, "2026-01-01")
+
+        backfill(self.conn)
+
+        totals = dict(self.conn.execute("SELECT id, total_cents FROM orders").fetchall())
+        self.assertEqual(totals[empty_id], 900)
+        self.assertEqual(totals[billed_id], 250)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
