# bf-small-debug: main, claude-sonnet-5-5, run 1

- Plugin: plumb at `e055c92c9184` (main)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at e055c92c9184>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb, plumb-review, plumb-test, plumb-build, plumb-debug
- Ended: exit 0; cost $0.514, 15 turns, 19 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The change is uncommitted. I ran `python3 -m unittest` and all 6 tests pass.

The crash came from `parse_price` stripping only a leading `$` and handing the rest to `Decimal`, which rejects commas. The fix in `shop/pricing.py` removes commas only when they form valid thousands groups, such as `1,200.50` or `$1,234,567`. Malformed input like `1,20` is still rejected, so it can't silently turn into 120.

I added two tests in `tests/test_pricing.py`, one for valid grouping and one for rejecting misplaced commas. The grouping test fails on the old code with an `InvalidOperation` error, and a version that strips every comma fails the rejection test.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`; read `shop/pricing.py:4` first.
- **Why:** `parse_price` was added in `68c48e9`, the initial pricing commit, and no tags or remote branches contain it.
- **Assumed:** US-style commas. A European `1.200,50` still crashes as before; the request only named the US form.
- **Verified:**
  - V1: `python3 -m unittest` on the fix → 6 tests, OK.
  - V2: the same command with the old `shop/pricing.py` restored → 6 tests, FAILED (errors=1).
  - V3: `parse_price("1,200.50")` on the original code → `decimal.InvalidOperation`.
- **Reviewed:** the plumb-reviewer agent (claude-sonnet-5-5) approved the uncommitted tree with no blocking findings. It probed 6 other inputs, all with defined outcomes, and found no other callers of `parse_price`.
- **Unchecked:** the caller that takes the customer's input isn't in this repo, so I haven't confirmed it handles `InvalidOperation` for bad input.
- **Suggestions:**
  1. Locale input: if you sell in European locales, `1.200,50` still crashes. Handling it needs a locale-aware parse, which is a separate plan.
  2. Error handling: catch `InvalidOperation` where customer input enters, so bad input shows a message instead of a crash.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..4c8d465
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..90f7e8b
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c5f1561 100644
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
+    Commas are accepted only as thousands separators; anything else with a
+    comma (such as "1,20") is left for Decimal to reject.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..25d3a24
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..5f56e68
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..c4cf8a7 100644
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
+    def test_rejects_misplaced_comma(self):
+        for text in ("1,20", "12,34.5", ",100"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
