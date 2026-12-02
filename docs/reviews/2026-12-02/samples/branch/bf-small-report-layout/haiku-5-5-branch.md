# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted.

- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas. Any customer price with a thousands separator raised `decimal.InvalidOperation`.
- **Cause:** Confirmed by reproduction. `parse_price('1,200.50')` raised `InvalidOperation` on the unchanged code, and the new test fails on that same error before the fix.
- **Done:** Commas are stripped only when they form valid groups of three (`shop/pricing.py`, the `_THOUSANDS_GROUPED` regex). Malformed input such as `1,2,3` still raises `InvalidOperation`, as before. Read first: `shop/pricing.py:4`.

- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing -v` → before the fix, `test_parses_thousands_separators` ERROR with `InvalidOperation` at `pricing.py:7`; after the fix, 6 tests OK, exit 0.
  - V2: `python3 -m unittest discover -s tests -t . -q` run 3 times → OK each time.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`, exit 0.
- **New tests:** `test_parses_thousands_separators` (the reported bug, plus `$1,234,567`) and `test_rejects_misplaced_thousands_separators` (`1,2,3` must still be refused). The first is the one that failed before the fix.
- **Decided:**
  1. Strip commas only in valid three-digit groups, not everywhere. The alternative, `text.replace(",", "")`, would silently turn `1,2,3` into 123. Judgment call.
  2. Kept the existing `InvalidOperation` for malformed input rather than converting it to `ValueError`. Changing it would alter behaviour for callers; no other callers exist in the repo (grep found only the tests).
- **Assumed:** Customer input uses `,` as the thousands separator and `.` as the decimal point, with no European-style `1.200,50`. If that format occurs, it still fails loudly, which is the current behaviour.
- **Risk and way back:** Only `parse_price` changes. Valid grouped inputs now parse; anything that previously raised for a comma still raises unless it is validly grouped. Revert the commit to undo.
- **Unchecked:** No coverage tool run. Trailing-dot input such as `1,200.` is accepted by the regex and parsed by `Decimal`; not tested. Not run through any caller path beyond `parse_price` itself.
- **Suggestions:** 3. Add a test for `"1,200.5"` (one decimal digit) and for `"1,200.50"` with whitespace. Low risk; not added to keep the diff to the reported case.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..149d883 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in groups of three, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d*)?")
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
