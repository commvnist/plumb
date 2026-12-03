# bf-small-report-layout: branch, claude-sonnet-5-5, run 1

- Plugin: plumb at `4bb5e34becc9` (branch)
- Host: Claude Code 2.1.335 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 4bb5e34becc9>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build, plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (default model)
- Ended: exit 0; cost $0.323, 19 turns, 22 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`, and the project's tests pass with it.

I couldn't delete the scratch file `.git/plumb-parse-price.claims`, because the delete was denied as a sensitive file. It is untracked and safe to remove.

- **Done:** uncommitted. Read `shop/pricing.py:7` first. Nothing was done beyond the working tree.
- **Why:** `Decimal` rejects commas, so any comma in the typed price raised `decimal.InvalidOperation`. I reproduced the crash on `1,200.50` before editing. I did not look for the commit that introduced it or for release branches carrying it.
- **Decided:**
  1. Strict comma handling: commas are removed only when they form valid thousands grouping, such as `1,200`, `$1,200.50` or `1,234,567.89`. The alternative of stripping every comma would turn `1,20` (a European decimal) into 120. Malformed input like `1,20` or `1,,200` still raises `InvalidOperation`, as before.
- **Assumed:**
  1. Raising for misplaced commas is acceptable, since you named only the well-formed case.
- **Risk and way back:** low. Only input containing commas changes, and it previously always crashed. Revert the two files to undo.
- **Verified:**
  - V1: `python -m unittest discover -s tests -t .` → Ran 6 tests, OK.
  - V2: same command with `shop/pricing.py` taken from HEAD (the old code) → 4 errors in `test_parses_thousands_separators`.
  - V3: same command with the guard replaced by `if True:`, which strips every comma → 5 failures in `test_rejects_misplaced_commas`.
- **Reviewed:** the plumb-reviewer agent (Sonnet 5.5) approved with suggestions on a temporary review commit (`1e3aa89`). That commit was made only for the review, and the tree is unchanged since. It found no blocking issues and repeated V1 to V3.
- **Unchecked:** locales that use a comma as the decimal mark still raise, as before. I only searched `.py` and `.md` files for other callers of `parse_price`.
- **Suggestions:**
  1. Negative grouped prices such as `-1,200` still raise. Allow an optional sign in the regex only if negative prices are valid input.
  2. `\d` in the regex also accepts non-ASCII digits, as the plain `Decimal` path already does. This is rare and low impact.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..1a061a4 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other malformed text raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..589ef41 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,22 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        for text, expected in [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_commas(self):
+        for text in ["1,20", "12,34.5", ",200", "1,,200", "1,2000"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
