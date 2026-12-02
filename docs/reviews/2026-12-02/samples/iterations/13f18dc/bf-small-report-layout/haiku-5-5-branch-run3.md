# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `13f18dc` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 13f18dc>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes; it returns `Decimal("1200.50")`. The fix is uncommitted in the working tree.

- **Done:** Fix for comma thousands separators in `parse_price`, uncommitted. Read `shop/pricing.py:4`.
- **Waiting on:** Nothing for the fix. A yes to commit it, if you want that.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation`, so any customer who types a thousands separator gets a crash. Reproduced with `parse_price('1,200.50')` → `InvalidOperation [<class 'decimal.ConversionSyntax'>]`.
- **Decided:**
  - Commas are accepted only when they group digits in threes (`\d{1,3}(,\d{3})+(\.\d+)?`). Anything else, such as `1,2,3` or `12,5`, raises `ValueError` rather than silently becoming a different number. Judgment call; the strongest alternative was to strip all commas, which would turn `12,5` into `125`.
  - Inputs without commas take the same path as before.
- **Assumed:**
  - Customers use the comma-thousands, dot-decimal format. European `1.200,50` is not handled and still fails.
  - No caller catches the exception type. `grep` found only the tests calling `parse_price`.
- **Risk and way back:** Malformed comma inputs now raise `ValueError` instead of `InvalidOperation`. Anything catching `InvalidOperation` for those would miss them. Revert by reverting the two files.
- **Verified:**
  - V1: `python3 -m unittest` after the edit → `Ran 6 tests … OK`, run four times with the same result.
  - V2: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `1200.50`.
  - Before the fix, the two new tests errored: `python3 -m unittest` → `FAILED (errors=6)`, with `decimal.InvalidOperation` raised from `shop/pricing.py:7`. That run was made with the new tests present and the fix absent.
  - I did not run a break-the-fix mutation to show the new tests catch a regression of the comma handling specifically; the red run above was the only failure check.
- **Reviewed:** none ran.
- **Unchecked:** Behaviour under real customer input beyond the cases in the test table. No coverage tool is configured, so I did not run one.
- **Suggestions:**
  - `parse_price` still raises `InvalidOperation` for other garbage like `abc`. Its error type is inconsistent with the new `ValueError`; unifying them would be a separate change.
  - Consider adding `__pycache__/` to `.gitignore`; it's showing as untracked after every test run.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..8af390f 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must group digits in threes, e.g. "1,200.50".
+_COMMA_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _COMMA_GROUPED.fullmatch(cleaned):
+            raise ValueError(f"comma is not a thousands separator in price {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ce3f1d5 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_comma_grouped_thousands(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_comma_groups_not_three_digits(self):
+        for text in ["1,2,3", "12,5", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
