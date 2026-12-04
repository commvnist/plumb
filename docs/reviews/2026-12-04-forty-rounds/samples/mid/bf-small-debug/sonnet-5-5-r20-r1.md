# bf-small-debug: r20, claude-sonnet-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.342, 26 turns, 29 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. A comma that isn't a thousands separator, such as `1,2,3` or `1,20`, still raises `InvalidOperation` as before. The change is uncommitted. I haven't run it against a real customer flow, only the unit tests.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. No steps were taken beyond the working tree.
- **Read first:** `shop/pricing.py:15`. Check that the grouping regex accepts only groups of three digits.
- **Why:** `Decimal` doesn't accept a comma, so any grouped amount crashed with `InvalidOperation`. I confirmed this by running `1,200.50` before the fix.
  - Dropping every comma would have made `1,2,3` silently parse as 123, a wrong price, so the fix accepts commas only in groups of three.
  - The commit that introduced the fault is `6e5d8d3`, the first commit of `parse_price`; there are no tags.
  - How customers hit it in production is unknown (no alert or log is visible from here).
- **Decided:**
  1. Strict grouping: a misplaced comma raises `InvalidOperation` instead of being cleaned up. It's the same error type as before, so callers see nothing new.
- **Risk and way back:** inputs with grouped commas go from crash to a parsed price. Everything else behaves as before, and reverting the diff restores the old behaviour.
- **Verified:**
  - V1: `python3 -m unittest` before the fix → the new `test_parses_thousands_separator` failed with `InvalidOperation`, 1 error in 6 tests.
  - V2: `python3 -m unittest -v` after the fix → Ran 6 tests, OK.
  - V3: the same run with the grouping check replaced by `if False:`, in a scratch copy → `test_rejects_misplaced_thousands_separator` failed on all five malformed inputs with "InvalidOperation not raised".
- **Reviewed:** the plumb-reviewer agent, on Sonnet 5.5, approved with suggestions and no blocking findings. It judged a temporary commit (`133b9e9`) that holds the same content as the working tree.
- **Unchecked:** callers outside this repository. Inside it only the tests call `parse_price`.
- **Suggestions:**
  1. Negative or non-ASCII input: `-1,200` is rejected while `-1200` parses, and Unicode digits are accepted with commas as they already are without. Neither matters unless customers type negative prices or non-ASCII digits.
  2. Locale: European-style input like `1.200,50` still raises `InvalidOperation`. Supporting it needs a decision on which locale to expect.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..77d5cb4
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..7d0a6de
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..33cfed6 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,21 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+# Comma-grouped digits in threes, e.g. "1,200" or "1,234,567.5".
+_GROUPED_AMOUNT = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits).
+    Raises decimal.InvalidOperation for any other malformed text.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_AMOUNT.fullmatch(cleaned):
+            raise InvalidOperation(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..88408de
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..e8df2ad
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..201a3d0 100644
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
+    def test_rejects_misplaced_thousands_separator(self):
+        for text in ("1,2,3", "1,20", ",100", "1,200,", "12,34.50"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
