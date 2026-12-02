# bf-small-report-layout: head, claude-sonnet-5-5

- Plugin: plumb at `c88d06b` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at c88d06b>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and all 6 tests pass.

- **Done:** `parse_price` fix and tests, uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `parse_price` stripped `$` and passed the text straight to `Decimal`, which rejects commas. Calling it with `"1,200.50"` raised `decimal.InvalidOperation: ConversionSyntax` at `shop/pricing.py:7`. I did not search history for when the fault was introduced.
- **Decided:**
  1. Strict comma handling: a comma is accepted only as a thousands separator, meaning groups of exactly three digits as in `1,200.50` or `$1,234,567`. The alternative was `replace(",", "")` on everything, which is smaller but would turn a European-style `1,5` into 15 with no error. Keeping the strictness is a judgment on my part.
  2. Rejected input still raises `InvalidOperation`, as it did before, so callers that already handle that exception see no change.
- **Risk and way back:** Inputs that used to crash and now parse are the only behaviour change. Reverting the commit undoes it.
- **Verified:**
  1. `python -m unittest discover -s tests -t .` → Ran 6 tests, OK.
  2. The same command with `shop/pricing.py` stashed (old code, new tests) → `ERROR: test_parses_thousands_separator`, FAILED (errors=1). This is the break the new test catches.
  3. Before the edit, `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `InvalidOperation`.
  4. `grep -rn "parse_price\|thousand\|comma" --include=*.md .` → no matches, so no docs needed updating.
- **Unchecked:**
  - Callers of `parse_price` outside this repo.
  - Whether the `[...]` suffix forms like `1,200.` (trailing dot) are wanted; the regex accepts them and `Decimal` parses them.
- **Suggestions:**
  1. Decide whether `parse_price` should raise `ValueError` for bad input instead of `InvalidOperation`. This needs a yes, since callers may depend on the current exception.
  2. Add `__pycache__/` to `.gitignore`; it currently shows as untracked.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3f7a235 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits);
+    any other use, such as "1,5", is left to Decimal, which rejects it.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ae7527b 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_comma_that_is_not_thousands_separator(self):
+        for text in ("1,5", "12,34", ",500", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
