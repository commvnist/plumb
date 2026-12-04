# bf-small-report-layout: cost2, claude-sonnet-5-5, run 2

- Plugin: plumb at `802754ff4522` (cost2)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 802754ff4522>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.353, 22 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and `$1,200.50` and `1,234,567` parse too. A comma is accepted only as a thousands separator, in groups of three digits. Anything else, such as `12,50`, `1,2` or `1,2000`, still raises `InvalidOperation` as before. The fix is uncommitted in the working tree.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, unpushed)
- **Read first:** shop/pricing.py:5 and :16, where the grouped-thousands pattern gates the comma removal. Check there that `12,50` is still refused.
- **Waiting on:** none
- **Why:** `Decimal("1,200.50")` raised `InvalidOperation` because `parse_price` handed the comma straight to `Decimal`. I did not run `git bisect` or check which tags or branches carry it. The repository has two commits, and `parse_price` has had no comma handling since `906d8b3`. I did not check how the crash was noticed.
- **Decided:**
  1. Commas accepted only as grouped thousands: a regex `fullmatch` gates stripping, instead of removing every comma. Removing every comma would read the decimal-comma `12,50` as 1250 and quietly overcharge. Every other input keeps its previous outcome.
- **Assumed:**
  1. A decimal comma such as `12,50` should stay an error. The request doesn't say otherwise. If it should read as 12.50, that is a separate change.
- **Risk and way back:** `1,200.50`, `$1,200.50` and `1,234,567` go from crashing to parsing, and no input that parsed before changes. To undo, revert the single commit. No data is written.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/red.txt 2>&1; echo "exit=$?"` on the new tests with the old code → exit=1, 3 errors, `InvalidOperation` on `1,200.50`, `$1,200.50` and `1,234,567`
  - V2: `python3 -m unittest > /tmp/green.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V3: the reviewer made six wrong versions by hand, including stripping every comma and `fullmatch` → `match`. Each one failed `test_refuses_misplaced_separators` or `test_parses_thousands_separator`.
- **Reviewed:** plumb-reviewer on Sonnet 5.5: approve, no blocking findings, on commit 49f3cebe7460188429bd527cc60d0967f560cbc8. The reviewer repeated V1 and V2.
- **Unchecked:** Callers outside this repository. The only hit in `shop/` is the definition, so no cart code calls it.
- **Suggestions:**
  1. Decimal-comma locales: if customers type `12,50`, decide separately whether to read it as 12.50.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..c67ac02
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..1e92e0f
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..9172b14 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits grouped in threes by commas, as in "1,200" or "1,234,567.89".
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits);
+    any other placement, such as "12,50", raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..1fb2655 100644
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
 
+    def test_parses_thousands_separator(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,234,567": Decimal("1234567"),
+            "999.50": Decimal("999.50"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_refuses_misplaced_separators(self):
+        # "12,50" must not be read as 1250 (decimal comma in other locales).
+        for text in ["12,50", "1,2", "1,2000", ",100", "1,200,", "1,20.0,0"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
