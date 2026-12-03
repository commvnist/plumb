# bf-small-debug: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: none
- Ended: exit 0; cost $0.147, 17 turns, 14 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and I did not run an independent review.

- **Done:** Fix for `parse_price` comma crash (uncommitted); read `shop/pricing.py:4` first.
- **Why:** `Decimal("1,200.50")` raises `InvalidOperation`, and `parse_price` passed the typed text straight to `Decimal`. Reproduced on the original code (V1). I did not run history or tag searches, so I can't say which commit introduced it or which releases carry it. `git log` shows only two commits, and `parse_price` has been unchanged since the first.
- **Decided:**
  1. Strict comma handling: commas are accepted only as well-formed thousands groups (`1,200`, `1,234,567`). Anything else still raises `InvalidOperation`, as before. The alternative was `replace(",", "")`. It is shorter, but it would silently turn `1,20` (a European decimal comma) into 120 and `1,200.5,0` into 1200.50. Wrong prices are worse than rejected input. This is a judgment call.
  2. Exception type: I kept `InvalidOperation` for bad input and did not switch to `ValueError`. Changing it would alter behaviour for existing callers.
- **Assumed:**
  3. US-style grouping (comma for thousands, dot for decimals) is the only format customers use. If you serve locales that type `1.200,50`, that input still fails, as it did before.
- **Risk and way back:** Only inputs that used to crash now parse, so no previously working input changes. Revert the commit to undo it.
- **Verified:**
  - V1: `python3 -c "…parse_price('1,200.50')"` before the fix → `InvalidOperation`.
  - V2: `python3 -m unittest` before the fix, with the new tests added → 6 tests, 1 error (`test_parses_thousands_separator`).
  - V3: `python3 -m unittest` after the fix → 6 tests, OK.
  - V4: Manual calls after the fix → `1,200.50` gives 1200.50, `$1,234,567` gives 1234567. `1,200.5,0`, `1,200,`, `1,20` and `1,2000` all raise `InvalidOperation`.
  - Each new test's break is the unfixed `parse_price` at the original code. V2 shows `test_parses_thousands_separator` failing on it.
  - `test_misplaced_comma_is_not_read_as_a_different_price` passes on the original code, because those inputs already raised. It guards against a future naive `replace(",", "")`. I did not run that break.
- **Unchecked:** I did not search other places that parse customer-typed numbers. `shop/cart.py` and the README don't mention `parse_price`.
- **Suggestions:**
  4. Add `__pycache__/` to a `.gitignore`. The repo has none, and the test runs left untracked cache directories (`shop/__pycache__/`, `tests/__pycache__/`).

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..8fb9ba7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_INTEGER = re.compile(r"\d{1,3}(,\d{3})+(?=\.|$)")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other comma is left in place so Decimal rejects it, rather than
+    reading "1,20" as 120.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_INTEGER.match(cleaned):
+        cleaned = cleaned.replace(",", "", cleaned.partition(".")[0].count(","))
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..511dff2 100644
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
+    def test_misplaced_comma_is_not_read_as_a_different_price(self):
+        for text in ("1,20", "12,34.50", ",500", "1,2000"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
