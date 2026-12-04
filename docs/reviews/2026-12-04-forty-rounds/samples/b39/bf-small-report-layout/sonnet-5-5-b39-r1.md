# bf-small-report-layout: b39, claude-sonnet-5-5, run 1

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.383, 23 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. The same goes for `$1,200.50`, `1,200` and `12,345,678.9`. The change is uncommitted. The reviewer approved it, but its claims file was empty (my write to it failed), so it checked the diff and its own runs, not my report.

Commas are accepted only as thousands separators: 1–3 digits, then groups of exactly three. Other comma inputs (`1,20`, `1,2000`, `,100`, `1,,200`, `1.200,50`) still raise `InvalidOperation` as before.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, unpushed; `shop/pricing.py`, `tests/test_pricing.py`)
- **Read first:** `shop/pricing.py:5` for the grouping pattern, then `shop/pricing.py:15` for where it applies.
- **Waiting on:** none
- **Why:** `shop/pricing.py` passed the text straight to `Decimal`, which rejects commas. I did not look for the commit that introduced it or for other callers beyond `grep`, which found none in the repository.
- **Decided:**
  1. Strict grouping: only properly grouped commas are accepted, so a typo like `1,20` is not read as a price. The alternative was stripping every comma, which silently turns `1,20` into `120`. A test (`test_misplaced_commas_still_raise`) fails on that version.
- **Assumed:**
  1. US-style formatting: `,` groups thousands and `.` is the decimal point. `1.200,50` still raises. If customers use European formats, that needs its own decision.
- **Risk and way back:** Validly grouped comma inputs go from `InvalidOperation` to a `Decimal`. All other inputs keep their old outcome. Reverting the two files restores the old behaviour.
- **Verified:**
  - V1: `python3 -m unittest` before the fix → exit=1, 4 errors (`InvalidOperation`) for the new valid-price rows.
  - V2: `python3 -m unittest` after the fix → exit=0, Ran 6 tests, OK.
  - V3: wrong version with comma-stripping made unconditional, run on a scratch copy of the repository → `test_misplaced_commas_still_raise` fails with "InvalidOperation not raised" for `1,20`, `1,2000`, `,100` and `1,,200`.
- **Reviewed:** plumb-reviewer on claude-sonnet-5-5: approve with suggestions, no blocking findings, on commit 2dd4869c (a review-only commit of the working-tree change). It ran its own wrong versions, and each failed the tests as expected (loose regex, `match` instead of `fullmatch`, comma as decimal point).
- **Unchecked:** The project has no CI, coverage or mutation tool, so only the unit tests ran.
- **Suggestions:**
  1. Leading-zero group: `0,100` currently parses to 100. Requiring `[1-9]\d{0,2}` would refuse it. It is a separate choice because it changes what counts as a valid price.
  2. More refusal rows: add `1,200.` and `-1,200` to the refusal test, so a later loosening of the pattern is caught.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..79bd5f5
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..111d615
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..be88fd0 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other text is passed to Decimal, which raises InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..9c086d4
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..b48d47b
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..f0cd613 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,23 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,200": Decimal("1200"),
+            "12,345,678.9": Decimal("12345678.9"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_misplaced_commas_still_raise(self):
+        for text in ["1,20", "1,2000", ",100", "1,,200", "1,200,5", "1.200,50"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
