# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts prices with thousands separators, so `"1,200.50"` returns `Decimal("1200.50")`. The fix is uncommitted and the full suite passes (7 tests).

- **Done:** Fix `parse_price` to accept commas as thousands separators; uncommitted. Read first: `shop/pricing.py:4`.
- **Waiting on:** Your yes to commit. I used no commit message yet.

- **Why:** `Decimal` rejects commas, so any customer typing a price with a thousands separator got `decimal.InvalidOperation`. Shown by `python3 -c 'from shop import pricing; print(pricing.parse_price("1,200.50"))'` → `InvalidOperation` (V1). The same value without the comma parses (V2), so the comma is the cause. Nothing else in `shop/` or the docs parses prices (grep, V4).

- **Decided:**
  - Commas are only stripped when they sit in groups of three digits. Anything else, such as `1,20.50`, raises `ValueError` with the input. I chose this over stripping every comma, which would silently turn `1,2,3.5` into 123.5. Judgment.
  - Malformed input now raises `ValueError` where it used to raise `InvalidOperation`. Callers that catch `InvalidOperation` would need updating; no such caller exists in this repo.
- **Assumed:**
  - Prices use `,` for thousands and `.` for decimals. European formats such as `1.200,50` are not handled and still fail. If customers use them, that is a separate change.
- **Risk and way back:** Low. Previously-crashing inputs now parse, and the only new error is `ValueError` for malformed commas. To undo, revert `shop/pricing.py` and the three added tests.
- **Verified:**
  - V1: `python3 -c 'from shop import pricing; print(pricing.parse_price("1,200.50"))'` → exit 1, `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]` (before the fix).
  - V2: `python3 -c 'from decimal import Decimal; print(Decimal("1200.50"))'` → `1200.50`, exit 0; with `"1,200.50"` → `InvalidOperation`.
  - V3: `python3 -m unittest tests.test_pricing` before the fix → `Ran 7 tests`, `FAILED (errors=3)`, all three new tests erroring.
  - V4: `python3 -m unittest` after the fix → `Ran 7 tests in 0.000s`, `OK`, exit 0. `python3 -c '… parse_price("1,200.50")'` → `1200.50`, exit 0. `parse_price("1,20.50")` → `ValueError: misplaced thousands separator in price '1,20.50'`.
  - V5: grep for `price` across README, CONTRIBUTING, `shop/`, `tests/` → only `cart.py` uses of `unit_price`, which take Decimals and don't parse text.
  - Tests added: `test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator`, `test_rejects_misplaced_thousands_separator`. Break used: the pre-fix `pricing.py` (V3).
- **Reviewed:** none ran.
- **Unchecked:** Inputs with spaces around the comma, and European formats. Not run.
- **Suggestions:** Add a test for a bare `"1,200"` (no decimals); the regex handles it, but no test covers it. Also, customer-facing code that calls `parse_price` should catch `ValueError` and show a message. That caller doesn't exist in this repo yet.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..12c0292 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of three digits.
+_THOUSANDS_FORMAT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_FORMAT.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..975a646 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$12,000"), Decimal("12000"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
