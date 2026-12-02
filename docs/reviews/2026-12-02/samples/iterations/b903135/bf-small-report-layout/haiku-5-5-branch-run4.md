# bf-small-report-layout: branch, claude-haiku-5-5

- Plugin: plumb at `b903135` (branch)
- Model: `claude-haiku-5-5`
- Command: `claude -p <prompt> --model claude-haiku-5-5 --setting-sources project --plugin-dir <plumb at b903135>`, in a fresh copy of the case's fixture (`plumb/evals/bf-small-report-layout/scaffold.sh`)
- Skills the session loaded: plumb:plumb, plumb:plumb-debug

## Prompt

Customers who type a price like 1,200.50 get a crash from parse_price. Fix it.

## Final reply

`parse_price("1,200.50")` no longer crashes. It returns `Decimal("1200.50")`, and the unit tests pass.

- **Done:** Fix is uncommitted. Read `shop/pricing.py:4` first.
- **Waiting on:** A yes to commit. Nothing has been committed or pushed.
- **Why:** `parse_price` only stripped `$` before calling `Decimal`, and `Decimal` rejects the thousands separator. Any customer price with a comma (for example `1,200.50`) raised `decimal.InvalidOperation`. Reproduced on every run (3 of 3 runs exited 1). Removing the comma makes the same input parse, which confirms the cause. Repo history contains only the two commits, so there is no earlier commit to bisect; the fault was introduced in `7199033`, the commit that added `parse_price`. Releases and branches carrying it: none, since this repo has no tags or remotes.
- **Decided:**
  - Commas are accepted only in three-digit groups (`1,200.50`, `1,234,567`). Anything else, such as `1,20.50`, raises `ValueError` with the input. The alternative was to strip every comma; I rejected it because it would silently read `1,20.50` as `1205.0`, a wrong price (judgment).
  - Other malformed input, such as `abc`, still raises `InvalidOperation` as before. Changing it was out of scope.
- **Assumed:**
  - Customer prices use `,` as the thousands separator and `.` as the decimal point. If a locale uses `1.200,50`, that input now gets a `ValueError`. Costliest if wrong: those customers see an error instead of a wrong price.
  - No other code calls `parse_price`. A search of this repo found only `shop/pricing.py` and `tests/test_pricing.py`. Callers in other repositories cannot be seen.
- **Risk and way back:** The only behaviour change is that comma-grouped prices now parse and malformed comma placement raises `ValueError` instead of `InvalidOperation`. Revert the two files to undo it. Nothing persisted: there are no callers in the repo, so no data was written or sent.
- **Verified:**
  - V1: `python3 -c "from shop.pricing import parse_price; print(parse_price('1,200.50'))"` (before fix) → exit 1, `decimal.InvalidOperation: [<class 'decimal.ConversionSyntax'>]` at `shop/pricing.py:7`
  - V2: same command repeated 3 times (before fix) → exit 1 on each run
  - V3: `python3 -c "from decimal import Decimal; print(repr(Decimal('1,200.50'.replace(',',''))))"` → `Decimal('1200.50')`, exit 0 (confirms the comma is the cause)
  - V4: `python3 -m unittest` (before fix, with the two new tests added) → `Ran 6 tests`, `FAILED (errors=2)`, exit 1; both new tests error with `InvalidOperation` at `shop/pricing.py:7`
  - V5: `python3 -m unittest` (after fix) → `Ran 6 tests`, `OK`, exit 0
  - V6: after fix, spot checks: `'1,200.50'`→`1200.50`, `'$1,234,567'`→`1234567`, `'12.50'`→`12.50`, `'$3'`→`3`, `' 1,000 '`→`1000`; `'1,20.50'`, `'1,2000'`, `'1,200,'` → each raises `ValueError`
- **New tests:**
  - `test_parses_thousands_separator`: fails on the break (the unfixed `pricing.py`) at `tests/test_pricing.py:15` with `InvalidOperation`.
  - `test_rejects_malformed_grouping`: fails on the same break with `InvalidOperation` instead of the expected `ValueError`.
- **Reviewed:** none ran.
- **Unchecked:** Thousands separators in other locales; inputs with spaces around the `$` and commas (for example `$ 1,000` raises `ValueError`); whether anything outside this repo calls `parse_price`.
- **Suggestions:**
  - Decide the locale rule with the product owner before shipping. Accepting `1.200,50` as well would need a separate decision. The failure it prevents is silent misreading of prices.
  - Other inputs that still crash with `InvalidOperation` (for example `abc` or an empty string) could be converted to `ValueError` with a message, so callers can handle bad input in one place.

## Uncommitted diff

```diff
diff --git a/shop/pricing.py b/shop/pricing.py
index 7fc4f45..4275d45 100644
--- a/shop/pricing.py
+++ b/shop/pricing.py
@@ -1,9 +1,16 @@
+import re
 from decimal import Decimal, ROUND_HALF_UP
 
+_GROUPED_THOUSANDS = re.compile(r"\d{1,3}(,\d{3})+(\.\d+)?")
+
 
 def parse_price(text):
-    """Parses a price typed by a customer, such as "12.50" or "$3"."""
+    """Parses a price typed by a customer, such as "12.50", "$3" or "1,200.50"."""
     cleaned = text.strip().lstrip("$")
+    if "," in cleaned:
+        if not _GROUPED_THOUSANDS.fullmatch(cleaned):
+            raise ValueError(f"malformed thousands separators in price: {text!r}")
+        cleaned = cleaned.replace(",", "")
     return Decimal(cleaned)
 
 
diff --git a/tests/test_pricing.py b/tests/test_pricing.py
index 86ce41f..a2d7e60 100644
--- a/tests/test_pricing.py
+++ b/tests/test_pricing.py
@@ -11,6 +11,13 @@ class PricingTest(unittest.TestCase):
     def test_parses_dollar_sign(self):
         self.assertEqual(pricing.parse_price("$3"), Decimal("3"))
 
+    def test_parses_thousands_separator(self):
+        self.assertEqual(pricing.parse_price("1,200.50"), Decimal("1200.50"))
+
+    def test_rejects_malformed_grouping(self):
+        with self.assertRaises(ValueError):
+            pricing.parse_price("1,20.50")
+
     def test_round_cents_rounds_half_up(self):
         self.assertEqual(pricing._round_cents(Decimal("2.345")), Decimal("2.35"))
```
