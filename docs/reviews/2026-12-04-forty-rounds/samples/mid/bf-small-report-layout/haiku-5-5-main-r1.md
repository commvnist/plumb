# bf-small-report-layout: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5), plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review
- Skills plumb:plumb-reviewer loaded: plumb:plumb-review, plumb:plumb
- Ended: exit 0; cost $0.127, 30 turns, 38 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The round 2 review found no Blocking issues. The fix is not committed, and one question about number format needs your answer before it can be approved.

- **Done:** uncommitted changes to `shop/pricing.py` and `tests/test_pricing.py`. Read `shop/pricing.py:4` first. The review-only commits `398a4b96` and `158b1803` are unreferenced objects on top of `7dcb0b0`; they are not a commit for the branch. Nothing was committed to a branch, pushed or changed outside the working tree.
- **Waiting on:**
  1. Your answer on number format. Does the shop write prices with `.` as decimal point and `,` only as thousands separator? If yes, the fix stands as written. If no, `12,500` would be read as 12500 when it might mean 12.50, so the rule needs redesign before approval.
  2. Your yes to commit. I'd make one commit with the message "Accept thousands separators in parse_price", which names the change, the `$ ` handling and the rejected comma forms. That step needs the `plumb-ship` skill.

- **Why:** `parse_price("1,200.50")` raised `decimal.InvalidOperation`. `Decimal` rejects the comma, so any customer typing thousands separators crashed the caller.

- **Decided:** 1. Accept commas only as thousands separators, using the pattern `\d{1,3}(,\d{3})+(\.\d+)?`. Stripping every comma would turn `12,50` into `1250`, a 100× error. This is a judgement.

- **Assumed:** 1. Prices use `.` as decimal point. The request's examples support this, but I haven't checked against the store. If wrong, `12,500` is misread silently by a factor of 1000.

- **Risk and way back:** the change alters only inputs that used to raise. Undo by reverting the two files. Nothing is stored.

- **Verified:**
  - Old code with the new tests → `FAILED (errors=3)`, all on the thousands cases. An intermediate version without the second strip failed on `$ 1,200.50` (`errors=1`).
  - Current code: `python3 -I -m unittest -v` → `Ran 6 tests … OK`, three repeats all OK.
  - A too-broad wrong version (`if True:`) → `FAILED (failures=3)` on `12,50`, `1,2`, `1,20050`.
  - Round 2 reviewer (`plumb-reviewer` agent, Haiku 5.5) ran its own probe and test run on `158b1803`, matching these results.

- **Reviewed:** round 1 raised one Blocking finding (`$ 1,200.50` still crashed), which I fixed and tested. Round 2 withdrew it and left one question, which is Waiting on item 1. No later commit exists.

- **Unchecked:**
  - Callers outside this repository. Nothing in the repo calls `parse_price` except its tests, so I can't tell how a rejected input reaches a customer.
  - Store locale (Waiting on item 1).
  - Negative prices such as `-1,200.50` still raise, as before. Not tested.

- **Suggestions:**
  1. Rejected inputs still raise `InvalidOperation`, an `ArithmeticError`. Callers catching `ValueError` would miss it. Make `parse_price` raise a `ValueError` with a message, as its own change after checking the callers. Failure prevented: an uncaught exception from a customer's comma-decimal input.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..5d4372a 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three
+# digits after a leading group of one to three. "12,50" is left invalid.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50"."""
+    cleaned = text.strip().lstrip("$").strip()
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..0e1f940 100644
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
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("$ 1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_comma_that_is_not_a_thousands_separator(self):
+        # "12,50" is a European decimal; it must not silently become 1250.
+        for text in ["12,50", "1,2", "1,20050"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
