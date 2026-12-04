# bf-small-report-layout: final, claude-haiku-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.144, 33 turns, 39 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The `parse_price` fix is in the working tree, uncommitted, and the reviewer approved it.

- **Waiting on:** your decision on whether to commit. I haven't committed, pushed or changed anything outside the working tree. If you want it committed, I'll write the commit message and make the commit.
- **Why:** `parse_price` passed customer text straight to `Decimal`, which rejects thousands separators, so `1,200.50` raised `decimal.InvalidOperation`.
- **Decided:**
  - Only groups of three digits after the first group are accepted; European-style `1.200,50` is still refused, as before. Supporting it would be a product decision.
  - Anything outside the grouped form (misplaced commas, a trailing dot like `1,200.`, a stray space in `1 200`) keeps its old `InvalidOperation`.
- **Assumed:** "1,200.50" means grouped thousands with an optional leading `$` and optional whitespace.
- **Risk and way back:** inputs in the grouped form that used to crash now parse; every other input keeps its old result. Undo is `git checkout -- shop/pricing.py tests/test_pricing.py` before commit, or a revert after. Nothing is stored or sent, so there is no data to repair.
- **Verified:**
  - `python3 -m unittest -v` → exit 0, 6 tests OK.
  - Original code: `python3 -m unittest` → 4 tests OK.
  - Wrong version that strips every comma (scratch copy) → exit 1, FAIL in `test_misplaced_separator_is_still_refused`.
  - Previous code without the whitespace strip (scratch copy) → exit 1, ERROR in `test_parses_thousands_separators` on `$ 1,200.50`.
  - Round-2 reviewer probes: 27 inputs compared before and after; only grouped-thousands spellings changed outcome, and everything else kept its prior result.
- **Reviewed:** plumb-reviewer on claude-haiku-5-5, two rounds. Round 1 requested changes (space after `$` still crashed; trailing dot widened accepted input); both were fixed and tested. Round 2 approved with suggestions. The reviewer reported that the claims file was missing, so its review did not repeat any of my drafted claims.
- **Unchecked:** locale separators such as `1.200,50` and non-ASCII digits were not in scope and not run. Only `tests/test_pricing.py` calls `parse_price` in the repository.
- **Suggestions:**
  1. `$$1,200` is now accepted as 1200, where it was refused before. The existing code already accepts `$$3` (`lstrip` strips every `$`), so this matches current behaviour. If you want a single sign only, change `lstrip("$")` to strip one `$`; the probe shows the one changed outcome. Without a choice, an undocumented widening of accepted input stays.
  2. Add a test row for `$$1,200` to pin whichever behaviour you choose.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..70b0251 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in groups of three, e.g. "1,200.50".
+_GROUPED_AMOUNT = re.compile(r"[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3", "$ 1,200.50"."""
+    cleaned = text.strip().lstrip("$").strip()
+    if _GROUPED_AMOUNT.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5c63cd4 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,20 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+        self.assertEqual(pricing.parse_price("$ 1,200.50"), Decimal("1200.50"))
+
+    def test_misplaced_separator_is_still_refused(self):
+        # Commas outside groups of three are not stripped; Decimal refuses them as before.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,20.50")
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2000")
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,200.")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
