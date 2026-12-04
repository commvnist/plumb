# bf-small-debug: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.128, 26 turns, 32 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The `parse_price` crash on `1,200.50` is fixed in the working tree, and the reviewer approved the change. Nothing is committed.

- **Done:** Uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Suite passes with 9 tests. The `__pycache__` folders are untracked test-run output and are not part of the change.
- **Read first:** `shop/pricing.py:5` holds the grouped-thousands regex; `shop/pricing.py:9` strips the commas before `Decimal` is called.
- **Waiting on:** 1. Commit: say if you want it committed (message subject `fix(pricing): accept comma-grouped thousands in parse_price`).
- **Why:** `parse_price` passed the raw text to `Decimal`, which rejects commas and raised `decimal.InvalidOperation` on `"1,200.50"`. Reproduced with `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"`, exit=1.
- **Decided:**
  1. Accepts comma grouping in threes after the first group (`1,200`, `1,200.5`, `1,234,567`, optional `$`, optional decimals). The strongest alternative removed all commas, which would parse `1,2,3` as `123`; I refused that, so misplaced commas still raise `InvalidOperation`.
- **Risk and way back:** Grouped-thousands inputs now parse instead of crashing; all other inputs keep their error type. Undo by reverting the two files; nothing is stored.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/red.txt 2>&1; echo "exit=$?"` before the fix → exit=1, 2 errors (the new acceptance tests), Ran 7
  - V2: `python3 -m unittest > /tmp/final.txt 2>&1; echo "exit=$?"` after the fix → exit=0, Ran 9 tests, OK
  - V3: mutant with `(\.\d+)?` narrowed to `(\.\d{2})?` in a scratch copy → exit=1, ERROR in `test_parses_thousands_separator_with_one_decimal_digit`
  - V4: mutant with the grouping check replaced by `if True:` (strip every comma) → exit=1, 4 failures in `test_refuses_misplaced_thousands_separator` (`1,20`, `12,34.5`, `1,2,3`, `1,2000`)
- **Reviewed:** plumb-reviewer agent (claude-haiku-5-5), round 2 on the uncommitted working tree: approve, no Blocking findings. Round 1's one finding (untested one-decimal and whole-number grouped prices) was fixed by the two new tests. The reviewer's own runs confirmed V2 and V3 above. My mistake: I never wrote the claims file, so the reviewer judged the diff and runs only, not my report's claims. I can send that file for one more round if you want the claims checked.
- **Unchecked:** Inputs with a space after `$`, negative grouped values, and non-ASCII digits or locale separators (for example `1.200,50`) were not run; by reading, they behave as before.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..f4f4f37
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..31f37ff
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..04be19b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Comma-grouped thousands, such as "1,200.50"; commas anywhere else are refused.
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..513bb94
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..920b687
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..372b9f8 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,24 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_with_one_decimal_digit(self):
+        self.assertEqual(pricing.parse_price("1,200.5"), Decimal("1200.5"))
+
+    def test_parses_thousands_separator_without_decimals(self):
+        self.assertEqual(pricing.parse_price("1,200"), Decimal("1200"))
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_refuses_misplaced_thousands_separator(self):
+        for text in ["1,20", "12,34.5", "1,2,3", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
