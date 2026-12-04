# bf-small-report-layout: final, claude-haiku-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-build, plumb:plumb-debug
- Ended: exit 0; cost $0.168, 30 turns, 42 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and `$ 1,200.50` works too. The suite passes (8 tests). The change is uncommitted, and the independent review approved it with one open question for you.

- **Done:** fix(pricing): accept thousands separators in grouped prices (uncommitted, unpushed)
- **Read first:** shop/pricing.py:5 (the grouping pattern) and shop/pricing.py:13–15 (strip, then the grouped-comma removal)
- **Waiting on:**
  1. Signed grouped amounts: `-1,200.50` and `+1,200` still raise, while `-3` and `+3` parse today. Should a grouped amount accept a sign like the plain form? Recommendation: yes, to match the plain form. Say so and I'll add it with tests, or tell me to commit the change as it is.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects commas, so `"1,200.50"` raised `decimal.InvalidOperation` (reproduced before the fix).
- **Decided:**
  1. Strict grouping: commas are removed only when the whole value is groups of three digits after the decimal-free part (`1,200`, `1,234,567.89`). Anything else with a comma still raises `InvalidOperation`, as before. The alternative was removing all commas, which would turn `1,20.50` into 120.50 silently. I rejected it because it misreads a malformed price.
  2. The `$` and surrounding space are stripped before the grouping check, so `$ 1,200.50` is accepted. Plain `$ 3` already parsed before, so this matches it.
- **Assumed:**
  1. The comma is the thousands separator, as in the request's example. A European-style `1.200,50` is not handled and still raises `InvalidOperation`. If customers type that form, the parser needs a locale decision.
- **Risk and way back:** Inputs with a valid comma grouping now parse instead of raising: `1,200.50`, `$ 1,200.50`, `$1,234,567`. Everything else keeps its old outcome, including mis-grouped commas and `1.200,50`. Nothing is stored or sent, so undo is reverting the uncommitted change.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/w/final.txt 2>&1; echo "exit=$?"` → exit=0, Ran 8 tests, OK
  - V2: before the fix, the new parsing tests failed: `python3 -m unittest > /tmp/w/red.txt 2>&1; echo "exit=$?"` → exit=1, ERROR in test_parses_thousands_separator and test_parses_thousands_separator_with_dollar_sign
  - V3: wrong version, unbounded leading group (`[0-9]+(,[0-9]{3})+`), in a scratch copy → exit=1, FAIL on text='1234,567'
  - V4: wrong version, `.match` instead of `.fullmatch`, in a scratch copy → exit=1, FAIL on text='1,2001'
  - V5: wrong version, any group length (`(,[0-9]+)+`), in a scratch copy → exit=1, FAIL on text='1,20.50' and text='1,2001'
  - V6: wrong version, dropping the second `.strip()` (so `$ 1,200.50` crashes again), in a scratch copy → exit=1, ERROR in test_parses_thousands_separator_after_dollar_and_space
- **Reviewed:** plumb-reviewer agent on Haiku 5.5, uncommitted change over HEAD b242922, judged as af5a53a. Round 1 requested changes (the refusal test missed mis-grouped commas, and `$ 1,200.50` still crashed); both were fixed and round 2 approved with suggestions. The sign question is still open.
- **Unchecked:**
  - Signed grouped amounts and European formats were probed, not tested.
  - No coverage tool was found, so changed-line coverage was not measured.
  - No other callers of `parse_price` exist in the repo, per a search; callers outside it are unknown.
- **Suggestions:**
  1. Malformed input still raises a bare `decimal.InvalidOperation`, which a customer-facing caller will see as a crash. Wrapping it in a `ValueError` that names the input would give the customer a message they can act on. This changes an error type, so it should be its own diff.
  2. Add a note to CONTRIBUTING.md or the docstring that commas are read only as thousands separators, so future callers know European-format input is refused.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..454a387 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators only in groups of three, e.g. "1,200.50".
+_THOUSANDS_GROUPED = re.compile(r"[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Any other use of a comma is refused by Decimal, as before.
+    """
+    cleaned = text.strip().lstrip("$").strip()
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e0b710c 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,21 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separator_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_parses_thousands_separator_after_dollar_and_space(self):
+        self.assertEqual(pricing.parse_price("$ 1,200.50"), Decimal("1200.50"))
+
+    def test_refuses_misplaced_thousands_separator(self):
+        for text in ["1,20.50", "1234,567", "1,2001"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
