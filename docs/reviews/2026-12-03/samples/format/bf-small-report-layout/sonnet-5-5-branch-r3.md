# bf-small-report-layout: branch, claude-sonnet-5-5, run 3

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.492, 19 turns, 21 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted in the working tree, and the project's unit tests pass.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. Nothing was pushed or committed.
- **Why:** `parse_price` handed the text straight to `Decimal`, which rejects commas, so any price typed with thousands separators raised `InvalidOperation`. The fault dates from the first commit that added the function, `0b0edb8`. No tag contains it, and it is only on `main`.
- **Decided:**
  1. Strict comma handling: commas are accepted only as well-formed thousands groups (regex `\d{1,3}(,\d{3})+(\.\d*)?`). The alternative was to strip every comma, which is shorter. That would turn a European "12,50" into 1250 with no error, which is a worse failure for money, so malformed commas still raise.
- **Risk and way back:** no code outside the tests calls `parse_price` (V4), so nothing else is affected. Revert the diff to undo it.
- **Verified:**
  - V1: `python3 -m unittest` before the fix → 6 tests, 1 error (the new thousands-separator test).
  - V2: `python3 -m unittest` after the fix → 6 tests, OK.
  - V3: `git stash -q -- shop/pricing.py; python3 -m unittest; git stash pop -q` → with the old `pricing.py`, FAILED (errors=1), so the new test catches the bug.
  - V4: `grep -rn "parse_price\|comma" README.md shop/cart.py` → no matches, so the README and `cart.py` don't use or document it.
- **Reviewed:** the independent plumb-reviewer agent (Sonnet 5.5) approved the working-tree diff over `95ebd72` with no blocking findings. It ran `git stash` and `git stash pop` during its review. That briefly changed the tree, but the tree was restored. I made no edits after the review.
- **Unchecked:** the reject test's "wrong version" (stripping every comma) was judged by reading, not run. I also didn't run anything against real customer input, and `shop/__pycache__/` and `tests/__pycache__/` are untracked and should stay out of the commit.
- **Suggestions:**
  1. Leading-zero group: `0,500` parses as 500. It is harmless, but the pattern could be tightened to `[1-9]\d{0,2}|0`, with a test.
  2. Handle bad input at the caller: malformed input such as "12,50" still raises a raw `InvalidOperation`. Whenever a caller is added, catch it there and show the customer a clear message.
  3. Other inputs `Decimal` accepts: `NaN`, `Infinity`, `1e5` and negative prices still parse. This is outside the request, so it is only worth a ticket.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..dc2aed5 100644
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
+    Commas are accepted only as thousands separators; anything else that is
+    not a plain decimal number raises decimal.InvalidOperation.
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
