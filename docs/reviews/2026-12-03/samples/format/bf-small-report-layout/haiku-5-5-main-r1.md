# bf-small-report-layout: main, claude-haiku-5-5

- Plugin: plumb at `92335f0` (main)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 92335f0>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")`. The fix is uncommitted in the working tree.

- **Done:** Fix `parse_price` to accept thousands separators, uncommitted. Commit subject suggestion: "Accept thousands separators in parse_price". Read first: `shop/pricing.py:4`.
- **Why:** Customers typing `1,200.50` crashed the checkout path. `parse_price` only stripped `$`, so `Decimal("1,200.50")` raised `decimal.InvalidOperation`.
- **Decided:**
  1. Refuse malformed grouping with `ValueError`, rather than stripping every comma. Stripping every comma would read `1,20,0.5` as 1205 with no error, a wrong money value. The strongest alternative was the simpler unconditional strip, which the mutation run below showed to fail the refusal tests. This is a judgment call.
  2. Malformed input now raises `ValueError` instead of `decimal.InvalidOperation` (only when a comma is present). Callers that catch `InvalidOperation` for bad input would need updating; I found no such caller in `shop/` or `tests/`.
- **Assumed:**
  1. Grouping is standard US-style (groups of three digits, `.` as decimal point). Nothing in the repo says otherwise. If the shop uses European formats, this is wrong.
- **Risk and way back:** Inputs with commas that previously crashed now succeed, and malformed ones now raise `ValueError`. Revert `shop/pricing.py` and `tests/test_pricing.py` to undo.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; print(repr(pricing.parse_price('1,200.50')))"` → before the fix: `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V2: `python3 -m unittest -v` (before the fix, with new tests only) → `ERROR` on all 7 new subtests with `InvalidOperation`; `Ran 6 tests … FAILED (errors=7)`.
  - V3: `python3 -m unittest -v` (after the fix) → `Ran 6 tests … OK`, including `test_parses_thousands_separators` and `test_rejects_misplaced_thousands_separators`.
  - V4: `python3 -m unittest` (after the fix, second run) → `Ran 6 tests … OK`.
  - V5: `python3 -c "... parse_price('1,200.50'), parse_price('$1,000,000') ... parse_price('1,20,0.5')"` → `1200.50 1000000`, then `ValueError: malformed price: '1,20,0.5'`.
  - V6 (mutation, scratch copy outside the repo, deleted after): unconditional comma stripping in place of the grouping check → `FAILED (failures=4)`, all in `test_rejects_misplaced_thousands_separators`. The refusal test catches the naive fix.
  - New tests: `test_parses_thousands_separators` and `test_rejects_misplaced_thousands_separators` in `tests/test_pricing.py`. Break: the original `pricing.py` (V2).
- **Reviewed:** none ran.
- **Unchecked:** no coverage tool was run on the changed lines. Tests were not run in shuffled order or in parallel (`unittest` has no shuffle flag here). The `$`-with-space case (`"$ 1,200"`) is untested and still fails. The existing `lstrip("$")` behavior is unchanged.
- **Suggestions:**
  1. Malformed non-comma input like `"abc"` still raises `decimal.InvalidOperation`, not a `ValueError`. Callers get inconsistent error types. Mapping all parse failures to one `ValueError` would prevent this. I did not change it because it's outside this bug.
  2. Confirm the currency format with the shop owner (see Assumed 1).

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..09d4968 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in standard groups of three digits;
+# "1,20,0.5" is refused rather than read as 1205.
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"malformed price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..d969ee7 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+            ("999", Decimal("999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20,0.5", "1,2000", ",500", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
