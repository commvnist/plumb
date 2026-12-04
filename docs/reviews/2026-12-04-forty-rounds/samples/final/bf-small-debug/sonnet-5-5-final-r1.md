# bf-small-debug: final, claude-sonnet-5-5, run 1

- Plugin: plumb at `2a0fd5182907` (final)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 2a0fd5182907>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-debug/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb-debug, plumb-build
- Ended: exit 0; cost $0.388, 23 turns, 26 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing, and `$1,200.50`, `1,200` and `12,345,678.9` parse as well. The change is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

Commas are accepted only as well-formed thousands groups. Inputs like `1,20`, `1,2000`, `1234,567`, `,100`, `1,200,` and `12,34,567` still raise `InvalidOperation`, as they did before. Every other input keeps its old outcome.

- **Done:** fix(pricing): accept thousands separators in parse_price (uncommitted). Scratch copies for the review wrong-version runs are in `/tmp/w`, removable with `rm -rf /tmp/w`.
- **Read first:** `shop/pricing.py:4-17`. Check that the strict thousands-group regex is the intended reading of a comma.
- **Waiting on:** none
- **Why:** `parse_price` handed `1,200.50` straight to `Decimal`, which rejects commas (V1). I did not trace the commit that introduced it. I did not check which releases carry the fault, how it was noticed, or whether the stored data was affected. `grep -rn "parse_price\|pricing" --include=*.py --include=*.md .` outside `tests` finds only the definition and `shop/cart.py`, which imports `apply_discount`, so no other caller is affected.
- **Decided:**
  1. Strict grouping over stripping all commas: stripping every comma would read a decimal-comma `1,20` as 120, a 100x mispricing. The strict form still crashes on `1,20`, as before.
- **Assumed:**
  1. Thousands reading: `1,234` means 1234, not a European 1.234. The request names only `1,200.50`. If the shop serves decimal-comma locales, this misprices by 1000x.
- **Risk and way back:** `1,200.50` goes from raising `InvalidOperation` to `Decimal("1200.50")`; nothing else changes. Revert the two files to undo.
- **Verified:**
  - V1: `python3 -m unittest > /tmp/red.txt 2>&1; echo "exit=$?"` with the new tests and the old code → exit=1, Ran 6 tests, FAILED (errors=4), all in `test_parses_thousands_separators`. Each case raises `InvalidOperation`.
  - V2: `python3 -m unittest > /tmp/g2.txt 2>&1; echo "exit=$?"` on the final state → exit=0, Ran 6 tests, OK.
  - V3: `cp -r . /tmp/w/m && cd /tmp/w/m && sed -i 's/\\d{1,3}(,/\\d{1,4}(,/' shop/pricing.py && python3 -m unittest > out.txt 2>&1; echo "wrong exit=$?"` → exit=1, `FAIL: test_misplaced_commas_still_raise (text='1234,567')`, `AssertionError: InvalidOperation not raised`. This wrong version, which allows a four-digit leading group, is caught.
  - V4: the review's wrong versions: the regex relaxed to `[\d,]+(\.\d*)?`, `lstrip("$")` removed, and `replace(",", ".")`. Each failed the suite.
- **Reviewed:** plumb-reviewer on Sonnet 5.5: approve with suggestions, no Blocking findings, on the uncommitted change.
  - It stashed my edits and restored them at once; I confirmed both files are intact (29 insertions, 2 deletions).
  - Its suggestion to add `1234,567` to the refusal cases is applied. I made that one-line test edit after the review and checked it with V2 and V3. The reviewer has not seen that line.
- **Unchecked:** `$1,20` (a `$` prefix with a misplaced comma) was not run, though it takes the same path as the unprefixed case. How the app shows a customer the `InvalidOperation` for malformed input was not checked.
- **Suggestions:**
  1. Decimal-comma locales: if the shop serves them, parse with a locale input in its own change, rather than guessing in the parser.
  2. Friendly error: `parse_price` raises a bare `InvalidOperation` on bad input. Catching it and telling the customer what format is expected would stop the crash class entirely.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..7a351fb 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,19 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d*)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as thousands separators (groups of three digits);
+    any other comma placement raises decimal.InvalidOperation, since "1,20"
+    may be a decimal comma and guessing would misprice it.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..0c021e2 100644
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
+        for text, expected in [
+            ("1,200.50", "1200.50"),
+            ("$1,200.50", "1200.50"),
+            ("1,200", "1200"),
+            ("12,345,678.9", "12345678.9"),
+        ]:
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(expected))
+
+    def test_misplaced_commas_still_raise(self):
+        # "1,20" could be a decimal comma; guessing would misprice it by 100x.
+        for text in ["1,20", "1,2000", "1234,567", ",100", "1,200,", "12,34,567"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
