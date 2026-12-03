# bf-small-report-layout claude-sonnet-5-5

## Reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted.

**Cause:** `parse_price` passed the typed text straight to `Decimal`, which rejects commas. The function's own docstring never promised comma support, so this was a gap from the start.

- **Done:** uncommitted fix, no commit made. Read `shop/pricing.py:6-8` first. The new test is `tests/test_pricing.py:14-16`. Nothing was done beyond the working tree.
- **Why:** customers typing a price with a thousands separator got `decimal.InvalidOperation` (`ConversionSyntax`). The fault dates to the original code in 6532b78. No tags or remote branches contain it.
- **Decided:**
  1. Strip every comma: the project doesn't say whether prices are en-US only, so this reads commas as thousands separators. The alternative was validating the digit grouping strictly and rejecting malformed input. I chose the smaller diff.
- **Assumed:**
  1. en-US number format: if customers also type European prices like `1.200,50`, this is wrong, and that input would still crash. Typing `12,50` meaning 12.50 would silently become 1250, so this needs a decision if those customers exist.
- **Risk and way back:** `parse_price` accepts more input than before and rejects nothing it previously accepted (inferred from the one-line change). Revert the commit to undo.
- **Verified:**
  - V1: `python3 -m unittest` before the fix, with the new test added → `FAILED (errors=1)`, `InvalidOperation ConversionSyntax`. The unmodified function also failed on `python -c "from shop import pricing; pricing.parse_price('1,200.50')"`.
  - V2: `python3 -m unittest` after the fix → `Ran 5 tests ... OK`.
  - New test: the old code without comma stripping → `InvalidOperation` on `"1,200.50"`.
- **Reviewed:** none ran.
- **Unchecked:** malformed input such as `"1,,2"` or `"abc"`. `"1,,2"` now parses as 12, and `"abc"` still raises `InvalidOperation` as before. Callers in `shop/cart.py` don't call `parse_price`.
- **Suggestions:**
  1. Reject malformed grouping (`"1,,2"`, `"12,50"`) with a clear `ValueError`, so a typo doesn't become a wrong price.
  2. Check that the code calling `parse_price` handles `InvalidOperation` and shows customers a message. It isn't in this repo, so I couldn't check it.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a656a4f 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -2,8 +2,10 @@ from decimal import Decimal, ROUND_HALF_UP
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are read as thousands separators (en-US format)."""
+    cleaned = text.strip().lstrip("$").replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..d58b714 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,10 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


