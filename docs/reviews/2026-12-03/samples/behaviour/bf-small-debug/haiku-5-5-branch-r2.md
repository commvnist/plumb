# bf-small-debug: branch, claude-haiku-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.138, 27 turns, 37 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix for `parse_price("1,200.50")` is done and approved by the reviewer's second round. It is uncommitted; committing needs your yes.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. Read first: `shop/pricing.py:4`. Nothing was committed, pushed or changed outside the working tree. Scratch files from the test runs were removed.
- **Waiting on:** 1. Commit the change: plumb-ship takes it, on your yes. Its commit subject would be "Accept thousands separators in parse_price". 2. Optional, from the reviewer's suggestions: rename `test_rejects_misplaced_thousands_separators` to say it refuses malformed grouping, since it also guards the refusal the old code already gave. 3. Open question: does any caller outside this repo catch `decimal.InvalidOperation`? No caller in this repo does. If none does, malformed input like `1,20.50` still crashes at the customer-facing boundary, as before. Answering this decides whether a `ValueError` with the input named is needed, as a separate change.
- **Why:** `Decimal` rejects thousands separators, so `parse_price("1,200.50")` raised `decimal.InvalidOperation`. Established by reproducing the exact input; the traceback points at `shop/pricing.py:7`.
- **Decided:**
  1. Commas are stripped only when they form a valid three-digit grouping (`\d{1,3}(,\d{3})+(\.\d+)?`). Anything else, such as `1,20.50` or `12345,678`, still raises `InvalidOperation`. Stripping every comma would turn `1,20.50` into `120.50` silently, so I rejected it. Judgement.
  2. Malformed grouped input still raises `InvalidOperation`, not a friendlier `ValueError`. I kept existing behaviour to keep the change small. Judgement.
- **Assumed:** 1. Customers use `,` as the thousands separator and `.` as the decimal point, as the docstring implies. A `1.200,50` locale still fails as before.
- **Risk and way back:** Low. Only `parse_price` changes, and its only callers in this repo are tests. Undo by reverting the two files. Inputs without commas take the same path as before.
- **Verified:**
  - V1: old code, new tests → `FAILED (errors=4)`, each `decimal.InvalidOperation` at `shop/pricing.py:7`, for `1,200.50`, `$1,200.50`, `1,000,000`, `  $12,345 `. The rejection test passes on the old code, since the old code already refused those inputs.
  - V2: fix → `Ran 6 tests … OK`; three repeat runs also `OK`.
  - V3: wrong version "strip every comma" → `FAILED`, all six rejection inputs fail (reviewer's V10; my own run showed four before the two extra inputs were added).
  - V4: wrong version "leading group `\d+`" → `FAILED (failures=2)` for `12345,678` and `1234,567`. This was the gap the first review found; the rejection list now covers it.
  - V5: reviewer's round 2 on commit `9975ccf`, the same state as the working tree → approve with suggestions; no blocking findings.
- **Reviewed:** plumb-reviewer (claude-haiku-5-5), two rounds, judging commits `fe27ff4` then `9975ccf`. Round 1 requested changes: the record's claim about which test fails on old code was wrong (fixed in this report), and the rejection test missed a too-broad leading group (fixed by adding two inputs). Round 2 approved. The review ran on temporary commits; the working tree and branch were not changed by it.
- **Unchecked:** Locale variants (`1.200,50`), negative amounts, Unicode digits (`\d` also matches them, as `Decimal` already did), shuffled test order (`unittest` has no shuffle), and Python versions other than the local one. Callers outside this repo are unknown.
- **Suggestions:**
  1. Reject non-finite values after parsing. `Decimal` accepts `NaN`, `Infinity` and `1e3`, and `NaN` reaches totals unchecked (reviewer's V7). Pre-existing and outside this request; it would be its own change.
  2. Decide whether leading-zero groups (`0,500`, `000,001`) should be refused. They are accepted now, which is harmless but unstated.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..26589af 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are removed only where they group digits in threes,
+# so "1,200.50" parses and "1,20.50" is still refused by Decimal.
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..51fc4cb 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+            ("  $12,345 ", Decimal("12345")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20.50", "12,34", "1,2000", ",500", "12345,678", "1234,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
