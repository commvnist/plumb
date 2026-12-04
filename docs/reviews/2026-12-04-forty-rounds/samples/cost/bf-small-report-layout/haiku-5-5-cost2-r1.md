# bf-small-report-layout: cost2, claude-haiku-5-5, run 1

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build, plumb:plumb-debug
- Ended: exit 0; cost $0.042, 26 turns, 32 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50` and other thousands-separated prices instead of raising `decimal.InvalidOperation`. The fix is uncommitted, and the independent review approved it in round 2.

- **Done:** uncommitted, not committed or pushed. Changed `shop/pricing.py` and `tests/test_pricing.py`. Scratch files from the review were removed.
- **Read first:** `shop/pricing.py:5` (the thousands-separator pattern) and `shop/pricing.py:11-14` (where it is applied before `Decimal`).
- **Waiting on:** none
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas. `parse_price("1,200.50")` raised `decimal.InvalidOperation`, reproduced before the change. Customers typing thousands separators got a crash.
- **Decided:**
  1. Commas count only as thousands separators: a first group of 1–3 digits, then groups of exactly 3, with an optional sign and decimal part. Other comma placements (`1,20.50`, `1,2,3`, `12,3456`, `1234,567`) keep the old `InvalidOperation`. The alternative was stripping all commas, which would turn `1,20.50` into 120.50 silently. I rejected it because it turns a malformed price into a wrong one.
  2. Signs and a space after `$` are accepted for the thousands form only, matching how `$ 3` and `-5` already parse. This came from review finding 1.
- **Assumed:** "a price like 1,200.50" covers signed and `$ `-prefixed forms too. If you meant only unsigned, unspaced forms, the sign and space handling is a small scope change to revert.
- **Risk and way back:** inputs with a comma in a valid thousands position now parse instead of raising. Every other input keeps its outcome and exception type. Nothing is stored, so reverting the commit undoes it fully.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/final_run.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V2: before the fix, the new thousands cases raised `InvalidOperation` (3 ERRORs in `test_parses_thousands_separators`).
  - V3: wrong version that strips all commas unconditionally → FAIL in `test_refuses_misplaced_separators` for `1,20.50`, `1,2,3`, `12,3456`, `1234,567`.
  - V4: wrong version with a leading group of `[0-9]+` → FAIL for `1234,567`.
  - V5: wrong version with the sign dropped → ERROR for `-1,200`.
  - The reviewer ran an old-versus-new comparison over 37 inputs: only thousands-form inputs changed outcome, and every other exception type matched.
- **Reviewed:** plumb-reviewer (Haiku 5.5). Round 1 requested changes on two findings: signed and `$ `-prefixed forms still crashed, and the leading group was unbounded. Both are fixed and covered by tests. Round 2 approved with no blocking findings. Its drafted-claims file was never written, so my claims were not judged as text.
- **Unchecked:** only `python3 -m unittest` was run, on one Python version. Locale and other project checks were not run.
- **Suggestions:**
  1. `parse_price` still accepts `NaN`, `Infinity` and `$$3`. These predate this change, but a `NaN` can now reach `apply_discount`. Reject non-finite values and a doubled `$` in a separate diff.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..422629e 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three
+# digits after a first group of one to three digits.
+_THOUSANDS_FORMAT = re.compile(r"[+-]?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
+    cleaned = text.strip().lstrip("$").strip()
+    if _THOUSANDS_FORMAT.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..36ce829 100644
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
+            ("$1,234,567", Decimal("1234567")),
+            ("1,000", Decimal("1000")),
+            ("$ 1,200", Decimal("1200")),
+            ("-1,200", Decimal("-1200")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_misplaced_separators(self):
+        for text in ["1,20.50", "1,2,3", "12,3456", "1234,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
