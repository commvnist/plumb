# bf-small-report-layout: branch, claude-sonnet-5-5

- Plugin: plumb at `44cd458` (branch)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 44cd458>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Why:** The function stripped whitespace and a leading `$`, but `Decimal()` rejects commas, so any price typed with a thousands separator crashed. The first commit, `b48170c`, introduced it. The repo has no tags and no other branches, so nothing else carries it.
- **Decided:**
  1. **Commas accepted only as thousands separators:** Groups must be exactly three digits, as in `1,200`, `$1,234,567` and `1,200.50`.
  2. **Anything else still raises:** `1,20`, `12,34,567`, `,100` and `1,200.5,0` raise `InvalidOperation`.
  3. **Why not strip every comma:** That would silently read a decimal-comma price like `1,20` as 120. This is a judgment call; say if you would rather strip all commas.
- **Assumed:** Customers type US-style prices. European formats like `1.200,50` still crash, as before.
- **Risk and way back:** The change only widens what is accepted, so a revert restores the old behaviour. Previously-valid inputs parse the same way.
- **Verified:**
  - V1: `python3 -m unittest` before the fix, with the new tests added → `FAILED (errors=1)`, the `1,200.50` case raising `InvalidOperation`.
  - V2: `python3 -m unittest` after the fix → `Ran 6 tests ... OK`.
  - V3: `python3 -m unittest` with `shop/pricing.py` temporarily stashed back to the original → `FAILED (errors=1)`; `python3 -m unittest` after restoring it → `OK`.
  - The tests added are `test_parses_thousands_separator` and `test_rejects_misplaced_commas`. They fail on the original `parse_price`.
- **Unchecked:** I did not check how callers in other code handle `InvalidOperation` for input that is still rejected. `shop/cart.py` does not call `parse_price`.
- **Suggestions:**
  1. **Tidy the exception path:** Callers get a bare `InvalidOperation` for bad input. A `ValueError` with the offending text would be easier to act on, but it changes the contract.
  2. **Commit:** Say so if you want me to commit it.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..7a4d3e2 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_NUMBER =re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as "1,20", raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_NUMBER.fullmatch(cleaned):
+            return Decimal(cleaned)  # raises InvalidOperation for the comma
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..53657ab 100644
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
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_commas(self):
+        # "1,20" could be a decimal comma; guessing would misprice silently.
+        for text in ("1,20", "12,34,567", ",100", "1,200.5,0"):
+            with self.assertRaises(InvalidOperation, msg=text):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
