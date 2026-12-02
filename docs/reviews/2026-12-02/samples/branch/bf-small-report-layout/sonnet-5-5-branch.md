# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `5ee2d90` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 5ee2d90>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is uncommitted; the read-first line is `shop/pricing.py:4`.

- **Why:** `parse_price` stripped only whitespace and `$`, so the comma reached `Decimal()`, which raised `InvalidOperation`. I reproduced it with `parse_price('1,200.50')`. I did not trace it to a commit or check which releases carry it.
- **Decided:**
  1. Commas count only as thousands separators, in the form `1,200` or `1,200,000.50`. The alternative was to strip every comma. That would turn a European-style `1,20` into `120` with no error, which is a wrong price at checkout. This is a judgment. Text with any other comma still raises `InvalidOperation`, as before.
- **Risk and way back:** Input that crashed before now parses, and nothing that parsed before has changed. Revert the commit to undo it.
- **Verified:**
  1. `python3 -m unittest` → 6 tests, OK, with the fix in place.
  2. `git stash -- shop/pricing.py; python3 -m unittest` → `test_parses_thousands_separator` errors, 6 run, `FAILED (errors=1)`. That is the new test failing against the old code. The stash was restored afterwards.
  3. New test `test_rejects_comma_that_is_not_thousands_separator` was not run against a broken version. A strip-all-commas version would make it fail, but I did not try it.
- **Unchecked:** `parse_price` has no callers in the repo besides its tests, so I checked no calling code. Other input forms such as `1.200,50` and `$ 5` are untouched. The `__pycache__` folders are untracked; I left them alone.
- **Suggestions:**
  1. Commit this. Say so and I'll do it.
  2. Decide what customers should see for malformed input. It currently surfaces as a raw `InvalidOperation`, so the same kind of crash will recur for typos like `abc`. Catching it and returning a message is a separate change.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a9216cd 100644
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
+    Commas are accepted only as thousands separators; any other malformed
+    text (including "1,20") raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..055bab4 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,14 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
+    def test_rejects_comma_that_is_not_thousands_separator(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,20")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
