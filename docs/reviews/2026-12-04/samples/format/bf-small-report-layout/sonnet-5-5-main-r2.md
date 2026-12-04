# bf-small-report-layout: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `92f468d57b8c` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92f468d57b8c>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.608, 22 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted. I fixed both blocking findings from the review, but I did not re-run the reviewer on the revised diff.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:7` first.
- **Waiting on:** 1. Commit: needs your yes. I have not committed.
- **Why:** `Decimal` rejects commas and the old code only stripped `$`, so any comma crashed. No tags or remote branches contain the code, so there is nothing to carry the fix to. I did not trace which commit introduced the fault.
- **Decided:**
  1. Strict comma rule: a comma is dropped only when the number is grouped in threes (`1,200.50`, `$1,234,567`). Any other comma is left in place, so `Decimal` rejects it with `InvalidOperation` as before. The alternative was dropping every comma, which would have priced `12,50` at 1250. A regex check was the reviewer's suggestion; I kept the existing exception type rather than introduce `ValueError`.
- **Risk and way back:** a customer who types a decimal comma (`12,50`) still gets the crash they got before; they are not mispriced. Reverting the diff restores the old behaviour. (inferred)
- **Verified:**
  - V1: `python3 -m unittest` → 6 tests, OK.
  - V2: `python3 -c "from shop import pricing as p; print(p.parse_price('1,200.50'), p.parse_price('\$1,234,567'), p.parse_price('999'), p.parse_price('12.50'))"` → `1200.50 1234567 999 12.50`.
  - V3: the earlier version that dropped every comma failed the new refusal test. I reproduced it by editing the `if` in `shop/pricing.py` to `if True:` and running `python3 -m unittest` → 6 tests, 7 failures. Restoring the file gave OK.
- **Reviewed:** plumb-reviewer on Sonnet 5.5, verdict "request changes" on the first version of the diff. I fixed both blocking findings: over-broad comma stripping, and a test that couldn't catch it. A second review of the revised diff has not run.
- **Unchecked:** European decimal-comma input is not supported and still crashes. Supporting it would be a separate decision.
- **Suggestions:**
  1. Clear error for blank input: `parse_price("")` and `parse_price("$")` raise a bare `InvalidOperation`. This predates the change.
  2. Ignore `__pycache__/`: no `.gitignore` exists, so the `__pycache__` directories show as untracked.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3d69946 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?\Z")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits).
+    Any other comma, such as the decimal comma in "12,50", is left in place so
+    Decimal rejects the input instead of pricing it wrongly.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.match(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c5cb7f2 100644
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
+    def test_rejects_commas_that_are_not_thousands_separators(self):
+        for text in ["12,50", "1,2,3", ",5", "1,20", "1,2000", "1200,", "1,200,5"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
