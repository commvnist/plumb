# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `34793b1` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 34793b1>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")`, and the full suite passes with 6 tests. The changes are uncommitted.

- **Done:** Uncommitted. Read `shop/pricing.py:9` first.
- **Why:** `Decimal` doesn't accept commas, so `parse_price` raised `InvalidOperation` on any price with a thousands separator. It has done so since `58876c0`, its first commit. No tags contain it. Nothing else in the repo calls `parse_price`, so I couldn't check what it does with the error.
- **Decided:**
  1. **Strict comma grouping:** Commas are removed only when they form valid thousands groups, such as `1,200.50` or `$1,200,000`. The simpler option, stripping every comma, would silently read a decimal-comma entry like `12,50` as 1250, a wrong price with no error. So `12,50`, `1,20`, `,100` and `1,2000` still raise `InvalidOperation`, as they did before.
- **Assumed:**
  2. **Dot as decimal separator:** I assumed customers use a dot as the decimal separator, as the existing tests and docstring show. If European `12,50` entries need to work, that is a separate locale decision.
- **Risk and way back:** Inputs with valid thousands grouping that used to raise now parse. Everything else behaves as before. Reverting the diff undoes it.
- **Verified:**
  - V1: `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` (before the fix) → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  - V2: `python -m unittest discover -s tests` (with the fix) → Ran 6 tests, OK.
  - V3: the same command with `shop/pricing.py` stashed (`git stash push shop/pricing.py`) → `ERROR: test_parses_thousands_separators`, FAILED (errors=1). The new test fails without the fix.
  - V4: `test_rejects_misplaced_commas` passes both with and without the fix. It guards against a future change that strips all commas, but I did not run it against such a change.
- **Reviewed:** None ran.
- **Unchecked:** What the calling code does with `InvalidOperation` on bad input. Nothing in the repo calls `parse_price`, so any caller lives elsewhere.
- **Suggestions:**
  3. **Ignore `__pycache__`:** Untracked `__pycache__/` directories now appear in `git status`. A `.gitignore` entry would keep them out of commits.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a8c8ffb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators ("1,200.50"), so a
+# decimal-comma entry such as "12,50" is rejected rather than read as 1250.
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_NUMBER.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..66ab2f1 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
+    def test_rejects_misplaced_commas(self):
+        for text in ("12,50", "1,20", ",100", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
