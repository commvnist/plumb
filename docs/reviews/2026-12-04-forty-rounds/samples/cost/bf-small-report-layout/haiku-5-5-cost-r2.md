# bf-small-report-layout: cost, claude-haiku-5-5, run 2

- Plugin: plumb at `1c1da615bf35` (cost)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at 1c1da615bf35>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-haiku-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.041, 27 turns, 33 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50`, `$1,234,567` and `$ 1,200.50`. Malformed grouping still raises `InvalidOperation`, as before. The change is uncommitted, and the independent review approves it with one non-blocking suggestion.

- **Done:** nothing committed. The working tree has the change in `shop/pricing.py` and `tests/test_pricing.py`.
- **Read first:** `shop/pricing.py:10-12` is where the parse now strips the dollar sign and surrounding space, then removes commas only from complete three-digit groups.
- **Waiting on:** 1. Commit: a yes to commit those two files as one commit, `fix(pricing): accept thousands separators in customer prices`. The commit would carry no AI attribution line, per the project's neutral-message rule; say if you want one added.
- **Why:** `parse_price` passed text containing commas to `Decimal`, which rejects them. Before the fix, `parse_price("1,200.50")` and `parse_price("$ 1,200.50")` both raised `InvalidOperation`.
- **Decided:** malformed grouping keeps raising `InvalidOperation`, not `ValueError`, to keep the existing error for other bad input. Comma stripping is limited to valid three-digit groups; stripping all commas would accept `1,20` as 120.
- **Verified:**
  - Baseline: `python3 -m unittest > /tmp/out_base.txt 2>&1; echo "exit=$?"` → exit=0, Ran 4 tests, OK.
  - Fixed: `python3 -m unittest -v > /tmp/out_r2.txt 2>&1; echo "exit=$?"` → exit=0, Ran 8 tests, OK.
  - Wrong version (HEAD's `shop/pricing.py`): three thousands-separator tests ERROR.
  - Wrong version (second `strip()` removed): `test_parses_thousands_separators_with_space_after_dollar_sign` ERRORs.
  - Wrong version (comma check forced on): `test_refuses_malformed_thousands_grouping` FAILs for `1,20`, `12,34.5`, `1,2000` and `,500`.
  - Reviewer (round 2, on commit 95089cc3): suite passes from a clean export, and the same wrong versions fail as above.
- **Reviewed:** plumb-reviewer on Haiku 5.5, round 2: approve with suggestions, on commit 95089cc3ed6ab1770b2a94881ea6abd3f0d678fa. Round 1's Blocking finding (the space after the dollar sign) is fixed and covered by a test.
- **Unchecked:**
  - The reviewer found no claims file, so the author's own record was not checked against it.
  - Negative grouped prices (`-1,200`) still raise `InvalidOperation`, while `-3` parses. This is not in the request's class.
  - Non-ASCII digits were not run.
  - The European form (`1.200,50`) is not handled; the request names only the US form.
- **Suggestions:** 1. Negative grouped prices: allow an optional leading `-` in the grouping pattern so `-1,200` matches `-3`'s behaviour. Skipped because the request does not name signed prices; it prevents an inconsistency for any customer who enters a negative price.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..95428e9 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,15 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Thousands separators are accepted only in complete groups of three digits.
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
-    cleaned = text.strip().lstrip("$")
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
+    cleaned = text.strip().lstrip("$").strip()
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..6d0bb5a 100644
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
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_thousands_separators_with_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_parses_thousands_separators_with_space_after_dollar_sign(self):
+        self.assertEqual(pricing.parse_price("$ 1,200.50"), Decimal("1200.50"))
+
+    def test_refuses_malformed_thousands_grouping(self):
+        for text in ["1,20", "12,34.5", "1,2000", ",500"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
