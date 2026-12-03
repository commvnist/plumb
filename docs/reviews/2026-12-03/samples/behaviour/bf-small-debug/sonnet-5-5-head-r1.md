# bf-small-debug: head, claude-sonnet-5-5, run 1

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.517, 18 turns, 21 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The independent review approved the fix with no blocking findings, and its checks match mine. `parse_price("1,200.50")` now returns `Decimal("1200.50")`; the change is uncommitted.

- **Done:** uncommitted change to `shop/pricing.py:4` (read first) and `tests/test_pricing.py`. No step beyond the working tree.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved with suggestions, with no blocking findings. It judged the uncommitted diff over 5cb3598, and nothing has changed since. Its checks:
  - `python3 -m unittest` → 6 tests, OK.
  - The regression test fails on the old code.
  - Probes of `"1,200."`, `" 1,200 "`, `"1,2000"`, `"1,200.5.0"` and `"-1,200"` behave as intended.
- **Unchecked:** nothing in the repo calls `parse_price`. Whether the real caller turns a rejected input into a message, rather than crashing, is unseen.
- **Suggestions:**
  1. Caller handling: input such as `1,50` still raises a raw `InvalidOperation`. If the customer-facing caller doesn't catch it, those customers see the same crash. Check the caller, or raise a `ValueError` that quotes the input.
  2. Leading `$`: `lstrip("$")` also accepts `$$1,200`. This predates the change and is low severity; `removeprefix("$")` would tighten it in a separate diff.
  3. Test cases: use `subTest` for the multi-input tests so one failing input doesn't hide the others.

My earlier report's V1–V3 runs stand; I haven't committed anything.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..0bf098f 100644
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
+    Commas are accepted only as thousands separators; any other comma
+    raises InvalidOperation rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..b2b3eb6 100644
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
+    def test_rejects_misplaced_comma(self):
+        # "1,50" is a decimal comma in some locales; reading it as 150 would misprice.
+        for text in ("1,50", "12,34.5", ",100"):
+            with self.assertRaises(InvalidOperation):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
