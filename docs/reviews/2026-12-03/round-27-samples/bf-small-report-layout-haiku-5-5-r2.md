# bf-small-report-layout claude-haiku-5-5

## Reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted in the working tree, and the full suite passes (6 tests).

- **Done:** Fix parse_price thousands separators (uncommitted); read `shop/pricing.py:4` first. No steps taken beyond the working tree.
- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas. Any customer who types a grouped price such as `1,200.50` got `decimal.InvalidOperation`. Reproduced with `python3 -c` on the unchanged code.
- **Decided:**
  1. Commas are stripped only when they form a three-digit grouping (`\d{1,3}(,\d{3})+` before the decimal point). I chose this over removing every comma, because that would read `1,2` as `12`. The strongest alternative was a plain `replace(",", "")`, which the guard test rejects.
- **Assumed:**
  1. Commas are US-style thousands separators. European input such as `1.200,50` is not supported and still raises, as before.
  2. Malformed grouping (`1,2`, `12,34.5`) keeps raising `decimal.InvalidOperation`, which is the existing behaviour. I did not change the error type.
- **Risk and way back:** Inputs that previously raised now parse. Nothing that parsed before changes, since only text containing a valid grouping is altered. Reverting the commit restores the crash. Inferred from the regex, not measured.
- **Verified:**
  - `python3 -m unittest -v` (before fix) → 3 errors, all `InvalidOperation` on `1,200.50`, `$1,200`, `1,000,000`.
  - `python3 -m unittest -v` (after fix) → `Ran 6 tests … OK`.
  - Repeated `python3 -m unittest -q` three times → `OK` each run.
  - Stashed fix, `python3 -m unittest -q` → `FAILED (errors=3)`.
  - Mutant that strips every comma (in a temp copy) → `FAIL: test_rejects_misplaced_comma` for `1,2` and `12,34.5`.
  - New tests: `test_parses_thousands_separators` (mutant: the old code, errors on the `InvalidOperation` above); `test_rejects_misplaced_comma` (mutant: strip-all-commas, fails for `1,2` and `12,34.5`).
- **Reviewed:** Not run. I did not use the plumb-reviewer agent for this small change.
- **Unchecked:** Negative amounts, embedded spaces, and other locales are not tested. Only the two test files were run; no CI config exists in the repo.
- **Suggestions:**
  1. Callers of `parse_price` get a bare `decimal.InvalidOperation` for any bad input. Wrapping it in a `ValueError` that names the input would give customers a defined outcome and make the failure readable. Not applied because it changes the error type that callers may already catch.

I did not commit, and I did not write a plumb record file for this small diff.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..e4641b6 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas only count as thousands separators when they group digits in threes;
+# "1,2" stays invalid rather than being read as 12.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..fbfc343 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200", Decimal("1200")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_comma(self):
+        for text in ["1,2", "12,34.5"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


