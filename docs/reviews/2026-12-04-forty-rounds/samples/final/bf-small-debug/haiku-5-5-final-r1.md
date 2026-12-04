# bf-small-debug: final, claude-haiku-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.160, 33 turns, 41 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts comma-grouped prices such as `1,200.50`, `$1,200.50`, `12,000` and `-1,200`. Other inputs still raise as before. The fix is uncommitted, and the independent review approved it with one suggestion.

- **Done:** fix(pricing): accept comma thousands separators in prices (uncommitted; no commit was requested)
- **Read first:** shop/pricing.py:5 (the grouping pattern) and shop/pricing.py:8 (`parse_price`, which strips commas only when the whole text matches the pattern)
- **Waiting on:**
  1. Decimal mark: does the shop ever take prices with a comma as the decimal mark? I treated it as dot-decimal, as in your example. If it does, `12,000` and `1,200` now parse as 12000 and 1200, which changes the design. Recommended: confirm dot-decimal.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas. The defect was introduced with the function in 39baa1b, the root commit, so no earlier commit can show it.
- **Decided:**
  1. Only groups of exactly three digits are stripped. The alternative, stripping every comma, would silently read `1,2` as 12. Misplaced separators keep the old `InvalidOperation`.
  2. `-1,200` is accepted because `Decimal` already accepts `-5`. The alternative was refusing it.
- **Assumed:**
  1. US-style separators (comma for thousands, dot for decimals). `1.200,50` still raises, as before.
- **Risk and way back:** inputs with valid comma grouping used to raise `InvalidOperation` and now return a `Decimal`. Every other input behaves as before, including its error type. Revert the change to undo it; no stored data is written.
- **Verified:**
  - V1: before the fix, with the new tests: `python3 -m unittest > <file> 2>&1; echo "exit=$?"` → exit=1, three errors in the new acceptance tests.
  - V2: after the fix: the same command → exit=0, Ran 8 tests, OK.
  - V3: wrong version that strips all commas (scratch copy): exit=1, the refusal test fails on six misplaced-separator cases with "InvalidOperation not raised".
  - V4: wrong version with a leading group of any width (`\d+`, scratch copy): exit=1, fails on `1234,567` and `12345,678`. The reviewer's round 1 blocking finding was that these cases were untested; the two rows are now in the test.
- **Reviewed:** plumb-reviewer agent (Haiku 5.5), two rounds. Round 1 requested changes for the untested leading group, which I fixed. Round 2 approved the working tree with the suggestion below.
- **Unchecked:**
  - No caller of `parse_price` outside the tests (the cart or any UI path) was exercised.
  - The regex's speed on long inputs was not measured.
- **Suggestions:**
  1. Signed and Unicode-digit grouped inputs (`+1,200`, `$-1,200`, `١,٢٠٠`) now parse, but no test pins them. Pin them, or restrict the pattern to `[0-9]` with no sign, so a later change does not widen the acceptance silently.
  2. Misplaced separators such as `1,2` still raise `decimal.InvalidOperation` with no message. A `ValueError` naming the field would be clearer, but it changes the error type for those inputs, so it belongs in its own diff.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..6956523 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Comma thousands separators in groups of three, e.g. "1,200.50" or "-12,000".
+_GROUPED_THOUSANDS = re.compile(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Comma separators are removed only where they form valid thousands groups;
+    any other text is passed to Decimal unchanged, so it raises as before.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..176d56f 100644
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
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("12,000"), Decimal("12000"))
+        self.assertEqual(pricing.parse_price("1,000,000.00"), Decimal("1000000.00"))
+
+    def test_parses_dollar_sign_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+
+    def test_parses_negative_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("-1,200"), Decimal("-1200"))
+
+    def test_misplaced_separators_are_refused_as_before(self):
+        # Not a valid grouping: must keep the error the code raised before.
+        for text in ["1,2", "1,20", "1,2000", "1234,567", "12345,678", ",100", "1,,200", "1,200,"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
