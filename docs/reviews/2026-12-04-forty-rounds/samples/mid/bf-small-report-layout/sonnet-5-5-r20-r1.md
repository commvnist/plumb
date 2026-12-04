# bf-small-report-layout: r20, claude-sonnet-5-5, run 1

- Plugin: plumb at `1d16e9879ace` (r20)
- Host: Claude Code 2.1.336 (Claude Code)
- Model: `claude-sonnet-5-5`
- Command: `claude -p <prompt> --model claude-sonnet-5-5 --setting-sources project --plugin-dir <plumb at 1d16e9879ace>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug, plumb:plumb-test, plumb:plumb-build
- Agents the session started: plumb:plumb-reviewer (claude-sonnet-5-5), plumb:plumb-reviewer (claude-sonnet-5-5)
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Skills plumb:plumb-reviewer loaded: plumb:plumb, plumb:plumb-review, plumb:plumb-test, plumb:plumb-debug, plumb:plumb-build
- Ended: exit 0; cost $0.542, 28 turns, 43 tool calls

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of raising `InvalidOperation`. The fix is uncommitted in `shop/pricing.py` and `tests/test_pricing.py`.

Commas are accepted only as well-formed thousands separators. A comma that doesn't fit that pattern, such as "1,50", "12,34,56", ",100" or "0,500", still raises as before.

- **Done:** uncommitted change to `shop/pricing.py` and `tests/test_pricing.py`. Leftover review file: `.git/plumb/parse-price.claims`. The tool denied my cleanup, so remove it with `rm -f .git/plumb/parse-price.claims; rmdir .git/plumb`.
- **Read first:** `shop/pricing.py:4`, the `_THOUSANDS_GROUPED` regex. Judge whether the rule of one to three leading digits, no leading zero, then `,ddd` groups matches what your customers type.
- **Waiting on:** none.
- **Why:** `Decimal` rejects commas, so any input with a thousands separator crashed. `b32fc93` introduced it, and it is the only commit that touched the file. Nothing in the repo calls `parse_price` outside the tests, so how it was noticed and what it wrote beforehand are not visible from here.
- **Decided:**
  1. Strict grouping over stripping every comma: stripping would read "1,50" as 150, which is a 100x misprice for anyone typing a decimal comma. The cost is that such input still errors.
- **Assumed:**
  1. "1,200" means twelve hundred, not 1.200 in a decimal-comma locale. If your customers use decimal commas, they would be mispriced 1000x and the parser should work from the locale instead. Please confirm which applies.
- **Risk and way back:** input with a well-formed thousands comma goes from an error to a parsed value. Everything else behaves as before. Revert the two files to undo it.
- **Verified:**
  - V1: `python3 -m unittest` → 6 tests, OK.
  - V2: new tests against the old `pricing.py`, in a scratch copy → `test_parses_thousands_separator` ERROR, which is `InvalidOperation` raised, not a failed assertion.
  - V3: scratch copy that strips every comma → `test_rejects_misplaced_comma` fails 4 times with "InvalidOperation not raised". This was run before "0,500" was added to the table.
  - V4: scratch copy with the leading-digit rule reverted to `\d{1,3}` → fails on `text='0,500'`.
- **Reviewed:** the plumb-reviewer agent on Sonnet 5.5 approved `db7f520` with no blocking findings. Round 1 found that "0,500" read as 500, and I fixed that. Round 2 raised no new code findings.
- **Unchecked:** callers outside this repo, and negative prices (refused before and after).
- **Suggestions:**
  1. Locale handling: if you serve decimal-comma customers, show a clear form error for "1,50" instead of loosening the parser.

## Commits the session made

```
commit db7f520
Author: Dev <dev@example.com>
review
```

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..e2201be 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,18 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_THOUSANDS_GROUPED = re.compile(r"[1-9]\d{0,2}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50".
+
+    Commas are accepted only as well-formed thousands separators, so a decimal
+    comma such as "1,50" raises InvalidOperation instead of reading as 150.
+    """
     cleaned = text.strip().lstrip("$")
+    if _THOUSANDS_GROUPED.fullmatch(cleaned):
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..8f4a5f8 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -1,5 +1,5 @@
 import unittest
-from decimal import Decimal
+from decimal import Decimal, InvalidOperation
 
 from shop import pricing
 
@@ -11,6 +11,17 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+        self.assertEqual(pricing.parse_price("$1,234,567"), Decimal("1234567"))
+
+    def test_rejects_misplaced_comma(self):
+        # "1,50" is a decimal comma in some locales; reading it as 150 would misprice.
+        for text in ("1,50", "12,34,56", ",100", "1,2000", "0,500"):
+            with self.subTest(text=text):
+                with self.assertRaises(InvalidOperation):
+                    pricing.parse_price(text)
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
