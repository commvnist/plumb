# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The crash is fixed: `parse_price("1,200.50")` now returns `Decimal("1200.50")`. Nothing is committed yet.

- **Done:** Fix for comma thousands separators in `parse_price`, uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `parse_price` passed the text straight to `Decimal()`, which rejects commas. Any customer who typed a thousands separator got `decimal.InvalidOperation`. The cause was confirmed by a failing run on `1,200.50`, then the new tests failing on the unfixed code with the same error.
- **Decided:**
  1. **Strip commas only when they form valid thousands groups:** the strongest alternative was removing every comma, which would turn `1,2345` into `12345` silently. The regex accepts only `\d{1,3}(,\d{3})+` before the decimal point. Malformed grouping still raises `InvalidOperation`, as before. This is a judgment call.
  2. **Left the error type unchanged:** malformed input still raises `decimal.InvalidOperation`, not `ValueError`, to avoid changing behaviour outside the bug. Judgment.
- **Assumed:**
  1. **Negative prices aren't a case here:** the code never accepted a sign specially, and nothing changes for `-3`, which still goes through `Decimal` unchanged.
- **Risk and way back:** Only `parse_price` changed, and nothing else in the repo calls it (`grep` found only the test file). To undo, revert the commit once made, or restore the previous two lines of `parse_price`.
- **Verified:**
  - V1: `python3 -c 'from shop import pricing; print(pricing.parse_price("1,200.50"))'` (from repo root) → before the fix: `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1. After the fix: prints `1200.50`, exit 0.
  - V2: `python3 -m unittest -v` before the fix → `FAILED (errors=3)`, the three valid-grouping subcases, exit 1.
  - V3: `python3 -m unittest -v` after the fix → `Ran 6 tests … OK`, exit 0. Repeated three times with `python3 -m unittest` → `OK` each time.
  - New tests: `test_parses_thousands_separators` (red on `2a3d9b1`-equivalent code: the pre-fix `shop/pricing.py` line 7, `Decimal(cleaned)`, raised `InvalidOperation`); `test_rejects_misplaced_thousands_separator` guards the decision above and passes both before and after, so it is a guard, not a regression test.
- **Unchecked:**
  - No coverage tool in the project, so changed-branch coverage was not measured.
  - The unittest runner has no shuffle option, so order independence was not tested.
  - I did not run `git log -p` to find the commit that introduced `parse_price`. The history has two commits, `fdff6eb` and `a9b5ae6`, and the bug is in the code as it stands; no bisect was run.
  - `format_price` and `cart.py` were not exercised with comma-formatted input.
- **Suggestions:**
  1. **Reject a few more malformed inputs with a clear `ValueError`:** a customer typing `12.5.0` or `abc` currently gets a bare `InvalidOperation` with no message. Cost: a behaviour change for any caller catching `InvalidOperation`, and there are none in this repo.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..eff742a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Comma thousands groups, such as "1,200.50": three digits after each comma.
+_THOUSANDS_RE = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_RE.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5b0270b 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,234,567", Decimal("1234567")),
+            ("999,999", Decimal("999999")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ["1,2.50", "1,2345", "12,34"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
