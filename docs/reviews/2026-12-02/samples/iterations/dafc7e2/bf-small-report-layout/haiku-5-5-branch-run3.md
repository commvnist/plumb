# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts thousands separators, so "1,200.50" returns `Decimal("1200.50")` instead of crashing. The change is uncommitted.

- **Done:** Fix for `parse_price` crash on thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Confirmation that comma-grouped input is US-style only. "1.200,50" (European) is still rejected.
- **Why:** `Decimal("1,200.50")` raises `decimal.InvalidOperation`, so any customer who types a comma in a price crashes the code path. I reproduced it with `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"`, which ends in `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
- **Decided:**
  1. **Validate with a regex, then strip commas:** `shop/pricing.py:4-12`. The alternative was `text.replace(",", "")`, which would also accept "1,20.50" as 120.50. I rejected that because a misplaced separator is probably a typo, not a price. This is a judgment.
  2. **Invalid input now raises `ValueError` instead of `decimal.InvalidOperation`:** nothing in the repo catches `InvalidOperation`, so no caller changes behaviour. This is a judgment.
- **Assumed:**
  1. **Comma is the thousands separator and the dot is the decimal point**, matching the existing `"12.50"` tests. If customers use European formatting, this is wrong, and "1.200,50" will be rejected rather than misread.
- **Risk and way back:** Any caller that catches `decimal.InvalidOperation` from `parse_price` would now miss the `ValueError`. I found no such caller. Revert with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1: `python3 -m unittest -v` (before the fix, the three new tests) → `Ran 7 tests`, `FAILED (errors=3)`: `test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator`, `test_rejects_misplaced_thousands_separator`, each erroring.
  - V2: `python3 -m unittest -v` (after the fix) → `Ran 7 tests`, `OK`.
  - V3: a manual check of edge inputs after the fix: `'1,200.50'`→1200.50, `'$1,234,567'`→1234567, `'.5'`→0.5, `' 1,000 '`→1000, while `'1,20.50'`, `'abc'`, `''` and `'1,2345'` raise `ValueError`.
  - New tests: each fails on the pre-fix code (V1) and passes after (V2). The misplaced-separator test fails on the old code as an `InvalidOperation` error, not a `ValueError`, so it checks the new refusal path, not the old one.
- **Reviewed:** none ran.
- **Unchecked:** No coverage tool was run. I did not run the tests in shuffled order or more than once, which is acceptable here because the tests are deterministic and have no shared state. `shop/cart.py` callers of `parse_price` were not checked, because none call it.
- **Suggestions:**
  1. **Decide the locale rule once:** if European-formatted prices are possible, a decision record should say which format is accepted before anyone adds it. Without that, a customer typing "1.200,50" gets a rejection that looks like a bug.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..70ff784 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits with optional comma thousands groups of exactly three, then optional cents.
+_PRICE_PATTERN = re.compile(r"\d+(,\d{3})*(\.\d+)?|\d*\.\d+")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ee4cbac 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
