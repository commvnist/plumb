# bf-small-report-layout claude-haiku-5-5

## Reply

`parse_price` now accepts thousands separators, so `1,200.50` returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted in the working tree, and the suite passes (6 tests).

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:4` first. Nothing was committed, pushed or run outside the working tree. `__pycache__/` directories were created by the test runs and are untracked.
- **Waiting on:** 1. Commit: the change is ready for plumb-ship to commit once you say so. Yes needed: the commit message and the subject line.
- **Why:** customers typing a thousands-separated price hit `decimal.InvalidOperation`. Reproduced with `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
- **Decided:**
  1. Grouping is validated by regex: commas are removed only when they form groups of three (`1,234,567`, `$12,000`). A plain Decimal parse would have accepted `1,2000` as 12000 or misread other mis-grouped input, so I rejected it. Judgement.
  2. Unparseable text now raises `ValueError` naming the input, instead of `decimal.InvalidOperation`. Nothing in the repo catches `InvalidOperation`, and `cart.py` doesn't call `parse_price`, so no caller changes. Judgement.
- **Assumed:**
  1. Customers only type comma grouping in thousands, with `.` as the decimal point. Support for `1.200,50` or `$ 1,200.50` (space after `$`) is not added. If wrong, those inputs now get a `ValueError` rather than a parsed price.
- **Risk and way back:** a caller that catches `decimal.InvalidOperation` from `parse_price` would no longer catch the error. Inferred: none exists in this repo. Undo: revert the two files.
- **Verified:**
  - V1: `python3 -m unittest -v` → before the fix, the two new tests error on each input; after the fix, `Ran 6 tests … OK`.
  - V2: `python3 -m unittest` → `Ran 6 tests in 0.000s`, `OK`.
  - V3: the naive wrong version (strip every comma, no grouping check), run in a scratch copy → `FAILED (failures=4)` on `1,2000`, `1,20`, `,100`, `1,,000`.
  - New tests and their wrong versions: `test_parses_thousands_separators`, fails on the original code (`1,200.50` → `InvalidOperation`). `test_rejects_misgrouped_or_malformed_price`, fails on the naive comma-stripping version (`1,2000` → parsed as 12000).
- **Reviewed:** none ran. This was a small change; I did not send it to plumb-reviewer.
- **Unchecked:** nothing outside `shop/pricing.py` was exercised. No coverage tool was run. No `plumb agents:` line was found, so no agents were used.
- **Suggestions:**
  1. Still accepted by `Decimal`: `NaN`, `Infinity`, `1e5`, and `-5`. A customer typing `NaN` would get a NaN price. Prevents silent bad totals. Not changed here because it's outside the reported crash.
  2. `README.md` does not document accepted price formats. Worth a line once you decide the supported formats.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..d56e3d8 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,22 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+# Thousands separators must sit in groups of three; "1,2000" is not a price.
+_GROUPED_PRICE = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError, naming the input, when the text is not a price.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if _GROUPED_PRICE.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
+    try:
+        return Decimal(cleaned)
+    except InvalidOperation:
+        raise ValueError(f"not a price: {text!r}") from None
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..2122da3 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,234,567": Decimal("1234567"),
+            "$12,000": Decimal("12000"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misgrouped_or_malformed_price(self):
+        for text in ["1,2000", "1,20", ",100", "1,,000", "abc", ""]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


