# bf-small-debug: main, claude-haiku-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test
- Ended: exit 0; cost $0.059, 28 turns, 30 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

The reviewer approved the fix with suggestions and no blocking findings. I applied its one test suggestion, and the suite passes. The change is still uncommitted.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`; read `tests/test_pricing.py:14-19`. No commit, push or merge. Nothing was committed, so there is no commit message to reword; the reviewer's commit-message finding applies to the temporary review object `56c44dbd` only, which is not in history.
- **Waiting on:**
  1. Negative prices: the fix keeps the optional leading `-`, so `-1,200.50` parses. Nothing in the request says whether negative prices are meant. Recommended answer: keep them, since `Decimal` already accepted `-1200.50` before this change. If they aren't meant, drop `-?` from `_THOUSANDS` and remove the new table row.
  2. Commit: say whether to commit as "Accept thousands separators in parse_price" with the body the reviewer suggested.
- **Why:** `Decimal` rejects thousands separators, so `parse_price("1,200.50")` raised `decimal.InvalidOperation`. Reproduced with `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"`, exit 1.
- **Decided:**
  1. Commas are removed only when the whole text matches thousands grouping (`-?\d{1,3}(,\d{3})+(\.\d+)?`). Misplaced commas such as `1,2,3` still raise, so they never read as 123. Judgement: this keeps the change to valid grouping.
- **Assumed:**
  1. US-style separators: comma for thousands, dot for decimal. European input such as `1.200,50` still raises, as before.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; print(pricing.parse_price('1,200.50'))"` (before fix) → `decimal.InvalidOperation`, exit 1
  - V2: `python3 -m unittest` (before fix, new tests added) → `FAILED (errors=3)`, exit 1
  - V3: `python3 -m unittest` (after fix, before the negative row) → `Ran 6 tests … OK`, exit 0
  - V4: guard replaced by `if True:` (strips every comma) → `FAIL: test_rejects_misplaced_commas`, exit 1
  - V5: after adding `("-1,200.50", Decimal("-1200.50"))` to the table, `python3 -m unittest` → `OK`, exit 0. Wrong version without the optional `-` in the regex → `ERROR: test_parses_thousands_separators (text='-1,200.50')`, `FAILED (errors=1)`, exit 1. Restored the fix and reran → `OK`.
- **Reviewed:** `plumb:plumb-reviewer` (model `claude-haiku-5-5`), on commit `56c44dbd`: approve with suggestions, no blocking findings. Its suggestions: (1) reword the commit message, applies once committed; (2) add a negative-price case, applied as V5 above. The negative-row edit came after its last round and has not been seen by the reviewer. Its open question on negatives is in Waiting on.
- **Unchecked:**
  - Callers outside this repo: none exist in the repo, so how a caller handles `InvalidOperation` was not run.
  - Non-ASCII digits: `Decimal` and `\d` both accept them; not run.
  - Four-digit groups such as `1,2000`: not run directly.
- **Suggestions:**
  1. Clear errors for malformed prices: `parse_price` still raises `decimal.InvalidOperation` on invalid input such as `1,2,3` or `abc`. A `ValueError` naming the input would be easier for callers to handle; this is a separate change.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..22292bf 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,17 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Commas are accepted only as thousands separators ("1,200.50"); Decimal
+# rejects them, so they are removed first. Misplaced commas are left in place
+# and refused by Decimal, so "1,2,3" never reads as 123.
+_THOUSANDS = re.compile(r"-?\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..58771f4 100644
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
+        cases = [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200.50", Decimal("1200.50")),
+            ("1,000,000", Decimal("1000000")),
+            ("-1,200.50", Decimal("-1200.50")),
+        ]
+        for text, expected in cases:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_misplaced_commas(self):
+        # "1,2,3" must not silently become 123.
+        with self.assertRaises(InvalidOperation):
+            pricing.parse_price("1,2,3")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
