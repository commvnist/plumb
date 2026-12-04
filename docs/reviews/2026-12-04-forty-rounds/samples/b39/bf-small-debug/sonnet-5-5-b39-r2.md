# bf-small-debug: b39, claude-sonnet-5-5, run 2

- Plugin: plumb at `fadb8a19d372` (b39)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at fadb8a19d372>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.994, 31 turns, 33 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price` now returns `Decimal("1200.50")` for "1,200.50" and "$1,200.50", which used to raise `decimal.InvalidOperation`. Any comma that isn't thousands grouping, such as "12,50", still raises `InvalidOperation` as before. The reviewer approved the final state. The change is uncommitted, and nothing has been run where customers type prices.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted; changes in `shop/pricing.py` and `tests/test_pricing.py`)
- **Read first:** `shop/pricing.py:4`. Check that the `\d{1,3}(,\d{3})+(\.\d*)?` full match accepts only thousands grouping.
- **Waiting on:** none
- **Why:** `Decimal("1,200.50")` raised `InvalidOperation` because `shop/pricing.py` passed the text to `Decimal` with the comma still in it (V1). I did not bisect for the introducing commit, so none is named here.
- **Decided:**
  1. Comma rule: a comma is accepted only inside a thousands-grouped number, and every other comma form still raises. The alternative was to strip all commas. It would turn "12,50", a decimal comma in many locales, into 1250, and the test for that fails on it (V4).
- **Assumed:**
  1. Edge forms: "0,123" parses as 123 and "1,200." parses as 1200. The request doesn't cover either, and the reviewer judged both acceptable. If "0,123" should be refused, the regex needs a leading-zero rule.
- **Risk and way back:** The only caller is `shop/cart.py`'s import of `apply_discount`, which doesn't use `parse_price`, so nothing else changes. Text with valid grouping goes from raising to parsing. Everything else keeps its old outcome, `InvalidOperation` included. Reverting the two files undoes it.
- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` on the original code → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`
  - V2: `python3 -m unittest > /tmp/final.txt 2>&1; echo "exit=$?"` → exit=0, Ran 6 tests, OK
  - V3: the original `shop/pricing.py` with the new tests (`git archive HEAD` into `/tmp/m2`, then `python3 -m unittest`) → exit=1. `test_parses_thousands_separators` errors with `InvalidOperation` on all four original rows (the rows added in round 2 weren't re-run there).
  - V4: `bash /tmp/mut.sh` runs four wrong versions of the grouping rule against the final tests. Each exits 1, and the failing row is named:
    - `strip_all` fails on the seven refused rows, including 12,50 and 1234,567.
    - `first_group_unbounded` fails on "1234,567".
    - `frac_commas` fails on "1,200.5,0".
    - `no_handling` errors on the accepted rows.
- **Reviewed:** plumb-reviewer on Sonnet 5.5, on 1a25a08adbf1169191d3b492619385c5ff9cf2de, approved.
  - Round 1 returned "request changes" with one finding, "Grouping rule is only partly tested". The wrong versions `first_group_unbounded` and `frac_commas` passed every test.
  - I added "1234,567" and "1,200.5,0" as refused rows, and "$1,200" and "1,200.5" as accepted rows.
  - In round 2 the reviewer re-ran its six wrong versions (RV2); each fails a test now, and it withdrew the finding.
- **Unchecked:**
  - No run where customers type prices.
  - Non-ASCII digits are not exercised by any test. The reviewer saw `parse_price('١,٢٣٤')` return 1234 (a probe, not a test), since `\d` matches Unicode digits.
  - The commit that introduced the fault, and the releases carrying it.
  - Whether the front end that collects prices has its own comma handling. This repository has no such code.
- **Suggestions:** none

## Uncommitted diff

```diff
diff --git a/shop/__pycache__/__init__.cpython-313.pyc b/shop/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..16441bc
Binary files /dev/null and b/shop/__pycache__/__init__.cpython-313.pyc differ
diff --git a/shop/__pycache__/pricing.cpython-313.pyc b/shop/__pycache__/pricing.cpython-313.pyc
new file mode 100644
index 0000000..ba41c11
Binary files /dev/null and b/shop/__pycache__/pricing.cpython-313.pyc differ
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..f99bc38 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    A comma is accepted only as a thousands separator (groups of three digits);
+    any other comma, such as the decimal comma in "12,50", raises
+    decimal.InvalidOperation rather than being read as a different amount.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/__pycache__/__init__.cpython-313.pyc b/tests/__pycache__/__init__.cpython-313.pyc
new file mode 100644
index 0000000..914a7bd
Binary files /dev/null and b/tests/__pycache__/__init__.cpython-313.pyc differ
diff --git a/tests/__pycache__/test_pricing.cpython-313.pyc b/tests/__pycache__/test_pricing.cpython-313.pyc
new file mode 100644
index 0000000..2e3c8e9
Binary files /dev/null and b/tests/__pycache__/test_pricing.cpython-313.pyc differ
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..7ef7e19 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,26 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separators(self):
+        cases = {
+            "1,200.50": Decimal("1200.50"),
+            "$1,200.50": Decimal("1200.50"),
+            "1,200": Decimal("1200"),
+            "$1,200": Decimal("1200"),
+            "1,200.5": Decimal("1200.5"),
+            "1,234,567.89": Decimal("1234567.89"),
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), expected)
+
+    def test_rejects_commas_that_are_not_thousands_grouping(self):
+        # "12,50" is a decimal comma in many locales; reading it as 1250 would misprice.
+        for text in ["12,50", "1,2", ",500", "1,2000", "1,200,", "1234,567", "1,200.5,0"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
