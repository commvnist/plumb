# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts thousands separators such as `1,200.50` and `$1,200.50`. Malformed grouping like `1,2` or `1200,50` raises a `ValueError` instead of crashing. The fix is uncommitted in the working tree.

- **Done:** Fix `parse_price` to accept commas only as thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** A yes to commit. I have not committed or pushed.
- **Why:** Customers typing `1,200.50` hit `Decimal("1,200.50")`, which raises `InvalidOperation` every time. The comma was never removed. Introduced in `58876c0` (the only commit touching `shop/pricing.py`). `git tag --contains` returned nothing; `main` is the only branch containing it.
- **Decided:**
  1. Strict grouping over lenient stripping: commas are removed only when every group after the first is exactly three digits. The alternative was to strip all commas, which would turn `1,2` into `12` silently. Judgment, since the price-entry spec isn't in the repo.
  2. Malformed grouping raises `ValueError`, not `InvalidOperation`. No caller in the repo catches either (`grep` over `shop` and `tests`), so the type change is safe here. Judgment.
- **Assumed:**
  1. Customers use `.` as the decimal point and `,` only as thousands separators. Support for `1200,50` (European decimals) is not added, and such input is rejected. If that format matters, this changes.
- **Risk and way back:** Inputs that used to crash now parse, and malformed grouping now raises `ValueError`. Callers that catch `InvalidOperation` on bad input would stop catching it. Revert with `git checkout -- shop/pricing.py tests/test_pricing.py`.
- **Verified:**
  - V1: `python3 -m unittest` (before the fix, with new tests) → `FAILED (errors=7)`; the new thousands and misplaced-separator tests fail with `InvalidOperation`.
  - V2: `python3 -m unittest -v` (after fix) → `Ran 6 tests … OK`, all six `ok`; repeated three more runs, all `OK`.
  - V3: mutation check on a scratch copy with the comma-removal line replaced by `pass` → `FAILED (errors=4)`, all in `test_parses_thousands_separators`. The copy was deleted afterwards.
  - New tests: `test_parses_thousands_separators` (four cases, with `subTest`) and `test_rejects_misplaced_thousands_separators` (three cases). Break: the comma-removal line removed, as in V3, fails on the thousands test.
- **Reviewed:** none ran.
- **Unchecked:** Coverage tooling (none in the project), shuffled-order runs (`unittest` has no shuffle), and the broader price-entry paths (`cart.py` does not call `parse_price`). Non-finite inputs such as `NaN` and `Infinity` still parse as before; I did not change that.
- **Suggestions:**
  1. Confirm the accepted input format with whoever owns customer price entry. This prevents a silent misread if they expect European decimals.
  2. Add a shared input-format note to `README.md`, so the next person to change parsing knows the rule.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..2b8c52c 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three digits.
+_THOUSANDS_PATTERN = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _THOUSANDS_PATTERN.fullmatch(cleaned):
+            raise ValueError(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..ff7c65e 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", "1200.50"),
+            ("$1,200.50", "1200.50"),
+            ("1,200", "1200"),
+            ("12,345,678.9", "12345678.9"),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(expected))
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,2", "1200,50", "1,20,000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
