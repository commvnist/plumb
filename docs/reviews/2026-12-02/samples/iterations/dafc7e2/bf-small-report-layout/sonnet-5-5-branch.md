# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** Uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `parse_price` stripped only the `$` and passed the rest to `Decimal`, which rejects commas with `InvalidOperation`. The unchanged `lstrip("$")` line came in with `fdff6eb` ("Add pricing helpers and cart"), the commit that added `parse_price`. No tags or remote branches contain it.
- **Decided:**
  1. Commas are removed only when they form valid thousands grouping (`1,200`, `1,200,000.5`). Simply deleting every comma was the alternative. It would silently turn `12,50`, a comma used as a decimal mark, into 1250, a wrong charge. Other comma inputs still raise `InvalidOperation`, as they did before. This is a judgment on my part.
  2. Comma input that isn't valid grouping still raises `InvalidOperation` rather than `ValueError`, so existing callers see no change. I did not check how callers handle that error.
- **Risk and way back:** Inputs that used to crash now parse, and nothing else changes. Revert the diff to undo it.
- **Verified:**
  1. `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the unfixed code → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  2. `python -m unittest discover -s tests -t .` with the fix → Ran 6 tests, OK.
  3. The same command with `shop/pricing.py` stashed and the new tests kept → `ERROR: test_parses_thousands_separator`, FAILED (errors=1). `test_rejects_comma_as_decimal_mark` passes on both versions, so it guards against an over-broad fix rather than the original bug. A fix that strips every comma would fail it.
- **Unchecked:** I did not look at callers of `parse_price` outside `shop/pricing.py` and the tests, and a grep of `*.md` files turned up no docs to update. I also did not check locales that use `.` for thousands and `,` for decimals. Those inputs are still rejected rather than guessed at.
- **Suggestions:**
  1. Callers: decide whether the cart should turn `InvalidOperation` into a friendly "enter a valid price" message.
  2. Housekeeping: `__pycache__/` is untracked, and a `.gitignore` entry would keep it out of status.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..05121ef 100644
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
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as "12,50", is left to Decimal, which rejects it.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a2ad6a2 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,15 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
+    def test_rejects_comma_as_decimal_mark(self):
+        for text in ("12,50", "1,20", "1,2345"):
+            with self.assertRaises(InvalidOperation):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
