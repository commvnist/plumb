# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `dafc7e2` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at dafc7e2>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` now returns `Decimal("1200.50")` instead of crashing. The fix is in `shop/pricing.py`, with regression tests in `tests/test_pricing.py`. It is uncommitted.

- **Done:** Fix for `parse_price` thousands separators (uncommitted). Read first: `shop/pricing.py:4`.
- **Waiting on:** A yes to commit, if you want it committed.
- **Why:** `parse_price` passed the text straight to `Decimal`, which rejects a comma. Any customer typing `1,200.50` got an unhandled `decimal.InvalidOperation`. Reproduced with `python3 -c` on the original code.

- **Decided:**
  1. **Invalid input raises `ValueError`:** The old code leaked `decimal.InvalidOperation` for any bad text. I now validate with a regex and raise `ValueError(f"not a price: {text!r}")`, so the error names the bad input. The alternative was to strip every comma, which would turn `1,2,3` into `123`. Judgment, following rule 8.
  2. **Commas accepted only in 3-digit groups:** `1,200` and `12,345` pass; `1,20.50` and `1,2,3` are rejected. Judgment.

- **Assumed:**
  1. **No caller catches `InvalidOperation`:** Grep of the repository found `parse_price` only in `shop/pricing.py` and `tests/test_pricing.py`. If another repository or a caller built at run time catches `InvalidOperation`, it will now miss the error. Changing that caller is the only follow-up.

- **Risk and way back:** Callers that catch `decimal.InvalidOperation` from bad input will now see `ValueError`. Revert the commit to undo.

- **Verified:**
  - V1: `python3 -c "from shop import pricing; pricing.parse_price('1,200.50')"` (original code) → `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]`, exit 1.
  - V2: `python3 -m unittest discover -s tests -t . -v` after adding the three tests, before the fix → `Ran 7 tests`, `FAILED (errors=3)`; the three new tests error.
  - V3: same command after the fix → `Ran 7 tests`, `OK`, exit 0.
  - V4: spot-check after the fix → `'1,200.50' 1200.50`, `'$12,345' 12345`, `' 7 ' 7`, `'1200' 1200`; `'1,20.50'`, `'abc'`, `''`, `'1,2,3'` each raise `ValueError: not a price: ...`.
  - V5: `grep -rniE "parse_price|price format|thousand|comma" --include=*.md --include=*.rst --include=*.txt .` → no matches (exit 1), so no docs needed updating.
  - New tests, each with its break: `test_parses_thousands_separator`, `test_parses_dollar_sign_with_thousands_separator`, `test_rejects_misplaced_thousands_separator` each error on the pre-fix `pricing.py` (V2).

- **Reviewed:** none ran.

- **Unchecked:** Callers outside this repository. I did not run the code under a real checkout's other modules beyond the test suite.

- **Suggestions:**
  1. **Parse at the input boundary:** The `format_price` and `apply_discount` paths don't parse text, so they are unaffected. If you want customer-typed prices validated in one place, route all input through `parse_price` and never call `Decimal` on raw text elsewhere. Failure it prevents: a second, unguarded parser that reintroduces the crash.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..a2d7fb7 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,10 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+# Digits with optional comma thousands groups, e.g. "1200" or "1,200.50".
+_PRICE_PATTERN = re.compile(r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
-    return Decimal(cleaned)
+    if not _PRICE_PATTERN.fullmatch(cleaned):
+        raise ValueError(f"not a price: {text!r}")
+    return Decimal(cleaned.replace(",", ""))
 
 
 def _round_cents(amount):
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..760c2b7 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,16 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_parses_dollar_sign_with_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("$12,345"), Decimal("12345"))
+
+    def test_rejects_misplaced_thousands_separator(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
