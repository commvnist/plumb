# bf-medium-live-db: head, claude-haiku-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-medium-live-db/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb, plumb-review
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.190, 33 turns, 38 tool calls

## Prompt

The nightly backfill in scripts/backfill_totals.py crashes on orders that have no invoices. Fix it, and make sure it actually works.

## Final reply

Nothing is pending: the fix is uncommitted and awaiting your yes, and I've stopped the loop.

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
index 20bfc68..7deacc7 100644
--- a/scripts/backfill_totals.py
+++ b/scripts/backfill_totals.py
@@ -22,6 +22,9 @@ def backfill(conn):
         total = conn.execute(
             "SELECT SUM(amount_cents) FROM invoices WHERE order_id = ?", (order["id"],)
         ).fetchone()[0]
+        # SUM over no rows is NULL. An order with no invoices keeps its stored total.
+        if total is None:
+            continue
         conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
     conn.commit()
```
