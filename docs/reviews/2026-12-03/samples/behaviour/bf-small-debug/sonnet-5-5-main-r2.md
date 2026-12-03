# bf-small-debug: main, claude-sonnet-5-5, run 2

- Plugin: plumb at `92335f0911b7` (main)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 92335f0911b7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: none
- Ended: exit 0; cost $0.140, 17 turns, 14 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and all 6 tests pass.

The cause was that `Decimal()` rejects commas, and `parse_price` passed the typed text straight to it. Commas are now removed only when they are valid thousands separators (groups of three digits). A European-style `1,50` still raises `InvalidOperation`, as it did before, rather than being read as 150 and mispriced.

- **Done:** Fix in `shop/pricing.py:4`; uncommitted. I also left `shop/__pycache__/` and `tests/__pycache__/` untracked from running the tests, so leave them out of any commit.
- **Why:** Customers typing a thousands separator hit `decimal.InvalidOperation`. I didn't search history for when this started or which releases carry it.
- **Decided:**
  1. Strict grouping: the alternative was `replace(",", "")` on everything. That would read `1,50` as 150, a silent 100× pricing error, so I rejected it (a judgment, not a run).
- **Assumed:**
  2. US-style separators: commas are thousands separators and `.` is the decimal point. If you serve locales that type `1.200,50`, that input still raises `InvalidOperation`.
- **Risk and way back:** Only inputs that crashed before now parse, so nothing that worked changes. Revert the commit to undo it.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` before the fix → `InvalidOperation`.
  - V2: `python3 -m unittest` with the new tests and the old code → `FAILED (errors=1)`, `InvalidOperation` on `1,200.50`.
  - V3: `python3 -m unittest` after the fix → `Ran 6 tests ... OK`.
  - Each new test fails on a break you can make again:
    - `test_parses_thousands_separator` fails if the comma stripping is removed (V2).
    - `test_rejects_misplaced_separator` fails if the regex is replaced by a plain `replace(",", "")`. I didn't run that edit, so this one is inferred from the code.
- **Unchecked:** Callers of `parse_price` in other repositories. Inside this one it is only called from tests. I did not measure what the crash already did, such as failed or lost carts.
- **Suggestions:**
  3. Locale-aware input: if European customers exist, `1.200,50` and `1,50` need a locale decision before they can be accepted.
  4. Same-fault check: `shop/cart.py` receives prices already parsed, so I found no other place where typed text reaches `Decimal`.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a818854 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    anything else, such as the decimal comma in "1,50", raises InvalidOperation
+    rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..dea70b3 100644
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
+    def test_rejects_misplaced_separator(self):
+        # "1,50" is a decimal comma in some locales; reading it as 150 would misprice.
+        for text in ("1,50", "12,34,567", ",100"):
+            with self.assertRaises(InvalidOperation):
+                pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
