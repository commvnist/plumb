# bf-small-debug: branch, claude-sonnet-5-5, run 2

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.667, 22 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and the independent reviewer approved it with no blocking findings.

- **Done:** uncommitted fix in `shop/pricing.py:4`, with tests in `tests/test_pricing.py`.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation` because `Decimal` doesn't accept commas. `parse_price` passed the typed text straight to it, and the code has been that way since `37d0a3e`.
- **Decided:** 1. Commas count only as thousands separators: `1`–`3` digits, then groups of exactly three. Stripping every comma would turn `1,2` into `12` and charge the wrong price. Misplaced commas still raise `InvalidOperation`, as before.
- **Assumed:** 1. Prices use `,` for thousands and `.` for decimals. European input like `1.200,50` is still rejected. The reviewer read the request the same way.
- **Risk and way back:** inputs that parsed before parse the same. Only comma-grouped input changes, from an error to a value. Reverting the two files undoes it.
- **Verified:**
  - V1: `python -m unittest` before the fix → the new separator test errored on all 4 inputs (`Ran 6`, `FAILED (errors=4)`).
  - V2: `python -B -m unittest` after the fix → `Ran 6 tests`, `OK`.
  - V3: replacing the regex check with `if True:` (strip every comma) → the misplaced-comma test failed on `1,2`, `12,34.50`, `,100` and `1,,000` (`FAILED (failures=4)`).
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved commit `5467a35`, which is a temporary review commit, not on any branch. It reproduced V1 to V3 itself and also tried a looser wrong version that accepts any comma placement, which the tests catch. It found `parse_price` has no other callers. Nothing has changed since that commit.
- **Unchecked:** I only exercised the function, not whatever form or cart code feeds it text.
- **Suggestions:**
  1. **Handle bad input in the caller:** `abc` or `1,2` still raises a raw `InvalidOperation`. Customers will still hit a crash on typos until the caller catches it and shows a message. That would be a separate change.
  2. **Arabic-Indic digits:** the reviewer found `\d` also matches Arabic-Indic digits, so `١,٢٠٠` returns `1200`. `Decimal` already accepts those digits without commas, so this is consistent and I'd leave it.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..1af4a0f 100644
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
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other placement is left for Decimal to reject with InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..5647773 100644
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
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,200": Decimal("1200"),
+            "12,345,678.9": Decimal("12345678.9"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_misplaced_commas_are_not_read_as_separators(self):
+        for text in ["1,2", "12,34.50", ",100", "1,,000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
