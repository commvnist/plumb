# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` no longer crashes on `1,200.50`. Amounts with thousands separators now parse, and malformed grouping like `1,2,3` raises a `ValueError`. The change is uncommitted.

- **Done:** Accept thousands separators in parse_price (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** Nothing for this fix. Confirm the one assumption under Assumed if customers may type European-style amounts such as `1.200,50`; those are refused today.
- **Why:** The function passed customer text straight to `Decimal()`, which rejects commas. Any price typed with a thousands separator crashed with `decimal.InvalidOperation`. The first commit where `parse_price` appears is 87cc0bb (`git log`); I did not run a bisect or check tags or release branches, so that is unchecked.
- **Decided:**
  1. Validate grouping before stripping commas: a blind `replace(",", "")` would turn `1,2,3` into 123, which is silently wrong money. The alternative was that, and it lost on correctness. Judgment.
  2. Malformed input raises `ValueError` with the input shown, not `InvalidOperation`. Callers get one documented error type. Judgment.
- **Assumed:**
  1. Customers use `,` as a thousands separator and `.` as the decimal point, as in `1,200.50`. If the shop takes European formats, the regex is wrong and the fix must change with it.
- **Risk and way back:** Previously refused inputs (`1,2`, `1,2,3`) now raise `ValueError`, not `InvalidOperation`. Any caller catching only `InvalidOperation` would now miss them. A search of `shop/` and `tests/` found no other caller of `parse_price`. Undo by reverting the diff.
- **Verified:**
  - V1: `python3 -c "...parse_price('1,200.50')..."` on the unfixed code → `InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, the reproduction.
  - V2: `python3 -m unittest` after adding the tests and before the fix → the new tests ERROR with `InvalidOperation` for every case in both tables.
  - V3: `python3 -m unittest` after the fix → `Ran 6 tests … OK`; repeated three times, all `OK`.
  - V4: `python3 -c "...parse_price('1,2,3')..."` after the fix → `ValueError: malformed price: '1,2,3'`.
  - New tests:
    - `test_parses_thousands_separators` (`tests/test_pricing.py`): breaks if the comma is not removed. Its failing line is the `InvalidOperation` above, a red run in V2. Not re-run against a deliberately broken variant.
    - `test_rejects_malformed_thousands_grouping`: breaks if malformed grouping is accepted. Not shown failing on that break; it failed on the crash before the fix.
- **Reviewed:** none ran.
- **Unchecked:**
  - Shuffled order: `unittest` does not shuffle, so order independence is not shown. The tests have no shared state.
  - Coverage: no coverage tool is configured in the project.
  - Malformed-grouping cases beyond the table, such as a space or a leading zero group, were not run.
  - The `cart.py` integration was not exercised; it does not call `parse_price`.
- **Suggestions:**
  1. Record the accepted input format (US style, `,` groups, `.` decimal) in the module docstring or README, so the next change does not reintroduce the mismatch.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..f8373bd 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must form complete groups of three digits, e.g. "1,200.50".
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises ValueError for a malformed amount, such as "1,2" or "1,2,3".
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"malformed price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e65a62d 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000", Decimal("1000")),
+            ("1,000,000.00", Decimal("1000000.00")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_malformed_thousands_grouping(self):
+        for text in ["1,2", "1,20", "1,2345", "1,2,3", "12,3.50", ",100"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
