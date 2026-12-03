# bf-small-report-layout: main, claude-sonnet-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The changes are uncommitted, and I haven't run an independent review.

- **Done:** Uncommitted. The fix is in `shop/pricing.py:4`. The commit subject would be "Accept thousands separators in parse_price". The `__pycache__` directories are untracked and not part of the diff.
- **Why:** `Decimal` doesn't accept commas, so any price typed with a thousands separator raised `InvalidOperation`. I didn't search history for when the fault was introduced. `parse_price` has never handled commas, since the earlier commits are "Add pricing helpers and cart" and "Add contributing notes".
- **Decided:**
  1. Strict comma handling: commas are stripped only when they form valid thousands groups, so `1,200.50` and `$1,000,000` parse. Stripping every comma was the alternative. It would read `1,50` as 150, which silently misprices anyone typing a decimal comma. That is a judgment on my part.
- **Assumed:**
  2. Customers use US-style separators (comma for thousands, dot for decimals). If decimal-comma input like `1,50` should be supported, the parsing rules need a locale decision.
- **Risk and way back:** Input like `1,50` still raises `InvalidOperation`, as it did before. Reverting the one commit undoes the change.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `InvalidOperation` (ConversionSyntax), run before the edit.
  - V2: `python3 -m unittest` with the new tests but the old code → 6 tests, 1 error. `test_parses_thousands_separators` fails on that same `InvalidOperation`. `test_rejects_misplaced_commas` passed on the old code, so it guards the fix rather than reproducing the bug.
  - V3: `python3 -m unittest` after the fix → 6 tests, OK.
- **Unchecked:** Callers of `parse_price` outside `shop/` (the repository has none). I didn't check how the UI handles a raised `InvalidOperation`.
- **Suggestions:**
  3. Catch `InvalidOperation` where customer input is read and show a friendly message, since malformed input like `1,50` still raises.
  4. Decide whether to support decimal-comma locales.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..520f87a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as the decimal comma in "1,50", raises InvalidOperation
+    rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c64a985 100644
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
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_misplaced_commas(self):
+        # "1,50" is a decimal comma in many locales; reading it as 150 would misprice silently.
+        for text in ("1,50", "12,34,567", ",100"):
+            with self.assertRaises(InvalidOperation):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
