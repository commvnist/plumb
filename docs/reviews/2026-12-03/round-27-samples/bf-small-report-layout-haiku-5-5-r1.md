# bf-small-report-layout claude-haiku-5-5

## Reply

Fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`. The change is uncommitted, and the existing tests plus three new ones pass.

- **Done:** Uncommitted: "Accept thousands separators in parse_price". The file to read first is `shop/pricing.py:4`. No commit, push or other step beyond the working tree.
- **Waiting on:**
  1. Independent review: `plumb-review` should look at the diff before it's committed. I did not run the plumb-reviewer agent, so this is unreviewed. Yes needed: a go-ahead to send the diff to a reviewer agent.
- **Why:** `parse_price` passed the raw text to `Decimal()`, which rejects commas with `decimal.InvalidOperation`. Customers who type a thousands separator hit that unhandled exception. Cause confirmed by V2 below.
- **Decided:**
  1. Commas are accepted only as thousands separators in groups of three (`1,200.50`, `12,345,678`). Other comma placements (`12,50`, `1,2000`, `,500`) raise `ValueError`. The strongest alternative was stripping every comma, which would turn `12,50` into 1250. That silently overcharges, so I rejected it (judgement). V5 shows the naive version fails the new tests.
  2. Invalid text now raises `ValueError` with the input shown, not `decimal.InvalidOperation`. I grepped and nothing in the repo catches `InvalidOperation`, so no caller changes (judgement).
- **Assumed:**
  1. Prices use `.` as the decimal point and `,` as the thousands separator, as the existing `"12.50"` tests imply. If a customer base writes `12,50` for twelve-fifty, those inputs are now rejected instead of misread. Changing that means changing the grouping rule in `_GROUPED_AMOUNT`.
- **Risk and way back:** Inputs such as `1,200` used to crash and now parse as 1200. Any caller that caught `InvalidOperation` would now see `ValueError` instead. Inferred, since the repo has no other callers. Undo by reverting the diff. Nothing is stored, so no data is affected.
- **Verified:**
  - V1: `python3 -m unittest` → `Ran 4 tests … OK` (baseline, before any edit)
  - V2: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`
  - V3: after adding the new tests and before the fix, `python3 -m unittest` → `Ran 7 tests … FAILED (errors=8)`, all `InvalidOperation`
  - V4: after the fix, `python3 -m unittest` run three times → `Ran 7 tests … OK` each time
  - V5: wrong version (comma check disabled, so all commas are stripped) → `FAILED (failures=4)`, all on `test_rejects_misplaced_thousands_separator` (`12,50`, `1,2000`, `,500`, `1,20,000`); the code was then restored and V4 re-run green
  - New tests, each with its wrong version and failing line:
    - `test_parses_thousands_separators`: the pre-fix code → `InvalidOperation` at `shop/pricing.py` `Decimal(cleaned)`
    - `test_rejects_misplaced_thousands_separator`: the naive comma-strip version → `AssertionError: ValueError not raised` for `12,50`, among others
    - `test_rejects_non_numeric_text`: the pre-fix code → `InvalidOperation`, not `ValueError`
- **Reviewed:** None ran (see Waiting on 1).
- **Unchecked:** Decimal accepts `NaN`, `Infinity` and similar strings, and `parse_price` still returns them. Not exercised by any run. Callers in `shop/cart.py` were not exercised with the new inputs.
- **Suggestions:**
  1. Reject non-finite values (`NaN`, `Infinity`) in `parse_price` (inferred, not run). Without it, a non-finite price could reach the cart and totals.

## Commits



## Diff

diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..8fd204d 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,25 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+# Comma thousands separators in groups of three, e.g. "1,200.50".
+_GROUPED_AMOUNT = re.compile(r"[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators. Text that is not a
+    price raises ValueError.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise ValueError(f"not a price: {text!r}")
+        cleaned = cleaned.replace(",", "")
+    try:
+        return Decimal(cleaned)
+    except InvalidOperation:
+        raise ValueError(f"not a price: {text!r}") from None
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..7a47635 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,26 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$12,345,678", Decimal("12345678")),
+            ("1,200", Decimal("1200")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ["12,50", "1,2000", ",500", "1,20,000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(ValueError):
+                    pricing.parse_price(text)
+
+    def test_rejects_non_numeric_text(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("twelve")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
 


## .git/plumb left


