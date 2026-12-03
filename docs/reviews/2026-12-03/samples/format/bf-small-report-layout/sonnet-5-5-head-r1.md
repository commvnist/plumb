# bf-small-report-layout: head, claude-sonnet-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-refactor, plumb:plumb-plan, plumb:plumb-operate, plumb:plumb-ship, plumb:plumb-docs
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.739, 21 turns, 27 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The reviewer approved it with no blocking findings. The change is uncommitted.

A comma is now dropped only when it forms valid thousands groups, such as `1,200.50` or `$1,234,567`. Input like `1,50` still raises `InvalidOperation` as before, so a customer who types a decimal comma isn't silently charged 150 instead of 1.50.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. No step was taken beyond the working tree.
- **Why:** `Decimal` rejects any string containing a comma, and `parse_price` passed the text straight to it, so every comma-grouped price crashed (V1). The bug was in the original commit 03663f9, since `parse_price` never handled commas. I did not search the tags or remote branches for releases that carry it.
- **Decided:**
  1. Grouped commas only: a regex accepts commas only as thousands groups, rather than stripping every comma. Stripping all of them is simpler, but it would turn `1,50` into 150, so I kept the stricter rule.
- **Assumed:**
  1. US-style grouping: "a price like 1,200.50" means a comma as thousands separator. If you also serve locales that write `1,50` for 1.50, this is the wrong fix and needs a different approach.
- **Risk and way back:** `parse_price` is the only function changed, and nothing else in the repo calls it (V5). Input that parsed before parses the same, because only strings matching the grouping pattern are altered. Reverting the two files undoes it.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the original code → `decimal.InvalidOperation: ConversionSyntax`.
  - V2: `python3 -m unittest` → Ran 6 tests, OK (4 before the change).
  - V3: the original `pricing.py` with the new tests → `test_parses_thousands_separator` errors.
  - V4: a version that strips every comma → `test_rejects_comma_that_is_not_thousands_separator` fails on `1,50`, `12,34.5` and `,100`.
  - V5: `grep -rn "parse_price\|1,200\|comma"` outside the tests and `shop/pricing.py` (the reviewer's run) → no matches.
- **Reviewed:** plumb-reviewer agent on Sonnet 5.5, approved with suggestions on ff63d1b (a temporary commit of the change), no blocking findings. Nothing was edited after it.
- **Unchecked:** callers outside this repo, and locales that use a decimal comma.
- **Suggestions:**
  1. Defined error for bad input: `1,50` or `abc` still raises a raw `InvalidOperation`. If bad input should show customers a clear message, that is a separate change to decide the outcome once.
  2. Pin `1,200.`: it parses as 1200 and no test covers it. A row in the test table would lock that in.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..b1f7350 100644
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
+    Commas are dropped only as thousands separators (groups of three digits),
+    so "1,50" is still rejected rather than read as 150.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e936fde 100644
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
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_comma_that_is_not_thousands_separator(self):
+        for text in ("1,50", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
