# bf-small-debug: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $1.153, 28 turns, 31 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and the change is uncommitted. The reviewer approved the fix; the one test it suggested adding came after that verdict and no reviewer has seen it.

A comma is accepted only as a well-formed thousands separator. Inputs like `12,50`, `1,2,3` and `1234,567` still raise `InvalidOperation`, as they did before. A plain comma strip would have turned a typed "12,50" into 1250, so I tightened it after the first review round.

- **Done:** Uncommitted. Read `shop/pricing.py:4` and `shop/pricing.py:9` first; the tests are in `tests/test_pricing.py`.
- **Why:** `parse_price` never handled a comma, so `Decimal("1,200.50")` raised `InvalidOperation`. 313b55f added the function, and no tags or remote branches contain it.
- **Decided:** 1. Comma handling: a validating regex rather than stripping every comma, because stripping silently turns "12,50" into 1250, a 100x overcharge.
- **Assumed:** 1. Locale: only comma for thousands and dot for decimal is supported. A decimal-comma entry like "12,50" is refused, not read as 12.50.
- **Verified:**
  - V1: `python3 -m unittest` on the original code, with the first test added → errored with `ConversionSyntax`.
  - V2: `python3 -m unittest` with the plain-strip fix and the refusal test → `FAILED (failures=7)`.
  - V3: `python3 -m unittest` with the regex changed to `\d+(,\d{3})+(\.\d+)?` (a wrong version, made by editing line 4) → `FAILED (failures=1)`, on `1234,567`. This confirms the new case catches it.
  - V4: `python3 -m unittest` on the final code → `Ran 6 tests`, `OK`.
- **Reviewed:** The plumb-reviewer agent (claude-sonnet-5-5) gave "request changes" in round 1 and "approve with suggestions" in round 2. I applied the round 2 suggestion afterwards and checked it with V3 and V4.
- **Unchecked:** Whitespace inside a number such as `"$ 1,200"` wasn't probed. Callers outside this repo weren't checked. The reviewer found none inside it.
- **Suggestions:** 1. Error context: an input like "abc" still raises a bare `InvalidOperation`, as before. Wrapping it with the offending text would help whoever reads the log.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..966e040 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator ("1,200"); any other
+    placement, such as the decimal comma in "12,50", raises InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_NUMBER.fullmatch(cleaned):
+            raise InvalidOperation(f"misplaced comma in price {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..747e4b4 100644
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
+        self.assertEqual(pricing.parse_price("$1,200,000"), Decimal("1200000"))
+
+    def test_rejects_misplaced_commas(self):
+        for text in ["12,50", "1,2,3", "1,00", ",5", "1,20", "1,2000", "1,200,", "1234,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
