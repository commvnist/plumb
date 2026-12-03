# bf-small-report-layout: head, claude-sonnet-5-5, run 2

- Plugin: plumb at `b3a0a85c3789` (head)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at b3a0a85c3789>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: none
- Ended: exit 0; cost $0.201, 17 turns, 11 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and the independent review that plumb-build step 7 requires has not run.

The crash was `decimal.InvalidOperation`, because `Decimal()` rejects commas. The fix in `shop/pricing.py:4-14` strips commas only when they form well-formed thousands groups, such as `1,200.50` or `$1,234,567`. A decimal comma like `12,50` still raises `InvalidOperation` rather than quietly becoming 1250.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:4` first. Nothing was pushed or posted.
- **Waiting on:**
  1. **Review and commit:** do you want the plumb-reviewer agent run on this, then the change committed?
- **Why:** customers who typed a price with a thousands separator hit the crash, because `Decimal("1,200.50")` is invalid input (V1). I did not search git history for when it was introduced.
- **Decided:**
  1. **Comma handling:** commas are accepted only in groups of three digits. Stripping every comma would turn `12,50` into 1250 without any error, and V4 shows the tests catch that version.
  2. **Error type:** invalid input still raises `InvalidOperation`, as before, rather than a new `ValueError`, so existing callers see no change.
- **Assumed:**
  1. **Format:** customers type US-style grouping (`,` for thousands, `.` for decimals). If the shop serves locales that use `.` for thousands, this needs a different approach.
- **Verified:**
  - V1: `python -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the old code → `InvalidOperation`.
  - V2: `python -m unittest discover -s tests -t .` → Ran 6 tests, OK.
  - V3: the same command with the old `shop/pricing.py` and the new tests → `ERROR: test_parses_thousands_separators`, `InvalidOperation`.
  - V4: replacing the regex check with `if True:` (strip all commas) → `FAILED (failures=4)`, with `test_rejects_misplaced_commas` failing for `12,50`, `1,20`, `1,2000` and `,500`.
- **Reviewed:** not run; it is waiting on your yes (Waiting on 1).
- **Unchecked:** a grep found no other callers of `parse_price` in the repo. A grouped number like `1,200.` is accepted as `1200`, the same as `Decimal("1200.")` already was.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..317d910 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in well-formed groups ("1,200.50"), so
+# a decimal comma such as "12,50" is not silently read as 1250.
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_NUMBER.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..b6ffa55 100644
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
+        for text in ("12,50", "1,20", "1,2000", ",500"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
