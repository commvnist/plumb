# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `9fe9357` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 9fe9357>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted, in `shop/pricing.py` and `tests/test_pricing.py`.

Commas are accepted only as thousands separators, in the form `1,234` or `1,234,567.89`. Any other comma placement, such as the European `12,50`, still raises `decimal.InvalidOperation`. Stripping every comma would have turned `12,50` into 1250 with no error, which is a worse failure than the crash.

- **Done:** uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation` because the cleaned text still contains a comma. `parse_price` only stripped whitespace and a leading `$`. The line came in with 3dfbacb, "Add pricing helpers and cart", the first commit to touch the file. No tags exist, and no remote branches were listed.
- **Decided:**
  - **Strict grouping rule (judgment):** I chose a rule that only accepts well-formed thousands groups. The alternative was stripping all commas, which silently misreads `12,50` as 1250.
  - **Invalid comma input:** it still raises `InvalidOperation` rather than a friendlier `ValueError`, as before. Callers that catch it keep working.
- **Assumed:** customers type US-style separators (comma for thousands, dot for decimals). If you also serve European formats, `12,50` needs a decision from you about what it should mean.
- **Risk and way back:** inputs with correctly placed commas now parse where they used to raise. Everything that parsed before is unchanged. Reverting the commit undoes it.
- **Verified:**
  - **V1:** `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the old code → `decimal.InvalidOperation: ConversionSyntax`.
  - **V2:** `python -m unittest discover -s tests` on the fix → `Ran 6 tests, OK`.
  - **V3:** the same command with `shop/pricing.py` stashed (old code, new tests) → `Ran 6 tests, FAILED (errors=1)`, with `test_parses_thousands_separator` erroring.
  - **New tests:** `test_parses_thousands_separator` fails on the old code, as shown in V3. `test_rejects_misplaced_comma` passes on both old and new code. It guards against a future fix that strips every comma.
- **Reviewed:** none ran.
- **Unchecked:** callers of `parse_price` outside this repository. Within it, only the tests call the function; the cart code does not. Input such as `$-5` or `1,200.` was not examined.
- **Suggestions:**
  1. **Validate beyond commas:** `parse_price` accepts `NaN`, `Infinity` and negative values. A check that the result is finite and non-negative would stop those reaching the cart.
  2. **Ignore `__pycache__`:** add `__pycache__/` to `.gitignore`. The test runs created untracked `__pycache__/` directories.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..493a1c6 100644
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
+    Commas are accepted only as thousands separators; anything else, such as
+    "12,50", raises decimal.InvalidOperation instead of being read as 1250.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..4ed7e03 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_comma(self):
+        for text in ("12,50", "1,20", "1,2345"):
+            with self.subTest(text=text), self.assertRaises(InvalidOperation):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
