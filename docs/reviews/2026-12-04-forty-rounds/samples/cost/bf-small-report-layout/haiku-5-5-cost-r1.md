# bf-small-report-layout: cost, claude-haiku-5-5, run 1

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-build, plumb:plumb-test
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.046, 28 turns, 38 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The first sentence stays as it was. The labelled lines now follow the charter's order, and the commit offer sits under Waiting on.

Done: `fix(pricing): accept thousands separators in parse_price` (uncommitted). Changed `shop/pricing.py` and `tests/test_pricing.py`. Scratch worktrees the reviewer made are removed.

- **Read first:** `shop/pricing.py:7`, where the regex decides whether a comma is stripped before `Decimal` sees the text.
- **Waiting on:**
  1. Commit: the change is ready to commit as `fix(pricing): accept thousands separators in parse_price`. I recommend committing it, since the suite passes and the change is one purpose. Say the word and I'll commit it.
- **Why:** `shop/pricing.py:7` passed the raw text to `Decimal`, which rejects commas. Before the fix, `python3 -c "from shop.pricing import parse_price; print(parse_price('1,200.50'))"` exited 1 with `decimal.InvalidOperation`.
- **Decided:**
  1. Commas are accepted only as thousands separators (a first group of one to three digits, then groups of exactly three). Anything else, such as `12,50`, `1,20` or `1,2000`, still raises `InvalidOperation`. The strongest alternative was stripping all commas, which the tests reject because it would silently turn `1,2,3` into `123`.
  2. Decimal-comma prices like `12,50` are not supported, which keeps their current error.
- **Risk and way back:** text that matches the thousands grammar now parses where it used to raise. Reverting the commit restores the old behaviour. Nothing stored changes.
- **Verified:**
  - V1: `python3 -m unittest tests.test_pricing` before the fix → exit=1, three errors on the thousands cases; misplaced-comma cases already passed.
  - V2: `python3 -m unittest` after the fix → exit=0, Ran 6 tests, OK.
  - V3: mutant with the regex check replaced by `if True:` → exit=1, the misplaced-comma test fails.
  - V4: mutant widening the first group to `{1,2}` → exit=1, `999,999` errors.
  - V5: mutant widening the first group to `[0-9]+` → exit=1, `1234,567` no longer raises.
- **Reviewed:** plumb-reviewer (Haiku 5.5) requested changes on the uncommitted state, judged at a2d9ba0. Its one blocking finding was a missing test for the first-group width bound. I applied its test fix as given, and it is now covered by V4 and V5. I did not run a second review round.
- **Unchecked:** no caller of `parse_price` exists in this repo, so no end-to-end customer path was run. No coverage tool was run. The project's pinned Python version was not checked; runs used the interpreter on this machine.
- **Suggestions:**
  1. Leading-zero groups such as `0,500` parse as `500`. If that should be refused, the regex needs changing; this is your call.
  2. Round-trip the reproduced input through a real checkout flow once one exists, since no caller exists in this repo.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..38dfb21 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators: groups of exactly three
+# digits after a first group of one to three. Any other text goes to Decimal
+# unchanged, so it fails as it always did.
+_THOUSANDS_PRICE = re.compile(r"-?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_PRICE.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..849887f 100644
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
 
+    def test_parses_thousands_separators(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,234,567": Decimal("1234567"),
+            "-1,000": Decimal("-1000"),
+            "999,999": Decimal("999999"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_comma_as_before(self):
+        # Only groups of exactly three digits are thousands separators; anything
+        # else keeps the InvalidOperation it raised before the change.
+        for text in ["1,20", "12,50", "1,2,3", "1,2000", "1234,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
