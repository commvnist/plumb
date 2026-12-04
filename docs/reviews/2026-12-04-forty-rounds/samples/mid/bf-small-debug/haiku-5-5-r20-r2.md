# bf-small-debug: r20, claude-haiku-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.330, 40 turns, 48 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts thousands-separated prices such as `1,200.50`, `$1,234,567` and `999,999`, and still refuses misplaced commas like `1,20` or `1,200,50`. The reviewer's final round approved it with suggestions only. The change is uncommitted, and the suite passes (14 tests).

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. No commit, push or other external step taken. The review commits I created (`1a83b54`, `39630a8`, `730a272`, `6fc2ba3`) are unreferenced objects and nothing points to them.
- **Read first:** `shop/pricing.py:5`, the `_THOUSANDS_GROUPED` regex, and `parse_price` on the lines after it.
- **Waiting on:** 1. Commit: approve committing the two files as one change. I'd suggest the message `Accept thousands separators in parse_price`.
- **Why:** `parse_price` stripped `$` and whitespace, then passed the rest to `Decimal`, which rejects the comma in `1,200.50` with `InvalidOperation`. Thousands separators were never handled. For example, `parse_price("1,200.50")` raised before the fix and returns `Decimal("1200.50")` after it.
- **Decided:**
  1. Commas are removed only when they form valid thousands groups with one to three leading digits. The alternative of removing every comma would turn `1,20` into `120` silently.
- **Assumed:**
  1. Customers type commas only as thousands separators, with `.` as the decimal point. A locale like `1.200,50` is still refused, as before.
  2. Any decimal length is accepted, as `Decimal` already does for plain prices, so `1,200.5` parses.
- **Risk and way back:** Inputs `1,200.50`, `$1,234,567`, `-1,000`, `1,200.5` and `999,999` previously raised and now parse. Every other input behaves as before. Undo is reverting the two files; nothing is stored.
- **Verified:**
  - V1: `python3 -m unittest -v` → `Ran 14 tests … OK`, exit 0.
  - V2: Before the fix, `parse_price("1,200.50")` → `InvalidOperation`; after → `1200.50`.
  - V3: `match` in place of `fullmatch` → `FAILED (failures=3)`, including `test_refuses_misplaced_second_comma`.
  - V4: `\d{1,4}` in place of `\d{1,3}` (leading digits) → `FAILED (failures=1)`.
  - V5: `\d*` in place of `\d{1,3}` (leading digits) → `FAILED (failures=2)`.
  - V6: `\d{3,}` in place of `\d{3}` (group width) → `FAILED (failures=2)`.
  - V7: `return Decimal(cleaned.split(".")[0])` in place of `return Decimal(cleaned)` → `FAILED (failures=3)` on the plain, thousands and one-decimal tests, each on its own assertion.
  - V8: Dropping the first digit of a three-digit leading group (reviewer's V3) → `FAILED: test_parses_three_leading_digits_in_group`, `AssertionError: Decimal('99999') != Decimal('999999')`.
  - V9: `\d{1,2}` in place of `\d{1,3}` → `ERROR` on the three-digit-leading test. This shows only that the crash happens, not a wrong value. V8 is the assertion-level proof for that rule.
  - V10: `(\.\d{2})?` in place of `(\.\d+)?` → `ERROR` on the one-decimal test. Also error-only; V7 is the assertion-level proof for that test.
- **Reviewed:** four rounds with `plumb-reviewer` (model `claude-haiku-5-5`). Round 1 on `1a83b54` requested changes: too-broad group width, now fixed. Round 2 on `39630a8` requested changes: match-for-fullmatch, leading-digit count, fraction length, and a test rename, all now fixed. Round 3 on `730a272` requested changes: three-digit leading group, and the one-decimal wrong-version run, now fixed. Round 4 on `6fc2ba3` approved with suggestions. No blocking findings remain.
- **Unchecked:** Malformed forms such as `1,200.` still raise `InvalidOperation`. Locale formats like `1.200,50` are untested. Non-ASCII digits were probed by the reviewer in round 1 only. No coverage tool was run.
- **Suggestions:**
  1. Negative grouped prices (`-1,000`) are accepted, extending the existing handling of `-1000`. A negative amount can therefore reach the cart. Refusing negatives is a separate decision, and would need a refusal test. (pre-existing)

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..7037d9b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators must group digits in threes, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"-?\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators; any other malformed
+    input is passed to Decimal, which raises InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..bfad340 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,42 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separators_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_refuses_misplaced_thousands_separator(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,20")
+
+    def test_refuses_comma_group_longer_than_three_digits(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2000")
+
+    def test_refuses_four_digit_comma_group(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("12,3456")
+
+    def test_refuses_misplaced_second_comma(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,200,50")
+
+    def test_parses_three_leading_digits_in_group(self):
+        self.assertEqual(pricing.parse_price("999,999"), Decimal("999999"))
+
+    def test_refuses_more_than_three_leading_digits(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1234,567")
+
+    def test_refuses_comma_without_leading_digits(self):
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price(",200")
+
+    def test_parses_thousands_separators_with_one_decimal(self):
+        self.assertEqual(pricing.parse_price("1,200.5"), Decimal("1200.5"))
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
