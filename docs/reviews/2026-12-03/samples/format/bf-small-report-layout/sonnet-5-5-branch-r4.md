# bf-small-report-layout: branch, claude-sonnet-5-5, run 4

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.335, 23 turns, 27 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

- **Done:** uncommitted. Read `shop/pricing.py:11-20` first. No steps were taken beyond the working tree.
- **Waiting on:**
  1. Decimal-comma customers: should an input like "1,234" be refused? If the shop has European customers who type "1,234" meaning 1.234, they would now get a price 1000 times too high instead of a crash. I recommend confirming the shop is dot-decimal only. Otherwise reject comma-grouped inputs that have no fraction. That would be a small follow-up change.
  2. Commit: do you want me to commit this? It needs your yes.
- **Why:** `parse_price` passed the typed text straight to `Decimal`, which rejects commas with `InvalidOperation` (V1). I did not trace which commit introduced it or which releases carry it. `git log` shows only two commits, and `parse_price` has had no comma handling since it was first written.
- **Decided:**
  1. Strict grouping: a comma is accepted only as a thousands separator in groups of three digits (`shop/pricing.py:7`). The alternative was stripping every comma, which would turn "1,2" into 12. The test run in V3 shows that version fails.
  2. Bad input keeps its error: malformed commas still raise `InvalidOperation`, as other unparseable input already does. I did not switch to `ValueError`, because that would change behaviour callers may rely on.
- **Assumed:**
  1. Comma means thousands: the example "1,200.50" supports this reading. If decimal commas are also typed, "1,50" still raises as before.
- **Risk and way back:** "1,234" used to raise and now parses as 1234 (Waiting on 1). Reverting the commit restores the old behaviour, and no data is written.
- **Verified:**
  1. `python3 -m unittest` before the fix, with the new test added → 3 errors in `test_parses_thousands_separator` (`InvalidOperation`), 6 tests run.
  2. `python3 -m unittest` after the fix → Ran 6 tests, OK.
  3. Wrong version with the grouping check replaced by `if True:` (strip every comma) → 4 failures in `test_rejects_misplaced_thousands_separator`, on `1,2`, `12,34`, `1,2000` and `,100`.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved with suggestions in round 1, on commit d7b5b26b7f42beac7eff0ff674cb55cce5e0259e. That commit was a temporary object containing only these two files. Nothing has changed since. It found no blocking issues and re-ran V1–V3 independently.
- **Unchecked:** callers outside this repository, and whether production input is ever locale-formatted.
- **Suggestions:**
  1. Digit class: use `[0-9]` in `_THOUSANDS`, because `\d` also matches non-ASCII digits. `Decimal` already accepted those digits before this change.
  2. Test gaps: the reject table does not cover a trailing "." or a fraction after a separator. They behave sensibly today.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..9a07fd8 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,20 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other placement raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    whole, point, fraction = cleaned.partition(".")
+    if _THOUSANDS.fullmatch(whole):
+        whole = whole.replace(",", "")
+    return Decimal(whole + point + fraction)
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..866da5b 100644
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
+        for text, expected in [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ["1,2", "12,34", "1,2000", ",100", "1.200,50"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
