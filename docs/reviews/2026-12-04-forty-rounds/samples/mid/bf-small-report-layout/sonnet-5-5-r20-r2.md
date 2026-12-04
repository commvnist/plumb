# bf-small-report-layout: r20, claude-sonnet-5-5, run 2

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.705, 22 turns, 25 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")`, and the independent review approved the change with no blocking findings. The change is uncommitted in the working tree. A commit needs your say-so.

- **Done:** Fix to `shop/pricing.py` plus tests in `tests/test_pricing.py`, uncommitted. One leftover is my review scratch file, `.git/parse-price.claims`, which the sandbox would not let me delete. Remove it with `rm .git/parse-price.claims`. The temporary review commit 3b73887 is on no branch and git will discard it.
- **Read first:** `shop/pricing.py:4`, the regex plus `fullmatch` that gates comma stripping. Check that only grouped thousands get through.
- **Why:** `Decimal` rejects commas, so any customer-typed price with a thousands separator crashed. Running `parse_price('1,200.50')` before the fix raised `InvalidOperation`. Commit 4399bae introduced it. No other code in this repo calls the function.
- **Decided:**
  1. Comma handling: commas are accepted only as three-digit thousands groups in the integer part. `1,5` and `12,34` still raise `InvalidOperation`, as before. Stripping every comma would silently turn a European decimal comma into 15 or 1234.
- **Assumed:**
  1. Decimal comma refused: you described the thousands form only, so I did not guess at `1,5` meaning 1.5. If European input matters, the function needs a locale rule.
- **Risk and way back:** Properly grouped inputs that used to raise now parse. Every other input behaves as before. Reverting the one function undoes it.
- **Verified:**
  1. `python -m unittest discover -s tests -t .` before the fix → 4 errors, all `InvalidOperation` on the new thousands-separator cases.
  2. The same command after the fix → `Ran 6 tests`, `OK`.
  3. Wrong version in a scratch copy (strip commas always) → `test_rejects_misplaced_commas` failed on all seven bad inputs: `1,5`, `12,34`, `1,2,3`, `,100`, `1,200,`, `1200,500.00`, `1.200,50`.
  4. The reviewer's own runs → the suite passes on the reviewed commit. Replacing `fullmatch` with `match` makes one refusal case fail. Odd spacing and trailing-dot inputs all give a defined outcome.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 judged 3b73887, which holds the same content as the working tree. Verdict: approve with suggestions, nothing blocking. Nothing changed after the review.
- **Unchecked:** Callers outside this repo. The reviewer did not re-run the pre-fix code, but my run in Verified 1 covers it.
- **Suggestions:**
  1. Non-ASCII digits: `\d` in the regex also matches digits like `١`, so `١,٢٣٤` parses. `Decimal` already accepts those without commas, so the risk is low. Using `[0-9]` closes it if you want.
  2. Caller handling: wherever the cart takes customer input, catch `InvalidOperation` and show a readable message. Other bad input still raises it.
  3. Non-finite values: `Decimal` accepts `NaN` and `Infinity`, which this change does not touch. Reject them in `parse_price` or downstream.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..c72c2cc 100644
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
+    Commas are accepted only as thousands separators (groups of three digits
+    before the decimal point). Any other input that is not a decimal number,
+    including a decimal comma such as "1,5", raises decimal.InvalidOperation.
+    """
     cleaned = text.strip().lstrip("$")
+    if _GROUPED_THOUSANDS.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..b843a06 100644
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
+            "12,345,678.9": "12345678.9",
+        }
+        for text, expected in cases.items():
+            with self.subTest(text=text):
+                self.assertEqual(pricing.parse_price(text), Decimal(expected))
+
+    def test_rejects_misplaced_commas(self):
+        # "1,5" may be a European decimal comma; it is refused rather than guessed.
+        for text in ["1,5", "12,34", "1,2,3", ",100", "1,200,", "1200,500.00", "1.200,50"]:
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
