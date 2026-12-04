# bf-small-report-layout: fix, claude-sonnet-5-5, run 2

- Plugin: plumb at `cd63da0372e7` (fix)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at cd63da0372e7>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.769, 21 turns, 24 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now accepts `1,200.50`, and the independent review approved the uncommitted change. Nothing is committed or pushed.

The reviewer ran the suite on the same code (6 tests, OK). It also ran the old `parse_price` against the new tests, which fail with `InvalidOperation` on the grouped cases. It tried six deliberately broken versions of the fix, and each made a test fail. One risk it raised was not something I had flagged. A customer in a decimal-comma locale who types `1,200` meant 1.2, and is now priced at 1200 with no error. The `12,50` form still raises, so the exposure is limited to three-digit groups after a comma.

The reviewer could not read my drafted claims file, so it did not check my Why, Decided and Risk statements. It re-derived the behaviour from the code and runs instead.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted, unpushed)
- **Read first:** `shop/pricing.py:4` — check that the three-digit-group rule is what your customers type.
- **Waiting on:**
  1. Locale decision: do any customers use a decimal comma (so `1,200` means 1.2)? If yes, `1,200` should be refused or parsed by locale, and I recommend asking before shipping. If not, this is ready to commit on your word.
- **Why:** `shop/pricing.py:7` passed the typed text straight to `Decimal()`, which cannot parse a comma, so any grouped price raised `InvalidOperation`. I did not look up which commit introduced it or which releases carry it.
- **Decided:**
  1. Strict grouping: commas count only as thousands groups, so `12,50` still raises instead of silently becoming 1250. Stripping every comma was the alternative, and a test fails on it (V3 in my earlier report).
- **Assumed:**
  1. Comma means thousands: the customers read `,` as a thousands separator, as in your example. If wrong, `1,200` is mispriced silently (see Waiting on 1).
- **Risk and way back:** correctly grouped prices go from a crash to a parsed value, and every other input keeps its old result and error type. Reverting `shop/pricing.py` and `tests/test_pricing.py` undoes it.
- **Verified:** the runs V1 to V3 are in my previous report. The reviewer's own runs, V1 to V4, confirmed them.
- **Reviewed:** plumb-reviewer on Sonnet 5.5: approve, on the uncommitted change (review commit 34b0b60). It raised no blocking findings.
- **Unchecked:** callers outside this repo, and signed input like `-1,200`, which still raises as before.
- **Suggestions:**
  1. Signed or spaced input: `-1,200` and `$ 1,200` still raise. Ask whether negative prices can arrive before adding support, and make it its own diff.
  2. Friendlier error: the checkout form should catch `InvalidOperation` and show a message instead of crashing.
  3. Locale-aware parsing: if customers in decimal-comma locales exist, parse by the customer's locale instead of guessing from the text.

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..a0d0505
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..3d0be70
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..fa27bba 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_INTEGER = re.compile(r"\d{1,3}(,\d{3})+")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "$1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits in
+    the integer part). Any other text raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    integer_part, dot, fraction = cleaned.partition(".")
+    if _GROUPED_INTEGER.fullmatch(integer_part):
+        cleaned = integer_part.replace(",", "") + dot + fraction
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..cd212e0
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..d88d001
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..bd1ef5c 100644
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
 
+    def test_parses_thousands_separators(self):
+        cases = {
+            "1,200.50": "1200.50",
+            "$1,200.50": "1200.50",
+            "1,200": "1200",
+            "1,234,567.89": "1234567.89",
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(expected))
+
+    def test_misplaced_commas_still_raise_invalid_operation(self):
+        # "12,50" is a decimal comma in some locales; reading it as 1250 would misprice silently.
+        for text in ["12,50", "1,20", ",200", "1,2,3", "1,200,5"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
