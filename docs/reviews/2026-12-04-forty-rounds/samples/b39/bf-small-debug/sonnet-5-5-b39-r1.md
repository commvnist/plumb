# bf-small-debug: b39, claude-sonnet-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: none
- Ended: exit 0; cost $0.202, 21 turns, 15 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and it has had no independent review (author-checked only).

The cause was that `shop/pricing.py:7` passed the text straight to `Decimal`, which raises `InvalidOperation` on a comma.

The fix strips a comma only when it forms valid thousands grouping, such as `1,200`, `$1,200.50` or `1,234,567.89`. Any other comma input, such as `1,2` (possibly a European decimal comma), `,100` or `1,2000`, still raises `InvalidOperation` as before, so nothing gets silently mispriced.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted)
- **Read first:** `shop/pricing.py:5-20`, the grouping regex and its fullmatch guard
- **Waiting on:** none
- **Why:** customers typing a comma-grouped price hit `InvalidOperation`, because the old code only stripped `$`. I did not run a bisect or look up when this started.
- **Decided:**
  1. Strict grouping: I accept only groups of three digits. The alternative was removing every comma, which would turn `1,2` into 12.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/after.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V2: the new test run against the old `pricing.py` (via `git stash`) → exit=1, 4 errors, one per grouped input in `test_parses_thousands_separators`
  - V3: copy of the repo with the guard changed to `if True:`, then `python3 -m unittest` → exit=1, 5 failures, one per input in `test_misplaced_commas_are_still_refused`
- **Reviewed:** not run. I skipped the independent reviewer pass, so this is checked by me only.
- **Unchecked:** `shop/cart.py` was not exercised with the new parsing.
- **Suggestions:**
  1. Handle `parse_price` raising on bad input: the callers weren't checked, so a customer typing `1,2` may still crash there.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..023221b 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators (groups of three).
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Raises decimal.InvalidOperation for anything else, including commas that
+    are not thousands separators (e.g. "1,2").
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..4cd532f 100644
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
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,200": Decimal("1200"),
+            "1,234,567.89": Decimal("1234567.89"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_misplaced_commas_are_still_refused(self):
+        # "1,2" could be a European decimal comma; guessing would misprice.
+        for text in ["1,2", "12,34.50", "1,2000", ",100", "1,,200"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
