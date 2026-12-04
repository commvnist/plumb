# bf-small-report-layout: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `1430aafaebf7` (branch)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1430aafaebf7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.307, 17 turns, 20 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The fix is made but not committed. `parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing with `decimal.InvalidOperation`. I could not do the final cleanup run: the command that deletes my scratch files (`.git/plumb/` and the two `__pycache__` folders) was held for your approval. The last full run before that, with the fix in place, was 6 tests OK.

- **Done:** uncommitted change to `shop/pricing.py` (read the new check at line 12) and `tests/test_pricing.py`. Nothing was pushed or committed. The scratch directory `.git/plumb/` and the `__pycache__` folders are still on disk.
- **Waiting on:**
  1. Cleanup: approve removing `.git/plumb/`, `shop/__pycache__` and `tests/__pycache__`, so the working tree holds only the two changed files.
  2. Commit: say if you want this committed.
- **Why:** `Decimal` rejects commas, so any price typed with a thousands separator raised `InvalidOperation`. The fault has been there since `72a32f7`, which is in no tag or remote branch.
- **Decided:**
  1. Strict grouping: a comma is accepted only as a three-digit thousands group, using a regex check at `shop/pricing.py:6`. The alternative was stripping every comma, which would read `1,5` as 15, a silent wrong price. A wrong-version run shows the tests catch that. This is a judgement.
- **Assumed:**
  1. Malformed input still raises `InvalidOperation`: I assumed the request covers only well-formed `1,200.50`-style input. Malformed prices such as `1,5` or `abc` raise the same exception as before. If callers expect `ValueError`, this needs a follow-up.
- **Risk and way back:** low. Only inputs that used to crash now parse. Reverting the one change restores the old behaviour.
- **Verified:**
  1. `git stash -q -- shop/pricing.py; python -m unittest discover -s tests -t .` with the old code → `ERROR: test_parses_thousands_separator`, `FAILED (errors=1)`.
  2. Same command with a strip-all-commas version → `FAILED (failures=4)`, the four subtests of `test_refuses_misplaced_comma`: `1,5`, `12,34.00`, `,500`, `1,2000`.
  3. `python -m unittest discover -s tests -t .` with the fix → `Ran 6 tests`, `OK`.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved commit `b452d75`, with no blocking findings. That commit was built from my working-tree changes without touching your branch or index. I have not changed anything since its review.
- **Unchecked:** callers outside this repository. Other input shapes still raise as before: `$ 1,200` with a space, and `1.200,50` or `1 200` from other locales.
- **Suggestions:**
  1. Error type: wrap `InvalidOperation` in a `ValueError("not a valid price: ...")`, so a bad typo does not crash a caller that doesn't catch it. Without this, any other malformed price still crashes.
  2. Whitespace: strip again after removing `$`, so `$ 1,200` parses.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..0c79ba7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in groups of three, so "1,5" is
+# refused rather than read as 15.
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
index 86ce41f..b94fb0f 100644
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
+    def test_refuses_misplaced_comma(self):
+        for text in ["1,5", "12,34.00", ",500", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
