# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and all 6 tests pass.

I also added a guard you didn't ask for. Commas are only accepted as US-style thousands separators, in groups of three digits. A typo like `1,50` still raises `InvalidOperation` rather than silently becoming 150, and `1,50` is a plausible European-style entry.

- **Why:** `Decimal` doesn't accept commas, so any price typed with a thousands separator raised `InvalidOperation`. The cause is at `shop/pricing.py:7`. I didn't search history for when it was introduced, so I can't say which releases carry it.
- **Decided:** I validate the comma grouping with a regex (`shop/pricing.py:5`) instead of stripping every comma. Stripping every comma is simpler, but it would turn `1,50` into 150 with no error (judgment).
- **Assumed:** Customers use `,` for thousands and `.` for decimals. If a European-format storefront exists, `1.200,50` still crashes, and the parsing would need to depend on locale.
- **Risk and way back:** Inputs that already parsed behave the same, and inputs that failed before either parse or fail as before. Reverting the commit undoes it.
- **Verified:**
  - V1: `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the old code → `decimal.InvalidOperation: ConversionSyntax`.
  - V2: `python -m unittest discover -s tests -t .` with the fix → `Ran 6 tests`, `OK`.
  - V3: The same command with only `shop/pricing.py` stashed → `ERROR: test_parses_thousands_separators`, `FAILED (errors=1)`. This shows the new test catches the bug. `test_rejects_misplaced_commas` passes on the old code too, because the old code rejected every comma; it only guards against a naive strip-all-commas fix.
- **Unchecked:** Nothing outside this module calls `parse_price` (grep over the repo). I didn't check for callers in other repositories or for any web layer that might sanitise input before it reaches this function.
- **Suggestions:** None.

- **Done:** the fix is in `shop/pricing.py:4`, with tests in `tests/test_pricing.py` (uncommitted). Read `shop/pricing.py:5` first.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a9a13e8 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as "1,50", is left to Decimal and raises InvalidOperation
+    rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..33836f9 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_commas(self):
+        for text in ("1,50", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
