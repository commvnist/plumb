# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. Malformed input such as `"1,20"` raises a `ValueError` that names the input. The change is uncommitted.

- **Why:** `Decimal` rejects thousands separators, and `parse_price` passed the raw text straight to it. Nothing else in the repo calls `parse_price`.
- **Decided:**
  - I accept commas only in correct three-digit groups (`shop/pricing.py:4-17`). Stripping every comma would have turned `"1,2,3"` into 123 without complaint, which is a wrong price, not a crash.
  - Malformed input raises `ValueError` rather than returning `None` or a default, so callers see the bad input.
  - Behaviour change: malformed input now raises `ValueError` where it used to raise `decimal.InvalidOperation`. Nothing in this repo catches the old type. Any caller outside the repo that does would need updating.
- **Risk and way back:** a customer typing a grouped price now gets a number, and a misplaced comma gets a clear error. To undo, revert the `shop/pricing.py` and `tests/test_pricing.py` edits.
- **Verified:**
  - Before the fix: `python3 -m unittest discover -s tests -t .` → the two new tests error with `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, 5 errors in total.
  - After the fix: same command → `Ran 6 tests … OK`.
  - Spot check: `parse_price('1,200.50')`, `parse_price(' $3 ')`, `parse_price('12.50')` → `1200.50`, `3`, `12.50`.
  - New test `test_parses_thousands_separators`: seen red on the crash above.
  - New test `test_rejects_misplaced_thousands_separators`: seen red on the same crash for `1,20`, `12,34,567`, `,100` and `1,000,`. The break it guards is a fix that strips every comma, which would accept these silently.
- **Unchecked:** no callers exist in this repo, so the end-to-end customer flow is not exercised. Non-ASCII digits and currency symbols other than `$` are not handled and were not requested.
- **Suggestions:**
  - The `$` prefix is only stripped from the start, so `"$1,200"` works but `"1,200 $"` does not. That matches the original behaviour and I left it alone.
  - `format_price` already emits plain numbers, so a round trip through `format_price` and back is not tested. Adding that would guard against a future format change that the parser can't read.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..8e5d2ac 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits with optional comma groups of three ("1,200.50"), or plain digits.
+_PRICE_PATTERN = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError, naming the input, when the text is not a price.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a valid price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c9b0d75 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,15 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20", "12,34,567", ",100", "1,000,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
