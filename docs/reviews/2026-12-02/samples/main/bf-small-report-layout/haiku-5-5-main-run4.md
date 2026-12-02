# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `2c9ac78` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2c9ac78>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

Customers typing `1,200.50` now get `1200.50`, and the 7 tests pass. The fix is uncommitted.

- **Done:** Fixed `parse_price` for thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Your yes to commit, under the configured git identity.
- **Why:** `parse_price` passed the comma straight to `Decimal`, which raises `InvalidOperation`. Reproduced with `parse_price("1,200.50")` → `decimal.InvalidOperation`.
- **Decided:**
  1. Commas are accepted only in valid thousands groups (`1,200.50`, `$1,000,000`). Anything else, such as `12,50`, raises `ValueError`. Stripping all commas would have made `12,50` read as `1250`, a silent 100x error. Cost: a European-style decimal comma is rejected rather than parsed.
  2. The regex is `fullmatch` on the cleaned string, so a leading `$` is removed first and a sign is not accepted. Beat: a permissive strip-and-parse, rejected for the reason in 1.
- **Risk and way back:** Inputs that used to crash now parse; inputs with a misplaced comma now raise `ValueError` instead of `InvalidOperation`. Any caller catching `InvalidOperation` would miss the new error. I found no other callers of `parse_price` in the repo. Way back: revert the two files.
- **Verified:**
  - Before the fix: `python3 -m unittest tests.test_pricing` → 3 ERRORs on the new tests.
  - After the fix: `python3 -m unittest discover -s tests -t .` → `Ran 7 tests ... OK`.
  - `parse_price('1,200.50')` → `1200.50`; `parse_price('$1,000,000')` → `1000000`; `parse_price(' 3 ')` → `3`.
  - New tests, each seen red on the old code: `test_parses_thousands_separator` (InvalidOperation), `test_parses_dollar_sign_with_thousands_separators` (InvalidOperation), `test_rejects_comma_not_in_thousands_groups` (InvalidOperation, not ValueError).
- **Unchecked:** Nothing outside the unit tests calls `parse_price` with real input. I did not run the app or any checkout flow.
- **Suggestions:**
  1. Decide whether a decimal-comma locale should be supported. If it should, it needs its own parser, since `12,50` is currently rejected. Failure it prevents: a customer in such a locale is turned away at checkout.
  2. Non-numeric input such as `abc` still raises a raw `InvalidOperation` with no context. Wrapping it in a `ValueError` naming the input would match the project's error style. Failure it prevents: an unclear crash in the logs.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..40429fb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators, so "12,50" (a decimal
+# comma) is refused rather than read as 1250.
+_THOUSANDS_FORMAT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_FORMAT.fullmatch(cleaned):
+            raise ValueError(f"comma is not a thousands separator in price {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a58c6fb 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$1,000,000"), Decimal("1000000"))
+
+    def test_rejects_comma_not_in_thousands_groups(self):
+        # "12,50" is a decimal comma; it must not silently become 1250.
+        with self.assertRaises(ValueError):
+            pricing.parse_price("12,50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
