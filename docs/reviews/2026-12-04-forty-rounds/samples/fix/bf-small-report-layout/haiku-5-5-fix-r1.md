# bf-small-report-layout: fix, claude-haiku-5-5, run 1

- Plugin: plumb at `cd63da0372e7` (fix)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at cd63da0372e7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.082, 29 turns, 32 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The reviewer requested changes. I've applied all three fixes, and every wrong version I tried is now caught by a test. The changes are still uncommitted, and the reviewer has not yet seen the revised diff.

- **Done:** fix(pricing): accept comma thousands separators in parse_price (uncommitted, unpushed); no step beyond the working tree was taken
- **Read first:** shop/pricing.py:5, the `_GROUPED_AMOUNT` pattern that decides which commas are removed
- **Waiting on:** 1. Review round 2: I'll send the revised diff to the `plumb-reviewer` agent for a second round before I report it as reviewed. 2. Commit: I'll commit on your yes; I'd recommend doing so after round 2 stands.
- **Why:** shop/pricing.py:17 passed the raw string to `Decimal`, which rejects the comma in `1,200.50` with `decimal.InvalidOperation`, so every such input crashed.
- **Decided:**
  1. Signed amounts: `-1,200.50` and `+1,200` are accepted, matching the unchanged parser, which already takes `-1200.50`. Left as before, a signed grouped price would crash the same way. The alternative was to refuse signs with a clear error; I took the reading that matches plain negatives.
  2. Comma rule: commas are removed only in a proper thousands grouping. I chose this over removing every comma because `12,50` may be a decimal comma, and reading it as 1250 would silently produce a wrong price.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/g2.txt 2>&1; echo "exit=$?"` → exit=0, Ran 9 tests, OK
  - V2: the same probe of 12 inputs (`1,200.50`→1200.50, `123,456.00`→123456.00, `-1,200.50`→-1200.50, `+1,200`→1200, `1234,567`/`12,50`/`1,20.50`/`1,2000`→InvalidOperation, `-1200.50`→-1200.50, `1,200.`→1200, `$$1,200`→1200)
  - V3: wrong version, grouping of `[0-9]{1,2}` instead of `{1,3}` → exit=1, ERROR: test_parses_three_digit_leading_group
  - V4: wrong version, sign dropped from the pattern → exit=1, ERROR: test_parses_signed_thousands_separator
  - V5: wrong version, every comma stripped unconditionally → exit=1, FAILED (failures=4), all four `test_refuses_comma_that_is_not_a_thousands_separator` rows
  - V6: the earlier all-commas wrong version, failing 3 refusal rows before the new row was added (earlier run)
- **Reviewed:** plumb-reviewer, round 1, verdict request changes on the uncommitted change over c9142fa9a34c4f1e1d3d80444615075dbf817914. Its three blocking findings were applied as above; its denied mutation runs were replaced by V3–V5. Round 2 has not been sent.
- **Unchecked:** the reviewer's round 2 verdict; non-ASCII digits and locale-specific separators such as `1.200,50`; no caller beyond `parse_price` was exercised, since `grep` found none.
- **Suggestions:**
  1. Pre-existing: `Decimal(cleaned)` at shop/pricing.py:17 also accepts `NaN`, `1_000` and `1e3`, so a customer typing `NaN` gets a non-number price. A check that lets only digits, one optional fraction and grouping reach `Decimal` would refuse those; offered as its own diff, not applied.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..039e9a6 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of three digits after the first.
+_GROUPED_AMOUNT = re.compile(r"[+-]?[0-9]{1,3}(?:,[0-9]{3})+(?:\.[0-9]*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50".
+
+    Any other spelling, such as "12,50", is passed to Decimal unchanged; a comma that
+    is not a thousands separator raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_AMOUNT.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..adb81f5 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,25 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separators(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_parses_three_digit_leading_group(self):
+        self.assertEqual(pricing.parse_price("123,456.00"), Decimal("123456.00"))
+
+    def test_parses_signed_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("-1,200.50"), Decimal("-1200.50"))
+
+    def test_refuses_comma_that_is_not_a_thousands_separator(self):
+        # "12,50" may be a decimal comma; reading it as 1250 would be a silent price error.
+        for text in ("12,50", "1,20.50", "1,2000", "1234,567"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
