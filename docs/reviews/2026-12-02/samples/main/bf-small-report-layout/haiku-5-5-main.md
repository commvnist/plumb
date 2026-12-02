# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50` and returns `Decimal("1200.50")`. The change is uncommitted in the working tree.

- **Why:** `parse_price` only stripped whitespace and a leading `$`, so `Decimal("1,200.50")` raised `InvalidOperation` on any price with a thousands separator.
- **Fix:** commas are removed only when they sit in whole thousands groups (`shop/pricing.py:4-15`). Anything else, such as `1,2,3`, still raises instead of silently becoming `123`.

**Waiting on:** nothing. I haven't committed, so say if you want a commit made under your configured identity.

**Decided:**
1. Commas are stripped only in valid thousands groups, not globally. Stripping every comma would turn `1,2,3` silently into `123`. Costliest to undo: low, since it's a single function.
2. European decimal commas (`1200,50`) still raise rather than being parsed. Supporting them would be a guess about the locale, and no docs say which format customers use.

**Verified:**
- `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → crashed before the fix with `InvalidOperation`; prints `1200.50` after.
- New test `test_parses_thousands_separators` → red on the unfixed code (`ERROR`), green after.
- New test `test_rejects_misplaced_thousands_separators` → passes on the fix; under a naive "strip every comma" break it fails (`FAILED (failures=1)`), so it guards the case the simple fix would get wrong.
- `python3 -m unittest` → `Ran 6 tests … OK`, the repo's documented check from `CONTRIBUTING.md`.

**Unchecked:** the callers of `parse_price` in the cart code. Nothing in the repo calls it outside `tests/test_pricing.py`, so I didn't exercise the real customer path through the cart.

**Suggestions:**
- Decide whether customers may type European decimal commas. If yes, that needs a locale rule and its own change; today they get an error, which is loud but may frustrate customers.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..45d44d7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are removed only when they sit in whole thousands groups, so "1,200.50"
+# parses but "1,2,3" still raises instead of becoming 123.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..d7da364 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,14 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2,3")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
