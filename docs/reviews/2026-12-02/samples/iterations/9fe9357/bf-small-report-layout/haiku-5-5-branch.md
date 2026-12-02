# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts "1,200.50" and returns `Decimal("1200.50")`. The fix is uncommitted in `shop/pricing.py`, with new tests in `tests/test_pricing.py`.

- **Done:** Fix uncommitted: "Accept thousands separators in parse_price". Read `shop/pricing.py:4` first.
- **Waiting on:** Your yes to commit, if you want it committed.
- **Why:** `parse_price` only stripped whitespace and a leading `$`, then passed the rest to `Decimal`. `Decimal("1,200.50")` raises `InvalidOperation`, so any customer who types a comma-grouped price gets a crash. The only callers in the repo are the tests.
- **Decided:**
  - Commas are removed only when they sit in complete groups of three (`\d{1,3}(,\d{3})+(\.\d+)?`). The strongest alternative was removing every comma, which would silently turn "1,2,3" into 123. I chose the stricter rule so malformed input still fails; this is a judgment, not a measured result.
  - A malformed price still raises `decimal.InvalidOperation`, not `ValueError`, as before. I did not change the exception type because callers may depend on it.
- **Assumed:** Customer prices use `,` as the thousands separator and `.` as the decimal point. If your locale uses the reverse (e.g. "1.200,50"), this fix is wrong for those customers. Negative amounts with commas (e.g. "-1,200") are not handled and still raise, as before.
- **Risk and way back:** Low. Inputs without commas take the same path as before. To undo, revert the two files.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` before the fix → `FAILED (errors=2)`; `test_parses_thousands_separators` and `test_parses_dollar_sign_with_thousands_separators` raise `InvalidOperation` at `shop/pricing.py:7`.
  - V2: `python3 -m unittest discover -s tests -t . -v` after the fix → `Ran 7 tests … OK`.
  - V3: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'), pricing.parse_price('\$12,345'))"` → `1200.50 12345`.
  - New tests: `test_parses_thousands_separators`, `test_parses_dollar_sign_with_thousands_separators` (both fail on the pre-fix code, shown in V1). `test_rejects_misplaced_thousands_separators` guards against the over-broad fix; it passes on both versions, so it's a guard rather than a bug test.
- **Unchecked:** Other repositories or code built from strings at run time that call `parse_price`. Not searched beyond this repo. I removed the `__pycache__` directories my runs created.
- **Suggestions:**
  - Non-numeric input (e.g. "abc") raises `decimal.InvalidOperation`, which is an `ArithmeticError` rather than a `ValueError`. Callers that catch `ValueError` for bad customer input will miss it. A single conversion to `ValueError` with the input's length, not its value, would fix that; it is a separate change.
  - Consider a test for locale-style input ("1.200,50") so the decision is recorded.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..66e09f5 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must sit in complete groups of three ("1,200.50").
+# Other comma placements are left in place so Decimal rejects them.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..9e01d72 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$12,345"), Decimal("12345"))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        with self.assertRaises(ArithmeticError):
+            pricing.parse_price("1,2,3")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
