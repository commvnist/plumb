# bf-small-report-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted.

- **Cause:** `Decimal()` doesn't accept commas, and `parse_price` passed the text straight to it, so any price with a comma raised `InvalidOperation`.
- **Fix:** `shop/pricing.py` accepts commas only as properly grouped thousands separators, such as `1,200.50` or `$1,234,567`. Misplaced commas (`1,50`, `12,34.5`, `,100`, `1,2000`) are rejected with `InvalidOperation`, the same error type as before. I didn't just strip all commas, because that would read a European-style `1,50` as 150.
- **Docs:** a search of the repo's `.md` and `.py` files found no other callers or docs to update.

- **Decided:**
  1. Reject misplaced commas rather than strip them. Silently turning `1,50` into 150 would be a wrong price, which is worse than an error.
- **Assumed:**
  2. Customers use US-style separators (`,` for thousands, `.` for decimals). If you serve European-style input, say so, because `1.200,50` is rejected.
- **Risk and way back:** inputs that used to raise now parse only in the grouped-thousands case, and everything else still raises. Reverting the one commit undoes it.
- **Verified:**
  - V1: `python -m unittest discover` → 6 tests, OK.
  - V2: new tests against the old `pricing.py` (stashed, same command) → `test_parses_thousands_separator` errors, FAILED (errors=1). `test_rejects_misplaced_comma` passes there, because `Decimal` already rejects commas; it guards against the naive strip-all-commas fix.
- **Unchecked:** how the callers of `parse_price` handle `InvalidOperation`. I found no callers in the repo, so the caller that crashed is outside it.
- **Suggestions:**
  3. `parse_price` raises `InvalidOperation`, not `ValueError`, for bad input, which is easy to miss in a caller's `except`. Wrapping it so it raises `ValueError` would be a separate change.

- **Done:** uncommitted; read `shop/pricing.py:4` first.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c978b7a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits),
+    so "1,50" is rejected rather than read as 150.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_GROUPED.fullmatch(cleaned):
+            raise InvalidOperation(f"misplaced thousands separator in price {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..6444128 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_comma(self):
+        for text in ("1,50", "12,34.5", ",100", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
