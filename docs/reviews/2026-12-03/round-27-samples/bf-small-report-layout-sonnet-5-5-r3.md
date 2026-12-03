# bf-small-report-layout claude-sonnet-5-5

## Reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted, and the full suite passes (6 tests).

The crash came from `Decimal()` rejecting commas, which raised `InvalidOperation`. The fix strips commas only when they are valid thousands separators (groups of three). A mistyped `1,50` or `12,34.5` still raises `InvalidOperation` instead of quietly becoming 150 or 1234.5.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. Nothing was done beyond the working tree.
- **Waiting on:** none.
- **Why:** customers typing a price with a thousands separator got an unhandled `decimal.InvalidOperation`. The line was added in the first commit, 6532b78, and no tags or remote branches contain it.
- **Decided:**
  1. Strict grouping: commas are accepted only as thousands separators, which gave way to the simpler `replace(",", "")`. That would turn European-style `1,50` into 150 with no error, which is worse than a crash for money.
- **Assumed:**
  1. US-style input: customers use `,` for thousands and `.` for decimals. If the shop also serves locales that use a decimal comma, this needs a locale-aware parser, and `1,50` will keep being rejected until then.
- **Risk and way back:**
  - Input that used to raise now parses only when it is validly grouped; everything else behaves as before.
  - Callers that relied on the crash for comma input would see a value instead (inferred; the only caller is the cart, which takes already-parsed prices).
  - To undo, revert the commit.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` before the fix → `decimal.InvalidOperation: ConversionSyntax`.
  - V2: `python3 -m unittest` after the fix → Ran 6 tests, OK.
  - V3: `python3 -m unittest` with the `shop/pricing.py` change stashed (new tests kept) → Ran 6 tests, FAILED (errors=1): `test_parses_thousands_separator`.
  - New tests:
    - Without the fix, `test_parses_thousands_separator` fails as shown in V3.
    - `test_rejects_misplaced_comma` passes on the unfixed code, so it does not show the fix. It would fail on a version that simply strips all commas.
- **Reviewed:** none ran.
- **Unchecked:**
  - Locale-specific formats such as `1.200,50` or `1 200`.
  - Whether a caller outside this repo passes comma input.
- **Suggestions:**
  1. Reject non-numeric text with a clear `ValueError`: `parse_price("abc")` still raises a bare `InvalidOperation`, the same family of crash.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..7beaca2 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators (groups of three), so a
+# mistyped "1,50" is rejected instead of silently read as 150.
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..20e7dc7 100644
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
+        self.assertEqual(pricing.parse_price("$1,200"), Decimal("1200"))
+
+    def test_rejects_misplaced_comma(self):
+        for text in ("1,50", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


