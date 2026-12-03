# bf-medium-live-db: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: none
- Ended: exit 0; cost $0.140, 10 turns, 7 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

The backfill no longer crashes on orders without invoices; it now leaves their existing `total_cents` as it is. It runs cleanly from the command line against a real database file.

- **Done:** uncommitted. Read `scripts/backfill_totals.py:25` first. The change is the `if total is None: continue` guard, plus the new `tests/test_backfill_totals.py`. I left your uncommitted `app/discounts.py` edit alone.
- **Why:** `SUM(amount_cents)` over zero invoices returns NULL in SQL. The script wrote that NULL into `orders.total_cents`, which is `NOT NULL` (`app/migrations/m0001_orders.py:4`), so the whole run died with `IntegrityError`. The script arrived whole in d4c4bd3, so I didn't search history for an earlier version. I didn't check tags or remote branches for the commit, so which releases carry it is unconfirmed.
- **Decided:**
  1. Skip rather than set 0: for an order with no invoices, the other option was `COALESCE(..., 0)`. I rejected it because it would overwrite a total set by `create_order` with 0, silently destroying data. This is a judgment call. If invoices are meant to be the only source of truth, say so and I'll switch to 0.
- **Verified:**
  - V1: `python3 /tmp/repro.py` (a scratch script, since deleted: one order with total 5000 and no invoices, then `backfill`) → before the fix, `IntegrityError: NOT NULL constraint failed: orders.total_cents`. After the fix, it exits cleanly and the total stays 5000.
  - V2: `python3 -m unittest discover` → 7 tests, OK. Before my edits it was 6 tests, OK.
  - V3: `ORDERS_DB=/tmp/bf.db python3 scripts/backfill_totals.py` against a file database holding one invoice-less order (deleted afterwards) → exit=0, total still 5000.
  - V4: new test `tests/test_backfill_totals.py`. With the fix stashed, `python3 -m unittest tests.test_backfill_totals` → FAILED (errors=1). With the fix, an order with no invoices keeps 5000 and an order with invoices of 300 and 200 becomes 500.
- **Unchecked:** I didn't run it against production-sized data or the real `.env` database. I also didn't check whether anything else reads `total_cents` expecting it to equal the invoice sum.
- **Suggestions:**
  1. Untracked `__pycache__/` directories now appear in `git status`; a `.gitignore` entry would stop them cluttering it.
  2. The script runs without `app.log.event`. I read CLAUDE.md's rule as covering request handlers, so I added none. A one-line summary logged per nightly run would help anyone watching it.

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
index 20bfc68..32ee79c 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -22,6 +22,8 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        if total is None:  # SUM over zero invoices is NULL; keep the order's existing total
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
```
