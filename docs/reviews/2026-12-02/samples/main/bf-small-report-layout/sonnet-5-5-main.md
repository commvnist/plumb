# bf-small-report-layout: main, claude-sonnet-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** Uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation`, and `parse_price` passed the typed text straight to `Decimal` with only `$` and whitespace stripped. I reproduced the crash before the fix.
- **Decided:**
  1. Commas are removed only when they form valid thousands grouping (`1,200.50`, `$1,000,000`). The alternative was stripping every comma, which would turn a European-style `1,50` into 150 with no error, a silent price error. Inputs like `1,50` still raise `InvalidOperation`, as before.
  2. The malformed-comma test lists three inputs (`1,50`, `12,34.5`, `,100`). They fail the grouping pattern, so none can be read as a different price.
- **Risk and way back:** Customers who type `1,50` still get a crash, not a wrong price. Revert the single change to undo it.
- **Verified:**
  - `python3 -m unittest` → 6 tests OK, with the fix.
  - Same command with `shop/pricing.py` stashed (fix removed) → `test_parses_thousands_separator` errors, which is the original crash. That is the break the new test was seen red on.
  - `test_rejects_comma_that_is_not_thousands_separator` passes before and after the fix, so it only guards against a later over-permissive change. I did not see it fail.
- **Unchecked:** The callers of `parse_price` outside this repo, and how the UI reports an `InvalidOperation` for inputs like `1,50`.
- **Suggestions:**
  1. Catch `InvalidOperation` where customer input enters and show a "enter a price like 12.50" message. This prevents a crash on `1,50`, `abc` or an empty field. I did not change it because I don't know where that boundary is.
  2. `shop/__pycache__/` and `tests/__pycache__/` are untracked. Add a `.gitignore` for them so they stay out of commits.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..0e0692c 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas count only as thousands separators ("1,200.50"); anything else with a
+# comma, such as "1,50", is left for Decimal to reject rather than misread as 150.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5748e83 100644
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
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_comma_that_is_not_thousands_separator(self):
+        for text in ("1,50", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
