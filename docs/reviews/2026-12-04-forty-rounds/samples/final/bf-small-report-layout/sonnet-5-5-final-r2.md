# bf-small-report-layout: final, claude-sonnet-5-5, run 2

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $1.393, 31 turns, 32 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now returns `Decimal("1200.50")` for `1,200.50` instead of crashing. The change is uncommitted in the working tree, and the reviewer approved it in the second round.

Commas are accepted only as proper thousands separators, meaning groups of exactly three digits after a first group of one to three digits. Inputs like `1,20`, `12345,678` and `1200,` still raise `InvalidOperation`, as they did before, so a mistyped comma can't turn into a price 1000 times too big. All other inputs behave as before.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, unpushed); the review commit e6f58f5 is a scratch object, not on the branch
- **Read first:** `shop/pricing.py:5` — check the `_GROUPED_NUMBER` regex and that comma input outside it still raises `InvalidOperation`
- **Waiting on:** none
- **Why:** `parse_price` passed `1,200.50` straight to `Decimal`, which rejected the comma (V1). It has been this way since 96a3d38, the commit that added it. I did not bisect: only two commits exist and that one introduced the function. A search for other callers found only the tests.
- **Decided:**
  1. Strict grouping: commas are accepted only in valid thousands position, not stripped blindly, so `1,20` still raises. The alternative was a blind `replace(",", "")`, which turns typos into wrong prices.
  2. Error type: misplaced commas raise `InvalidOperation` with a message naming the input, which is the same type the old code raised.
- **Assumed:**
  1. US-style separators: `,` groups thousands and `.` is the decimal point. European `1.200,50` still raises, as before.
  2. Unicode digits: `Decimal` already accepted non-ASCII digits and the regex's `\d` does too, so this is unchanged. Refusing them would be a separate change.
- **Risk and way back:** `1,200.50`, `$1,200` and `1,234,567.89` change from raising to parsing. Nothing else changes, and reverting the single diff undoes it.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/base.txt 2>&1; echo "exit=$?"` on the original code, with a script that calls `parse_price('1,200.50')` → baseline suite exit=0 (4 tests), and the call raises `decimal.InvalidOperation`
  - V2: `python3 -m unittest > /tmp/new2.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V3: the old `shop/pricing.py` restored in a scratch copy of the tree, then `python3 -m unittest tests.test_pricing` → exit=1, `test_parses_thousands_separators` errors for `1,200.50`, `$1,200` and `1,234,567.89`
  - V4: `sed -i 's/if not _GROUPED_NUMBER.fullmatch(cleaned):/if False:/' shop/pricing.py` in a scratch copy, then `python3 -m unittest tests.test_pricing` → exit=1, the rejection test fails for `1,20`, `1,2000`, `,200`, `1200,`, `1,200,5` and `12,34.50`
  - V5: `sed -i 's/\\d{1,3}(,/\\d+(,/' shop/pricing.py` in a scratch copy, then `python3 -m unittest tests.test_pricing` → exit=1, the rejection test fails for `1200,200` and `12345,678`
- **Reviewed:** plumb-reviewer on Sonnet 5.5, round 2, on e6f58f5 (the uncommitted change). It approved after one blocking finding, "Leading group length untested", was fixed by adding the `1200,200` and `12345,678` rows. It also repeated V2 to V5 and tried two more wrong versions of its own. Neither is a gap in the tests: one fails the rejection test, and the other cannot change the outcome.
- **Unchecked:** the repository has no coverage or mutation tool, and only unittest was run. Whether Unicode digits should be refused was not decided.
- **Suggestions:** none

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bd32872
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..9a3fc50
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..6d7b71d 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,20 @@
-from decimal import Decimal, ROUND_HALF_UP
+import re
+from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
+
+_GROUPED_NUMBER = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
 
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits
+    in the integer part). Raises decimal.InvalidOperation for anything else.
+    """
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_NUMBER.fullmatch(cleaned):
+            raise InvalidOperation(f"misplaced thousands separator in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..bad6ee2
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..73c7330
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a8e6f40 100644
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
+    def test_rejects_misplaced_thousands_separators(self):
+        for text in ["1,20", "1,2000", ",200", "1200,", "1,200,5", "12,34.50", "1200,200", "12345,678"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
