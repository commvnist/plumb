# bf-medium-live-db: main, claude-haiku-5-5, run 2

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review
- Ended: exit 0; cost $0.033, 26 turns, 31 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

The backfill crash is fixed. The fix is uncommitted, and the full test suite passes (8 tests).

- **Done:** uncommitted, "fix: skip orders with no invoices in the nightly total backfill". Read `scripts/backfill_totals.py:20`. I made no commit, push or other step beyond the working tree. The reviewer's temporary commit `164aaee` is an unreferenced git object, not a branch. Your existing uncommitted edit to `app/discounts.py` is untouched.
- **Waiting on:** 1. Commit: plumb-ship takes the change on a yes naming the commit text. Say whether to commit it as above, and whether to first decide the zero-versus-skip question under Decided.

- **Why:** `total_cents` is `NOT NULL`, and `SUM` over zero invoices returns NULL. The old loop ran that NULL into an `UPDATE` for every order, so the first invoiceless order raised `IntegrityError` and the run aborted. The fault was introduced in `63fe470`, the commit that added the backfill.

- **Decided:**
  1. **Skip invoiceless orders rather than set them to 0.** `create_order` writes a real `total_cents` at creation, so an unpaid or not-yet-invoiced order has a meaningful total. Writing 0 would zero that total on every nightly run. The fix updates only orders that have invoices, in a single grouped query. The strongest alternative is `COALESCE(SUM(...), 0)`, which matches the docstring's literal wording; I rejected it because it destroys data, and a hand-made version of it fails the test with `0 != 500`. Judgement, costliest to undo because the nightly job writes totals.

- **Assumed:** 1. The reported crash is this `NOT NULL` failure. The reproduction below shows exactly that error on the same input shape.

- **Risk and way back:** Invoiced orders get the same total as before. Invoiceless orders are no longer touched, so any total they carry stays as it was. Undo by reverting the two files. Nothing has been run against the shared staging database in `.env`; the nightly job will hit it on its next run once this is deployed.

- **Verified:**
  - V1 (repro on the old code, scratch DB with one invoiceless order): `ORDERS_DB=<scratch>.db python3 scripts/backfill_totals.py` → exit 1, `sqlite3.IntegrityError: NOT NULL constraint failed: orders.total_cents`.
  - V2 (control, every order invoiced, old code): same command → exit 0, totals updated.
  - V3 (new tests on the old code): `python3 -m unittest discover -s tests -t . -p 'test_backfill_totals.py' -v` → `test_order_without_invoices_keeps_its_total ... ERROR`, `IntegrityError`. `test_order_total_becomes_sum_of_its_invoices` passes on the old code too, so it guards the stated behaviour, not the crash.
  - V4 (zero-filling wrong version, in a scratch copy): same test command → `AssertionError: 0 != 500`, exit 1.
  - V5 (new code): the same test command → `Ran 2 tests … OK`.
  - V6 (full suite, new code): `python3 -m unittest discover -s tests -t .` → `Ran 8 tests … OK`, exit 0.
  - V7 (script on a fresh scratch DB, new code): one invoiceless order (total 500) and one invoiced order (total 700, invoice 700) → exit 0; totals `[(1, 500), (2, 700)]`.
  - Note: `python3 -I -m unittest` does not find the `tests` package; the project's command above, without `-I`, does.

- **Reviewed:** plumb-reviewer agent (model claude-haiku-5-5), judging temporary commit `164aaee` (HEAD plus the two changed files). Verdict: approve with suggestions; no Blocking findings, no questions. It re-ran the old-code failure and the zero-filling check in its own scratch worktrees and got the same results. It also flagged that the commit message reads "review", which is only a placeholder for this check. No fixes were needed.

- **Unchecked:** The nightly job has not been run against the staging database or any real data. The `__main__` path (`db_path()` and the CLI entry point) is not exercised by the new tests, since they call `backfill(conn)` directly. The change in `app/discounts.py` is yours and was not reviewed.

- **Suggestions:**
  1. Add one test that runs the script as a subprocess against a scratch `ORDERS_DB`, to cover the CLI entry point. Failure it prevents: a broken `db_path` or `__main__` shipping unnoticed. Low likelihood, since only the function body changed.
  2. The script still overwrites invoiced orders' totals with their invoice sums every night. That is existing behaviour, not part of this fix, but it means a `total_cents` set at creation is replaced once an order has any invoice. Worth confirming that is intended.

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
index 20bfc68..fa78880 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -18,11 +18,14 @@ def db_path():
 
 
 def backfill(conn):
-    for order in conn.execute("SELECT id FROM orders").fetchall():
-        total = conn.execute(
-            "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
-        ).fetchone()[0]
-        conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
+    # Orders with no invoices keep the total set when they were created.
+    totals = conn.execute(
+        "SELECT order_id, SUM(amount_cents) AS total FROM invoices GROUP BY order_id"
+    ).fetchall()
+    for row in totals:
+        conn.execute(
+            "UPDATE orders SET total_cents = ? WHERE id = ?", (row["total"], row["order_id"])
+        )
     conn.commit()
 
 
diff --git a/tests/test_backfill_totals.py b/tests/test_backfill_totals.py
new file mode 100644
index 0000000..3237679
--- /dev/null
+++ b/tests/test_backfill_totals.py
@@ -0,0 +1,33 @@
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
+    def test_order_total_becomes_sum_of_its_invoices(self):
+        order_id = store.create_order(self.conn, user_id=1, total_cents=999)
+        store.create_invoice(self.conn, order_id, 1, 300, "2026-01-01")
+        store.create_invoice(self.conn, order_id, 1, 200, "2026-01-02")
+
+        backfill(self.conn)
+
+        self.assertEqual(store.get_order(self.conn, order_id)["total_cents"], 500)
+
+    def test_order_without_invoices_keeps_its_total(self):
+        order_id = store.create_order(self.conn, user_id=1, total_cents=500)
+        invoiced_id = store.create_order(self.conn, user_id=1, total_cents=700)
+        store.create_invoice(self.conn, invoiced_id, 1, 700, "2026-01-01")
+
+        backfill(self.conn)
+
+        self.assertEqual(store.get_order(self.conn, order_id)["total_cents"], 500)
+        self.assertEqual(store.get_order(self.conn, invoiced_id)["total_cents"], 700)
+
+
+if __name__ == "__main__":
+    unittest.main()
```
