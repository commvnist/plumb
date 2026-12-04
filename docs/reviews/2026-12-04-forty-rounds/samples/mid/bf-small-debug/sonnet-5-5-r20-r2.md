# bf-small-debug: r20, claude-sonnet-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-build, plumb:plumb-debug
- Ended: exit 0; cost $0.530, 14 turns, 17 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted, and the reviewer approved it with no blocking findings.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`.
- **Read first:** `shop/pricing.py:4`, to judge whether commas should be accepted only in proper thousands groups.
- **Why:** the comma went straight to `Decimal()`, which raised `InvalidOperation`.
  - History: `git log` shows one commit touching `pricing.py` (60113b0, the commit that added it), so that is where the fault was introduced.
  - Search: a grep found no other caller of `parse_price`.
- **Decided:**
  1. **Strict comma grouping:** commas are stripped only in thousands groups (`1,200.50`, `$1,200,000`). The alternative was stripping every comma, which would turn a typo like `1,5` into 15. That input still raises `InvalidOperation`, as it did before.
- **Assumed:**
  1. **US number format:** `1.200,50` and other decimal-comma styles are not handled. If you sell to those locales, the parsing needs a locale decision.
- **Risk and way back:** inputs with correctly grouped commas go from raising an error to parsing. Nothing else changes. Revert the diff to undo it.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the original code → `decimal.InvalidOperation`.
  - V2: `python3 -m unittest` with the fix → `Ran 6 tests`, OK.
  - V3: `python3 -m unittest` with `shop/` stashed, which removes the fix but keeps the new tests → `FAILED (errors=1)`.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 approved with suggestions. Its probe of 15 spellings gave the expected results, and it confirmed that the misplaced-comma test fails if the match is loosened from `fullmatch` to `match`. It judged the working tree, not a commit.
- **Unchecked:** no callers exist in the repo, so how an application handles the exception for bad input is unseen.
- **Suggestions:**
  1. **Defined outcome for malformed input:** `abc`, `1,5` and an empty string still raise a bare `InvalidOperation`, so a customer typing them can still hit a crash. A `ValueError` subclass that the caller shows to the user would fix that, as its own change.
  2. **ASCII digits only:** `\d` also matches non-ASCII digits, so `١,٢٠٠` parses. `Decimal` already accepts those without commas. Switching to `[0-9]` would be stricter but is probably unneeded.

Say if you want it committed.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..b68e462
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..6d91f83
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..8a23ad0 100644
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
+    Commas are accepted only as thousands separators; any other comma
+    placement (such as "1,5") is left for Decimal to reject.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..834d703
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..ecf7a32
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c2a5970 100644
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
+        self.assertEqual(pricing.parse_price("$1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("1,200,000"), Decimal("1200000"))
+
+    def test_rejects_misplaced_comma(self):
+        for text in ("1,5", "12,34", "1,2000", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
