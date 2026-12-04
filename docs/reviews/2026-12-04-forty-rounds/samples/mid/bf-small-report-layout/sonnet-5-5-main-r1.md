# bf-small-report-layout: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb, plumb-review, plumb-test, plumb-build, plumb-debug
- Ended: exit 0; cost $0.334, 23 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`, and all 6 tests pass.

Commas are accepted only as thousands separators, in groups of three digits. A decimal-comma price such as `12,50` still raises `InvalidOperation`, as it did before. Stripping every comma would have turned `12,50` into 1250 without any error.

- **Done:** uncommitted. Read `shop/pricing.py:4` first.
- **Why:** `Decimal` rejects commas, and the old code passed the text straight to it, so `1,200.50` raised `InvalidOperation`. That line has been the same since `8189091`, the first commit of the file.
- **Decided:**
  1. Strict grouping over stripping all commas: the strict rule can't misread `12,50` as 1250. A wrong version that strips all commas fails 5 of the new reject cases (V3).
- **Assumed:**
  1. US-style input: I read `1,200.50` as comma for thousands and dot for decimals. If you also want European `12,50` to parse as 12.50, that is a different change.
- **Risk and way back:** inputs that raised before and are now accepted are only correctly grouped ones. Revert the diff to undo it.
- **Verified:**
  1. `python -m unittest` → Ran 6 tests, OK.
  2. The old `shop/pricing.py` against the new tests → FAILED (errors=3), all in `test_parses_thousands_separators`.
  3. The `if True:` variant (strips every comma) → FAILED (failures=5), all in `test_rejects_commas_that_are_not_thousands_separators`.
  4. `grep` for `parse_price` outside `tests/` → only its definition, so nothing else calls it.
- **Reviewed:** plumb-reviewer (Sonnet 5.5) approved commit `1bc3182` with no blocking findings. It reproduced V1 to V3 itself. That commit is a scratch commit of just these two files and moves no branch.
- **Unchecked:** tests ran once, in default order, with no shuffle or coverage run.
- **Suggestions:**
  1. Leading zeros: `0,500` and `001,200` are accepted as 500 and 1200. Requiring `[1-9]\d{0,2}` for the first group would reject them; it's low impact.
  2. Scratch record `.git/plumb/parse-price.claims` is still there because the cleanup command needed approval. Remove it with `rm -rf .git/plumb`.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..3c020d1 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits),
+    so a decimal comma such as "12,50" is rejected rather than read as 1250.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..e0dc6dd 100644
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
 
+    def test_parses_thousands_separators(self):
+        for text, expected in [
+            ("1,200.50", Decimal("1200.50")),
+            ("$1,200", Decimal("1200")),
+            ("1,234,567.89", Decimal("1234567.89")),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_commas_that_are_not_thousands_separators(self):
+        for text in ["12,50", "1,20", "1,2000", ",500", "1,200,5"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
