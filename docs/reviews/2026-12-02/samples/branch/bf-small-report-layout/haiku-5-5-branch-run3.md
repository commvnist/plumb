# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted, and the full test suite passes.

- **Done:** Fix `parse_price` to accept thousands separators (uncommitted; proposed subject: "Accept thousands separators in parse_price"). Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit, if you want that.
- **Why:** Customers typing `1,200.50` hit `decimal.InvalidOperation`. `parse_price` passed the comma straight to `Decimal`, which rejects it. No other code in the repo calls `parse_price`, so only the price entry path is affected.
- **Decided:**
  1. **Strict comma handling:** Commas are accepted only as groups of exactly three digits (`\d{1,3}(,\d{3})+`). The alternative was stripping all commas, which would quietly turn `1,20` into `120`. Judgment; the strict form was chosen because a misplaced comma likely means a typo.
  2. **Invalid comma input raises `ValueError`:** The error message gives the input value. Previously it raised `InvalidOperation`, which is an `ArithmeticError`, not a `ValueError`. This is a behaviour change for malformed input, but no caller in the repo depends on the old exception.
- **Assumed:**
  1. **No other callers:** Based on `grep parse_price` over the working tree. Code in other repositories or built at run time would not show up.
  2. **Non-comma invalid input unchanged:** Inputs like `abc` still raise `InvalidOperation`, as before. I did not change that, because the report was about commas.
- **Risk and way back:** Customers who typed a comma-formatted price used to get a crash and now get a price. Anything catching `InvalidOperation` from this function will now see `ValueError` for comma-malformed input. Revert the commit to undo.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` (before the fix) → 5 errors, all `decimal.InvalidOperation` on `1,200.50`, `$1,000,000`, `1,20`, `1,2000`, `12,34,567`.
  - V2: `python3 -m unittest discover -s tests -t . -v` (after the fix) → `Ran 6 tests … OK`.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`.
  - New tests: `test_parses_thousands_separators` and `test_rejects_misplaced_thousands_separators`. Break: the earlier red run (V1) is the break, with the fix removed.
- **Reviewed:** none ran.
- **Unchecked:**
  - No coverage tool was run, so changed branches are not measured.
  - Shuffled-order and repeated runs were not done. `unittest` in this environment does not support `--shuffle`, and the tests have no shared state.
  - No live or customer-facing path was exercised.
- **Suggestions:**
  1. **Error type for invalid price input:** Consider having all malformed input (including `abc`) raise `ValueError`, so callers need to catch one exception. Prevents callers from missing a `decimal` exception. Not applied.
  2. **Currency and locale formats:** Inputs like `1.200,50` (European style) still fail. Only raise this if customers use them. Not applied.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..d440cb5 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three digits.
+_GROUPED_DIGITS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError when a comma is not a valid thousands separator.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_DIGITS.fullmatch(cleaned):
+            raise ValueError(f"invalid price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..14dce0b 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,000,000", Decimal("1000000")),
+            ("999", Decimal("999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20", "1,2000", "12,34,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
