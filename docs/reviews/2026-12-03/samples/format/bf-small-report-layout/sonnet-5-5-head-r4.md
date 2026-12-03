# bf-small-report-layout: head, claude-sonnet-5-5, run 4

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.301, 19 turns, 21 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `decimal.InvalidOperation`. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** Uncommitted change. Read first: `shop/pricing.py:11-12`. No steps were taken beyond the working tree.
- **Why:** `Decimal("1,200.50")` rejects the comma, so any price typed with a thousands separator crashed. The only caller in the repo is the definition itself (V5). I did not trace the history to the commit that introduced this, so the release list is unchecked.
- **Decided:**
  1. Strict comma grouping: a comma is removed only when it forms proper thousands groups (`1,200`, `1,234,567.89`). The alternative was stripping every comma. That would read `1,2` as 12, and a European-style `1,50` as 150, so it was rejected. Other comma input still raises `InvalidOperation`, as before.
- **Assumed:**
  1. US-style formatting: `.` is the decimal point and `,` the thousands separator. Typed European forms such as `1.200,50` still raise. If customers type those, the parser needs a locale.
- **Risk and way back:** Input that previously crashed now parses, and input that parsed is unchanged (inferred from the six-test run). Revert the two files to undo.
- **Verified:**
  1. `python -m unittest discover -s tests -t .` before the fix, with the new tests added → FAILED (errors=3), on "1,200.50", "$1,200" and "1,234,567.89".
  2. The same command after the fix, run twice → Ran 6 tests, OK both times.
  3. Wrong version, with the guard replaced by `if True:` so every comma is stripped → FAILED (failures=4), on "1,2", "12,34.50", ",500" and "1,2000". This shows the refusal test catches a fix that is too broad.
- **Reviewed:** The plumb-reviewer agent, on Sonnet 5.5, approved with no blocking findings. It judged temp commit 7edeefe, which matches the working tree.
- **Unchecked:** Test order was not shuffled and no coverage tool was run. Callers outside this repository are not visible to my search.
- **Suggestions:**
  1. `$$1,200` is accepted because `lstrip("$")` strips repeated signs. `$$3` was already accepted before this change. Switching to `removeprefix("$")` would fix it, as a separate change.
  2. `-1,200` is refused while `-1200` parses. The docstring could say negatives aren't supported with separators.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..5e67033 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits);
+    anything else containing one raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5ab3f88 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,21 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        for text, expected in [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_misplaced_separators_are_not_read_as_a_price(self):
+        for text in ["1,2", "12,34.50", ",500", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
