# bf-small-report-layout claude-sonnet-5-5

## Reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted.

The function passed the string straight to `Decimal`, which rejects commas and raised `InvalidOperation`. It now strips commas first, in `shop/pricing.py:6`.

- **Done:** uncommitted change to `shop/pricing.py:6`, with a new test in `tests/test_pricing.py:14`. Nothing was done beyond the working tree.
- **Why:** customers who typed a thousands separator hit the crash. The cause is that `Decimal("1,200.50")` is invalid, and V1 shows it. The parsing line dates from 4423beb, the first commit that touches it. I did not check which tags or remote branches contain it. The repo has no tags, and I did not run `git branch -r --contains`.
- **Decided:**
  1. Commas are stripped anywhere in the string, not only in valid thousands positions. This is the smallest change, and `"1,2,3"` now parses as 123. The alternative was a regex that enforces groups of three digits, which I judged more than the report needed.
- **Assumed:**
  1. Comma means thousands separator. Customers typing European-style decimals such as `"12,50"` would now get 1250 instead of an error. If that locale matters, this needs a different design.
- **Risk and way back:** inputs that used to raise an error and now parse, such as `"1,2,3"` or `"12,50"`, are the only behaviour change (inferred from the code, not run). `git revert` of the change undoes it.
- **Verified:**
  - V1: `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, run before the fix.
  - V2: `python3 -m unittest` before the fix, with the new test added → `Ran 5 tests`, `FAILED (errors=1)`.
  - V3: `python3 -m unittest` after the fix → `Ran 5 tests`, `OK`.
  - The new test `test_parses_thousands_separator` covers `"1,200.50"` and `"$1,200,000"`. With commas left in, it fails with `InvalidOperation` (V2).
- **Reviewed:** none ran.
- **Unchecked:** I did not check who calls `parse_price` outside this repo, or whether the crash came from this function or from a caller that passes the raw text. I did not look for previously stored bad data. The only callers in the repo are the tests.
- **Suggestions:**
  1. Reject malformed input such as `"1,2,3"` or `"12,50"` with a clear `ValueError`. That would stop it parsing into a wrong amount.
  2. Add `__pycache__/` to `.gitignore`, since the repo has none and test runs leave untracked directories.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..40ad6d7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -2,8 +2,8 @@ from decimal import Decimal, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
+    cleaned = text.strip().lstrip("$").replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..f4df485 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,10 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


