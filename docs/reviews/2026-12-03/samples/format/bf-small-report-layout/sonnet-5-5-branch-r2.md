# bf-small-report-layout: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.570, 19 turns, 21 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The independent review approved the `parse_price` fix with no blocking findings. The change is still uncommitted.

- **Done:** uncommitted change to `shop/pricing.py:4` (the fix) and `tests/test_pricing.py:14` (two new tests). No steps taken beyond the working tree.
- **Waiting on:** 1. Commit: I haven't committed. Say if you want it committed (plumb-ship).
- **Why:** The input `1,200.50` made `Decimal()` raise `ConversionSyntax`, which I reproduced before editing (V2).
- **Decided:** 1. Strict grouping: commas are accepted only in groups of three digits. The alternative was stripping every comma, which is simpler but turns `12,50` or `1,200,00` into the wrong amount without any error. The reviewer's run with that simpler version failed the misplaced-comma tests (R2).
- **Assumed:** 1. US number format: `.` is the decimal point and `,` the thousands separator. If customers type `12,50` for twelve dollars fifty, those inputs still raise.
- **Risk and way back:** Inputs that parsed before are unchanged. The only new behaviour is that correctly grouped comma inputs now succeed (inferred from the code path). Reverting the one diff undoes it.
- **Verified:**
  1. V1: `python3 -m unittest` before any edit → 4 tests, OK.
  2. V2: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`.
  3. V3: `python3 -m unittest` with the new tests and the old code → 6 tests, FAILED (errors=1). `test_parses_thousands_separators` raised `InvalidOperation`.
  4. V4: `python3 -m unittest` after the fix → 6 tests, OK.
  5. R1: the reviewer ran `python3 -B -m unittest` in a scratch copy of the tree → 6 tests, OK.
  6. R2: the reviewer ran the same command with the guard changed to strip every comma → FAILED (failures=4). The misplaced-comma tests catch that wrong version.
  7. R3: the reviewer's probe on the real code gave `InvalidOperation` for `1,200,00`, `1,200.5.0` and `12,50`, and 1200 for `1,200.` and ` 1,200 `.
- **Reviewed:** plumb-reviewer agent on Sonnet 5.5. Verdict: approve, no blocking findings. It judged the working-tree diff on top of 0dcd9f7, not a commit. Nothing has changed since.
- **Unchecked:**
  - `parse_price` has no callers outside the tests, so I haven't seen how a caller handles the `InvalidOperation` that malformed input still raises.
  - I did not check git history for when the fault was introduced.
  - Non-ASCII digits are accepted by both the regex's `\d` and `Decimal`. This is unconfirmed on the real code.
- **Suggestions:**
  1. Clearer error for bad input: `12,50` and `1,20` still raise `InvalidOperation`, the same exception as the reported crash. When a caller is added, it should catch it and show a message, or `parse_price` should raise a `ValueError` with the offending text. This matters if customers type decimal commas.
  2. Ignore `__pycache__`: the untracked `shop/__pycache__/` and `tests/__pycache__/` directories would be committed by `git add -A`. A `.gitignore` entry prevents that.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a3744ae 100644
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
+    Commas are accepted only as thousands separators; "12,50" raises
+    InvalidOperation rather than being read as 1250.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e76b1e8 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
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
